"""TC1 pixel test for flagged survivors (ledger-stage triage; frozen v3 untouched).
usage: python dipole_test.py <targets.csv> <download_root> <out_dir>
targets.csv: label,sector,ra,dec,t_pk,tau_rise[,cutout_px][,inj_amp,inj_rise,inj_decay]
TESScut cutout. Event = median of same-orbit frames within t_pk +- 0.5 d; baseline = median of same-orbit frames with
t < t_pk - max(1.5, 2*tau_rise) (fallback: first 24 good frames of that orbit). D = event - baseline is fitted with
 M0: drift-only    = k*S + dx*dS/dx + dy*dS/dy + plane          (S = static median image: all stars shift together)
 M1: drift+target  = M0 + a*G(target, sigma)
Verdicts (v2, 18 Dec): KEEP if the M1 target amplitude is >= 5 sigma (signal survives the drift model);
DRIFT_TRACKING if it is < 5 sigma AND the 12-h amplitude tracks the drift (|corr| >= 0.8) -- NOT a retirement by itself (TC1 rule v2:
retire only if the difference signal also sits on the bright star by free-centroid/visual check; injections show 10-20 e-/s real
transients within ~80" of a G~7.4 star are labelled DRIFT_TRACKING);
INCONCLUSIVE otherwise (weak; never retired on this test). UNTESTABLE if < 6 event frames.
Quality mask = lightkurve 'default' bits (175), not q==0. Orbits split at the largest time gap. Baseline: same-orbit pre-event,
else same-orbit post-event (t > t_pk + 3 d), else the other orbit (flagged). chi2 for M0 and M1 use one common sigma (M1 residuals)."""
import io, json, sys, zipfile, pathlib
import numpy as np, pandas as pd, requests
from astropy.io import fits
from astropy.wcs import WCS
tg = pd.read_csv(sys.argv[1]); dlr, out = pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
def cutout(lab, sec, ra, dec, n):
    import re; d = dlr / f"{re.sub(r'^INJ[0-9]+_', '', lab)}_s{sec:04d}"; d.mkdir(parents=True, exist_ok=True); fz = sorted(d.glob("*.fits"))
    if not fz:
        r = requests.get("https://mast.stsci.edu/tesscut/api/v0.1/astrocut", params=dict(ra=ra, dec=dec, y=n, x=n, units="px", sector=sec), timeout=900)
        r.raise_for_status(); zipfile.ZipFile(io.BytesIO(r.content)).extractall(d); fz = sorted(d.glob("*.fits"))
    m = re.search(r"_c(\d)(\d)_", lab)   # TESScut returns one FITS per camera-CCD touching the box (S68 cam1/cam2 edge): pick the target's own
    if len(fz) > 1 and m:
        own = [f for f in fz if f"-{m.group(1)}-{m.group(2)}_" in f.name]
        if own: fz = own
    return fits.open(fz[0])
def lsq(cols, D):
    A = np.stack([c.ravel() for c in cols], 1); y = D.ravel(); ok = np.isfinite(y) & np.all(np.isfinite(A), 1)
    p, *_ = np.linalg.lstsq(A[ok], y[ok], rcond=None); r = y[ok] - A[ok] @ p
    s = 1.4826 * np.median(np.abs(r - np.median(r))); cov = np.linalg.pinv(A[ok].T @ A[ok]) * s**2
    return p, np.sqrt(np.diag(cov)), float(np.sum(r**2)), s
res_all = []   # per-target checkpoint (PD rule 12-18): results_partial.jsonl; a rerun skips finished labels
CK = out / "results_partial.jsonl"
if CK.exists(): res_all = [json.loads(l) for l in open(CK) if l.strip()]
DONE = {r["label"] for r in res_all}
def ckpt(r):
    res_all.append(r); open(CK, "a").write(json.dumps(r, default=float) + "\n")
