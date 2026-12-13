"""Pixel verification (per-epoch, whole-PSF) + mandatory latent test per
RULES sec.6 (frozen 2026-12-13T14:04Z) and the dated diagnostic amendment.
Targets: every Tier-A/B screen passer (post-veto tier in A/B) plus, as
diagnostics only, the 2 wild-vetoed real runs of rid 61772. L2 cal via
calio range reads; nothing retained except stamp PNGs. Latent adapted
from code/transients2/21_latent_check.py via the muse_flare pattern.
Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
sys.path.insert(0, "./code/muse_cvnovae")
import calio  # noqa: E402
import numpy as np, pandas as pd, requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; OUT = f"{ROOT}/work/muse_cvnovae/results"
FIG = f"{ROOT}/work/muse_cvnovae/figs"; os.makedirs(FIG, exist_ok=True)
UA = {"User-Agent": "muse-cvnovae-search/1.0"}
log = []
def say(s): print(s, flush=True); log.append(str(s))

runs = pd.read_csv(f"{OUT}/runs_real.csv")
tierpass = runs[runs.tier.isin(["A", "B"])].copy() if len(runs) else runs.copy()
diag = runs[runs.wild_veto == True].copy() if len(runs) else runs.copy()  # noqa: E712
say(f"tier passers={len(tierpass)} diagnostic wild runs={len(diag)}")
targets = []
for _, r in tierpass.iterrows():
    targets.append((r, "passer"))
for _, r in diag.iterrows():
    if not any(int(r.rid) == int(t[0].rid) and str(r.exp) == str(t[0].exp) and float(r.mjd) == float(t[0].mjd)
               for t in targets):
        targets.append((r, "diagnostic_wild"))
say(f"targets total={len(targets)}")

lc = pd.read_parquet(f"{OUT}/lc_norm.parquet")
etab = pd.read_csv(f"{ROOT}/data/index/exposures_1084.csv").sort_values("mjd_mid").reset_index(drop=True)
etab["k"] = np.arange(len(etab))
say(f"full 1084 index rows={len(etab)} cols={list(etab.columns)[:8]}")

def load_img(exp, det, filt):
    key = f"roman/public/1084/L2/{exp}_wfi{int(det):02d}_{filt.lower()}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    return arr["data"].astype(np.float64) * meta["njy_per_pix"]

def aperture(img, x, y):
    xi, yi = int(round(x)), int(round(y)); r = 4
    box = img[yi-r:yi+r+1, xi-r:xi+r+1]
    big = img[yi-12:yi+13, xi-12:xi+13]
    border = np.concatenate([big[:3].ravel(), big[-3:].ravel(), big[:, :3].ravel(), big[:, -3:].ravel()])
    bg = float(np.median(border)); sub = box - bg
    sub = np.where(np.isfinite(sub), sub, 0.0)  # masked/non-finite pixels contribute 0 (diagnostic rerun; disclosed)
    yy, xx = np.mgrid[yi-r:yi+r+1, xi-r:xi+r+1]
    def asum(rr):
        m = (xx-xi)**2 + (yy-yi)**2 <= rr**2
        return float(sub[m].sum())
    tot = float(np.clip(sub, 0, None).sum())
    cx = float((np.clip(sub, 0, None)*xx).sum()/tot) if tot > 0 else np.nan
    cy = float((np.clip(sub, 0, None)*yy).sum()/tot) if tot > 0 else np.nan
    return dict(bg=bg, ap_r4=float(sub.sum()), ap_r2=asum(2), ap_r1=asum(1),
                cx=cx, cy=cy, stamp=sub, xi=xi, yi=yi)

def latent_rows(exp, det, x, y, excess):
    rows = []
    m = etab[etab.exp == exp]
    if not len(m): return [dict(status="NOT_CHECKED exp not in 445 index")]
    k = int(m.k.iloc[0]); t0 = float(m.mjd_mid.iloc[0])
    for back in (1, 2):
        if k - back < 0: continue
        p = etab.iloc[k-back]; pexp = str(p.exp); pfilt = str(p.filt).lower()
        dtmin = (t0 - float(p.mjd_mid)) * 1440.0
        url = f"https://stpubdata.s3.amazonaws.com/roman/public/1084/L4/{pexp}_wfi{int(det):02d}_{pfilt}_cat.parquet"
        try:
            r = requests.get(url, headers=UA, timeout=300); r.raise_for_status()
            import io, pyarrow.parquet as pq
            c = pq.read_table(io.BytesIO(r.content)).to_pandas()
            if "det" in c: c = c[c.det == det]
            xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"
            flc = "psf_flux" if "psf_flux" in c else "kron_flux"
            d = np.hypot(c[xc].values - x, c[yc].values - y); fl = c[flc].values.astype(float)
            b6 = float(np.max(fl[d < 6])) if (d < 6).any() else np.nan
            b40 = float(np.max(fl[d < 40])) if (d < 40).any() else np.nan
            coef = 1.2e-4 if back == 1 else 1.2e-4 * 0.19
            est = coef * b6 if np.isfinite(b6) else np.nan
            rows.append(dict(prev_exp=pexp, prev_filt=pfilt, back=back, dt_min=round(dtmin, 1),
                             brightest_flux_6px=b6, brightest_ab_6px=(31.4-2.5*np.log10(b6)) if np.isfinite(b6) and b6 > 0 else np.nan,
                             brightest_flux_40px=b40, brightest_ab_40px=(31.4-2.5*np.log10(b40)) if np.isfinite(b40) and b40 > 0 else np.nan,
                             latent_est_nJy=est, latent_frac_excess=(est/excess if excess > 0 and np.isfinite(est) else np.nan),
                             status="ok"))
        except Exception as e:
            rows.append(dict(prev_exp=pexp, prev_filt=pfilt, back=back, dt_min=dtmin,
                             brightest_flux_6px=np.nan, brightest_ab_6px=np.nan, brightest_flux_40px=np.nan,
                             brightest_ab_40px=np.nan, latent_est_nJy=np.nan, latent_frac_excess=np.nan,
                             status=f"FAILED {type(e).__name__}"))
    return rows

pix_rows, lat_all, verdict_rows = [], [], []
for r, kind in targets:
    rid = int(r.rid)
    g = lc[lc.rid == rid].sort_values("mjd")
    elev_exps = str(r.elev_exps).split(";")
    eg = g[g.exp.isin(elev_exps)].copy()
    # chosen points: peak (by run exp/mjd), first elev, last elev
    pk = eg.iloc[np.argmin(np.abs(eg.mjd.values - float(r.mjd)))]
    chosen = []
    for cand, lab in ((pk, "peak"), (eg.iloc[0], "first"), (eg.iloc[-1], "last")):
        if str(cand.exp) not in [str(c.exp) for c in chosen]:
            chosen.append(cand)
    say(f"rid {rid} [{kind}] run {r.date} {r.filt} peak_y={r.peak_y:.3f} n_elev={r.n_elev} "
        f"span_h={r.span_hours:.2f} chosen_exps={[str(c.exp).split('_')[-1] for c in chosen]}")
    run_pix = []
    for cand in chosen:
        is_peak = bool(str(cand.exp) == str(pk.exp))
        gb = g[(g.filt == cand.filt) & (np.abs(g.y.values) < 0.05)].copy()
        gb_same = gb[gb.det == cand.det]
        pool = gb_same if len(gb_same) else gb
        brow = None if not len(pool) else pool.assign(dt=np.abs(pool.mjd.values - cand.mjd)).sort_values("dt").iloc[0]
        try:
            if brow is None:
                rec = dict(rid=rid, kind=kind, is_peak=is_peak, exp=str(cand.exp), date=str(cand.date),
                           filt=str(cand.filt), det=int(cand.det), mjd=float(cand.mjd), cat_y=float(cand.y),
                           cat_yaper=float(cand.yaper), pixel_pass=False, status="NO_BASELINE same-filter |y|<0.05")
                pix_rows.append(rec); run_pix.append(rec); say(f"  PIX rid {rid} {cand.date} {cand.filt}: NO_BASELINE"); continue
            same_det = bool(int(brow.det) == int(cand.det))
            ipk = load_img(str(cand.exp), int(cand.det), str(cand.filt))
            apk = aperture(ipk, float(cand.x_psf), float(cand.y_psf)); del ipk
            iba = load_img(str(brow.exp), int(brow.det), str(brow.filt))
            aba = aperture(iba, float(brow.x_psf), float(brow.y_psf)); del iba
            frac = apk["ap_r4"]/aba["ap_r4"] - 1.0 if aba["ap_r4"] != 0 else np.nan
            excess_stamp = apk["stamp"] - aba["stamp"]
            pos = np.clip(excess_stamp, 0, None); tot5 = float(pos[2:7, 2:7].sum())
            maxpix_frac = float(pos.max()/tot5) if tot5 > 0 else np.nan
            r1_frac = float((apk["ap_r1"]-aba["ap_r1"])/(apk["ap_r4"]-aba["ap_r4"])) if (apk["ap_r4"]-aba["ap_r4"]) != 0 else np.nan
            cent_off = float(np.hypot(apk["cx"]-float(cand.x_psf), apk["cy"]-float(cand.y_psf)))
            shift = float(np.hypot(apk["cx"]-aba["cx"], apk["cy"]-aba["cy"])) if same_det else np.nan
            within = bool(np.isfinite(frac) and cand.y > 0 and 0.5 <= (frac/cand.y) <= 1.5 and frac >= 0.15)
            whole = bool(np.isfinite(maxpix_frac) and np.isfinite(r1_frac) and maxpix_frac < 0.70 and r1_frac < 0.85)
            cent_ok = bool(cent_off < 0.5 and (not np.isfinite(shift) or shift < 1.0))
            pix_pass = bool(within and whole and cent_ok)
            rec = dict(rid=rid, kind=kind, is_peak=is_peak, exp=str(cand.exp), date=str(cand.date), filt=str(cand.filt),
                       det=int(cand.det), mjd=float(cand.mjd), cat_y=float(cand.y), cat_yaper=float(cand.yaper),
                       base_exp=str(brow.exp), base_date=str(brow.date), base_det=int(brow.det), base_mjd=float(brow.mjd),
                       base_y=float(brow.y), ap_r4_peak=apk["ap_r4"], ap_r4_base=aba["ap_r4"], pixel_frac=float(frac),
                       ap_r1_peak=apk["ap_r1"], ap_r1_base=aba["ap_r1"], r1_excess_frac=r1_frac,
                       maxpix_frac_5x5=maxpix_frac, cent_off_peak_px=cent_off, cent_shift_px=shift,
                       within50=within, whole_psf=whole, centroid_ok=cent_ok, pixel_pass=pix_pass,
                       base_same_det=same_det, status="ok")
            pix_rows.append(rec); run_pix.append(rec)
            say(f"  PIX rid {rid} {cand.date} {cand.filt} {'PEAK' if is_peak else ''}: frac={frac:.3f} (cat {cand.y:.3f}) "
                f"r1frac={r1_frac:.3f} maxpix5={maxpix_frac:.3f} centoff={cent_off:.2f}px shift={shift:.2f}px pass={pix_pass}")
            if is_peak:
                fig, axes = plt.subplots(1, 3, figsize=(9, 3))
                for ax, im, tt in zip(axes, [apk["stamp"], aba["stamp"], excess_stamp],
                                      [f"peak {cand.date} {cand.filt}", f"base {brow.date}", "excess"]):
                    v = np.nanpercentile(np.abs(im), 99) or 1
                    ax.imshow(im, origin="lower", cmap="viridis", vmin=-v, vmax=v)
                    ax.set_title(tt, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
                fig.tight_layout()
                fig.savefig(f"{FIG}/stamp_rid{rid}_{cand.date}_{kind}.png", dpi=110); plt.close(fig)
        except Exception as e:
            rec = dict(rid=rid, kind=kind, is_peak=is_peak, exp=str(cand.exp), date=str(cand.date), filt=str(cand.filt),
                       det=int(cand.det), mjd=float(cand.mjd), cat_y=float(cand.y), pixel_pass=False,
                       status=f"FAILED {type(e).__name__}: {e}")
            pix_rows.append(rec); run_pix.append(rec)
            say(f"  PIX FAILED rid {rid} {cand.date}: {type(e).__name__}: {e}")
        # latent (mandatory per measured elevated exposure)
        excess = float(cand.fluxc - cand.medflux)
        for lo in latent_rows(str(cand.exp), int(cand.det), float(cand.x_psf), float(cand.y_psf), excess):
            lo.update(rid=rid, kind=kind, exp=str(cand.exp), date=str(cand.date), filt=str(cand.filt), excess_nJy=excess)
            lat_all.append(lo)
            say(f"  LATENT rid {rid} exp={cand.exp} back={lo.get('back')} {lo.get('status')} prev={lo.get('prev_exp')} "
                f"AB6={lo.get('brightest_ab_6px')} est={lo.get('latent_est_nJy')} frac_excess={lo.get('latent_frac_excess')}")
    measured = [q for q in run_pix if q.get("status") == "ok"]
    peak_ok = any(q.get("is_peak") and q.get("pixel_pass") for q in run_pix)
    npass = sum(1 for q in measured if q.get("pixel_pass"))
    overall = bool(peak_ok and (npass >= 2 if len(measured) >= 2 else peak_ok))
    verdict_rows.append(dict(rid=rid, kind=kind, run_exp=str(r.exp), run_date=str(r.date), run_filt=str(r.filt),
                             tier=str(r.tier) if pd.notna(r.tier) else "", wild_veto=bool(r.wild_veto),
                             dedupe_rid=bool(r.dedupe_rid), n_measured=len(measured), n_pixel_pass=npass,
                             peak_pixel_pass=bool(peak_ok), pixel_pass_overall=overall))
    say(f"  VERDICT rid {rid} [{kind}]: measured={len(measured)} pass={npass} peak_ok={peak_ok} overall={overall}")

pix = pd.DataFrame(pix_rows); pix.to_csv(f"{OUT}/pixel_check.csv", index=False)
lat = pd.DataFrame(lat_all); lat.to_csv(f"{OUT}/latent_check.csv", index=False)
ver = pd.DataFrame(verdict_rows); ver.to_csv(f"{OUT}/pixel_latent_verdicts.csv", index=False)
with open(f"{OUT}/pixel_latent_log.txt", "w") as f: f.write("\n".join(log) + "\n")
print("DONE03")