for _, T in tg.iterrows():
    if T.label in DONE: continue
    n = int(T.get("cutout_px", 21) if not pd.isna(T.get("cutout_px", np.nan)) else 21)
    h = cutout(T.label, int(T.sector), T.ra, T.dec, n); t = h[1].data["TIME"]; f = h[1].data["FLUX"].astype(float); q = h[1].data["QUALITY"]
    w = WCS(h[2].header); tx, ty = w.all_world2pix(T.ra, T.dec, 0)
    good = ((q & 175) == 0) & np.isfinite(t) & np.all(np.isfinite(f), axis=(1, 2)); tg_ = t[good]; fg = f[good]
    ia = float(T.get('inj_amp', 0) or 0)
    if ia > 0:   # synthetic transient (Gaussian sigma 1.0 px, deliberately != fit sigma 0.8): linear rise over inj_rise d to t_pk, exp decay inj_decay d
        yy0, xx0 = np.mgrid[0:fg.shape[1], 0:fg.shape[2]]; P = np.exp(-((xx0 - tx)**2 + (yy0 - ty)**2) / 2.0); P /= P.sum()
        dt = tg_ - T.t_pk; prof = np.where(dt < 0, np.clip(1 + dt / T.inj_rise, 0, 1), np.exp(-dt / T.inj_decay))
        fg = fg + ia * prof[:, None, None] * P[None]
    if tg_.size < 12:   # no usable all-finite frames: record UNTESTABLE instead of killing the shard (Helper 12-19)
        r = dict(label=T.label, verdict="UNTESTABLE", note=f"only {int(tg_.size)} all-finite good frames"); ckpt(r); print(json.dumps(r), flush=True); continue
    gi = int(np.argmax(np.diff(tg_))); edges = np.r_[tg_[0] - 1, tg_[gi] + 0.01, tg_[-1] + 1]
    orb = np.searchsorted(edges, T.t_pk) - 1; inorb = (tg_ > edges[orb]) & (tg_ <= edges[orb + 1])
    ev = inorb & (np.abs(tg_ - T.t_pk) <= 0.5)
    if ev.sum() < 6: ev = inorb & (np.abs(tg_ - T.t_pk) <= 1.0)
    bl = inorb & (tg_ < T.t_pk - max(1.5, 2 * T.tau_rise)); bmode = 'pre'
    if bl.sum() < 24: bl = inorb & (tg_ > T.t_pk + 3.0); bmode = 'post'
    if bl.sum() < 24: bl = ~inorb; bmode = 'other_orbit'
    S = np.nanmedian(fg[inorb], 0); S = S - np.nanmedian(S); gy, gx = np.gradient(S)
    yy, xx = np.mgrid[0:S.shape[0], 0:S.shape[1]]; G = np.exp(-((xx - tx)**2 + (yy - ty)**2) / (2 * 0.8**2)); G /= G.sum()
    base = [S, gx, gy, np.ones_like(S), xx - tx, yy - ty]
    B = np.nanmedian(fg[bl], 0); D = np.nanmedian(fg[ev], 0) - B
    p1, e1, c1, s1 = lsq(base + [G], D); p0, e0, c0, _ = lsq(base, D); c0, c1 = c0 / s1**2, c1 / s1**2
    pn, en, cn, _ = lsq([np.ones_like(S), xx - tx, yy - ty, G], D)   # no drift terms (what a naive test sees)
    # TC2 sub-PSF flag (convention SP1, PD 2026-12-18; calibration sector_results/subpsf_calib/CALIBRATION.md): f1 = centre pixel's share of
    # positive 3x3 flux in the DRIFT-ONLY residual at the target pixel; flag iff snr_with_drift >= 5 and f1 >= 0.70. Ranking aid only, never a cut.
    _, _, _, s0 = lsq(base, D); R0 = D - sum(c * pp for c, pp in zip(base, p0)); jc, ic = int(np.round(tx)), int(np.round(ty))
    if 1 <= ic < R0.shape[0] - 1 and 1 <= jc < R0.shape[1] - 1:
        blk = R0[ic - 1:ic + 2, jc - 1:jc + 2]; f1 = float(blk[1, 1] / max(np.clip(blk, 0, None).sum(), 1e-12))
    else: f1 = float('nan')
    ts = []
    for lo in np.arange(edges[orb] + 0.01, edges[orb + 1], 0.5):
        k = inorb & (tg_ >= lo) & (tg_ < lo + 0.5)
        if k.sum() < 6: continue
        p, e, _, _ = lsq(base + [G], np.nanmedian(fg[k], 0) - B); ts.append([lo + 0.25, p[6], e[6], p[1], p[2]])
    ts = np.array(ts); dmag = np.hypot(ts[:, 3], ts[:, 4]) if len(ts) else np.array([])
    snr1 = float(p1[6] / e1[6]) if ev.sum() >= 6 else np.nan
    # DRIFT2 v2 (convention, PD 2026-12-18; supersedes v1; calibration sector_results/r2calib/CALIBRATION.md incl. slow-decay addendum):
    # weighted R^2 of the 12-h amplitude on [1, dx, dy] (signed drift); flag iff R^2 >= 0.97 when pipeline tau_fade <= 4 d, R^2 >= 0.995 when
    # tau_fade = 7 d (grid cap) or missing. All classes. Ranking aid only, never a cut.
    r2s = float('nan')
    if len(ts) >= 6:
        ok_ = np.isfinite(ts[:, 1]) & np.isfinite(ts[:, 3])
        if ok_.sum() >= 6:
            a_, e_ = ts[ok_, 1], np.maximum(ts[ok_, 2], 1e-9); A_ = np.c_[np.ones(ok_.sum()), ts[ok_, 3], ts[ok_, 4]]; sw_ = 1 / e_
            pp_, *_ = np.linalg.lstsq(A_ * sw_[:, None], a_ * sw_, rcond=None); w_ = sw_**2; res_ = a_ - A_ @ pp_
            r2s = float(1 - np.sum(w_ * res_**2) / np.sum(w_ * (a_ - np.average(a_, weights=w_))**2))
    tf = T.get('tau_fade', np.nan); tf = float(tf) if tf is not None and not pd.isna(tf) else np.nan
    d2thr = 0.97 if (np.isfinite(tf) and tf <= 4) else 0.995
    cad = float(np.corrcoef(ts[:, 1], dmag)[0, 1]) if len(ts) > 3 else np.nan
    verdict = 'UNTESTABLE' if ev.sum() < 6 else ('KEEP' if snr1 >= 5 else ('DRIFT_TRACKING' if abs(cad) >= 0.8 else 'INCONCLUSIVE'))
    r = dict(label=T.label, sector=int(T.sector), inj_amp=ia, n_event=int(ev.sum()), n_base=int(bl.sum()), base_mode=bmode, orbit=int(orb),
             a_no_drift=float(pn[3]), a_no_drift_snr=float(pn[3] / en[3]), a_with_drift=float(p1[6]), a_with_drift_snr=float(p1[6] / e1[6]),
             drift_dx=float(p0[1]), drift_dy=float(p0[2]), dchi2_target=float(c0 - c1), corr_a_drift=cad, verdict=verdict,
             f1_drift_only=f1, subpsf_flag=int(bool(np.isfinite(snr1) and snr1 >= 5 and np.isfinite(f1) and f1 >= 0.70)),
             r2_signed_drift=r2s, drift2_thr=d2thr, drift2_flag=int(bool(np.isfinite(r2s) and r2s >= d2thr)))
    np.savetxt(out / f"{T.label}_12h.csv", ts, delimiter=",", header="btjd,a,a_err,dx,dy", comments=""); ckpt(r); print(json.dumps(r), flush=True)
    try:   # per-survivor diagnostic PNG (covers survivors the v3 vet left without a cutout)
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        M0 = sum(c * pp for c, pp in zip(base, p0)); M1 = sum(c * pp for c, pp in zip(base + [G], p1))
        fig, ax = plt.subplots(1, 5, figsize=(22, 4.2)); v = np.nanpercentile(np.abs(D), 99) or 1
        ax[0].imshow(np.arcsinh(S / (np.nanstd(S) + 1e-9)), origin="lower"); ax[0].set_title("static (orbit median)")
        for k, (im, ti) in enumerate(((D, "event − baseline"), (D - M0, "resid: drift-only"), (D - M1, "resid: drift + target"))):
            ax[k + 1].imshow(im, origin="lower", cmap="RdBu_r", vmin=-v, vmax=v); ax[k + 1].set_title(ti)
        for k in range(4): ax[k].plot(tx, ty, "g+", ms=14)
        if len(ts):
            ax[4].errorbar(ts[:, 0], ts[:, 1], ts[:, 2], fmt="o", ms=3, label="a: target amp (with drift terms)")
            sc = np.nanmax(np.abs(ts[:, 1])) / (np.nanmax(dmag) + 1e-9); ax[4].plot(ts[:, 0], dmag * sc, "-", c="gray", label="|drift| (scaled)")
            ax[4].axvline(T.t_pk, c="r", ls="--"); ax[4].axhline(0, c="k", lw=0.5); ax[4].legend(fontsize=7); ax[4].set_xlabel("BTJD")
        fig.suptitle(f"{T.label} | {r['verdict']} | a={p1[6]:.1f} e-/s ({snr1:.1f}σ with drift; {pn[3]/en[3]:.1f}σ without) | corr(a,|drift|)={cad:.2f} | base={bmode} n_ev={int(ev.sum())} | inj={ia}")
        fig.tight_layout(); fig.savefig(out / f"{T.label}_diag.png", dpi=90); plt.close(fig)
    except Exception as e:
        print(f"PNG failed for {T.label}: {e}", flush=True)
pd.DataFrame(res_all).to_csv(out / "dipole_test_results.csv", index=False)
