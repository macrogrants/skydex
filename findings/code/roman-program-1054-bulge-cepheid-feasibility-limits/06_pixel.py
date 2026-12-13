"""Pixel verification of not-known passers + colour medians + Skydex check.
Usage: 07_pixel.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, subprocess
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import cep_lib as R
import calcut as CC
W = os.path.join(ROOT, "work/muse_bulgeceph")
WB = os.path.join(ROOT, "work/muse_bulgerrl")
CAT = os.path.join(ROOT, "work/bulge/cat")
C0 = np.cos(np.radians(-29.4))


def ap_sum(data, px, py, rad):
    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
    m = (xx - px) ** 2 + (yy - py) ** 2 <= rad ** 2
    v = data[m]; v = v[np.isfinite(v)]
    return float(v.sum()) if v.size else np.nan


def measure_colour(ra, dec, filt):
    from matplotlib.path import Path
    idx = pd.read_csv(os.path.join(CAT, f"index_{filt.lower()}.csv"))
    polys = []
    cens = []
    for p in idx.poly.values:
        a = np.array(p.split(), float).reshape(-1, 2)
        polys.append(Path(a)); cens.append(a.mean(0))
    cens = np.array(cens)
    cand = np.nonzero((np.abs(cens[:, 0] - ra) < 0.15) & (np.abs(cens[:, 1] - dec) < 0.15))[0]
    mags = []
    for k in cand:
        if not polys[k].contains_point((ra, dec)):
            continue
        z = np.load(idx.file.values[k])
        ok = np.isfinite(z["ra_psf"]) & np.isfinite(z["dec_psf"]) & (z["aper04_flux"] > 0)
        if ok.sum() < 10:
            continue
        tree = cKDTree(np.c_[z["ra_psf"][ok] * C0, z["dec_psf"][ok]])
        dd, j = tree.query([ra * C0, dec], distance_upper_bound=0.3 / 3600)
        if np.isfinite(dd):
            fl = float(z["aper04_flux"][ok][j])
            mags.append(31.4 - 2.5 * np.log10(fl))
    if len(mags) >= 3:
        return float(np.median(mags)), len(mags)
    return np.nan, len(mags)


def main():
    pref_p = os.path.join(W, "results/candidate_prefilter.csv")
    try:
        cand = pd.read_csv(pref_p) if os.path.exists(pref_p) else pd.DataFrame()
    except Exception:
        cand = pd.DataFrame()
    if len(cand):
        cand = cand.sort_values("dchi_harm", ascending=False).head(20)
    rows = []
    unit_cache = {}
    for _, r in (cand.iterrows() if len(cand) else []):
        F = int(r.field); det = int(r.unit2); sid = int(r.sid2)
        key = (F, det)
        if key not in unit_cache:
            unit_cache[key] = R.load_unit(os.path.join(ROOT, "work/bulge/lc", f"f{F}_n2_wfi{det+1:02d}.npz"))
        U = unit_cache[key]
        detname = f"wfi{det+1:02d}"
        # refit on joined row for model phases
        d = np.load(os.path.join(WB, "joined", f"f{F}_triggered.npz"))
        i = int(r.idx)
        y = np.array(d["Y"][i], "f8"); dy = np.array(d["DY"][i], "f8"); mask = np.array(d["MASK"][i])
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"])
        fbest = 1.0 / float(r.period_best)
        coef, chi2, chi0, nv = R.fit_at(y, dy, mask, t, seg, fbest)
        X = R.design(t, seg, fbest)
        model = X @ coef
        n1n = int((seg == 0).sum())
        mod2 = model[n1n:]
        order_hi = np.argsort(-mod2); order_lo = np.argsort(mod2)
        def pick(order):
            chosen = []
            for j in order:
                if all(abs(int(j) - c) >= 3 for c in chosen):
                    chosen.append(int(j))
                if len(chosen) >= 2:
                    break
            return chosen
        hi = pick(order_hi); lo = pick(order_lo)
        prev = hi[0] - 1 if hi and hi[0] >= 1 else None
        need = sorted(set(hi + lo + ([prev] if prev is not None else [])))
        meas = {}; sat_prev = False
        try:
            for j in need:
                px = float(U["x"][sid] + U["dx"][sid, j]); py = float(U["y"][sid] + U["dy"][sid, j])
                if not (np.isfinite(px) and np.isfinite(py)):
                    px, py = float(U["x"][sid]), float(U["y"][sid])
                exp = str(U["exp"][j])
                kkey = f"roman/public/1054/L2/{exp}_{detname}_f146_cal.asdf"
                cut = CC.fetch_cutout(exp, detname, int(round(px)), int(round(py)), half=12,
                                      want_dq=(j == prev), key=kkey)
                if cut.get("dq") is None:
                    cut["dq"] = np.zeros_like(cut["data"], dtype="u4")
                data = cut["data"].astype("f8") * cut["njy_per_dn"]
                cx = px - cut["x0"]; cy = py - cut["y0"]
                if j == prev:
                    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
                    near = (xx - cx) ** 2 + (yy - cy) ** 2 <= 9
                    sat_prev = bool(((cut["dq"] & 2) != 0)[near].any())
                meas[j] = dict(ap25=ap_sum(data, cx, cy, 2.5), ap6=ap_sum(data, cx, cy, 6.0),
                               img=data, px=cx, py=cy)
        except Exception as e:
            rows.append(dict(field=F, idx=i, ra=float(r.ra), dec=float(r.dec), pix_status=f"fetch_failed: {e}",
                             period_best=float(r.period_best), amp_mag=float(r.amp_mag), dchi_harm=float(r.dchi_harm)))
            continue
        def ampfrac(kk):
            a_hi = np.nanmean([meas[j][kk] for j in hi]); a_lo = np.nanmean([meas[j][kk] for j in lo])
            return float((a_hi - a_lo) / a_lo) if a_lo else np.nan
        a6 = ampfrac("ap6"); a25 = ampfrac("ap25")
        model_frac_amp = float((1 + mod2.max()) / (1 + mod2.min()) - 1) if mod2.min() > -0.9 else np.nan
        half = 12
        def centred(j):
            m = meas[j]; img = m["img"]
            cx, cy = int(round(m["px"])), int(round(m["py"]))
            out = np.full((2 * half + 1, 2 * half + 1), np.nan)
            y0 = max(0, half - cy); y1 = min(2 * half + 1, half - cy + img.shape[0])
            x0 = max(0, half - cx); x1 = min(2 * half + 1, half - cx + img.shape[1])
            out[y0:y1, x0:x1] = img[cy + y0 - half:cy + y1 - half, cx + x0 - half:cx + x1 - half]
            return out
        diff = np.nanmean([centred(j) for j in hi], axis=0) - np.nanmean([centred(j) for j in lo], axis=0)
        tot = np.nansum(np.where(np.isfinite(diff) & (diff > 0), diff, 0))
        share1 = float(np.nanmax(diff) / tot) if tot > 0 else np.nan
        yy, xx = np.mgrid[0:diff.shape[0], 0:diff.shape[1]]
        wts = np.where(np.isfinite(diff) & (diff > 0), diff, 0)
        cen_off = float(np.hypot((wts * xx).sum() / wts.sum() - half, (wts * yy).sum() / wts.sum() - half)) if wts.sum() > 0 else np.nan
        p1 = bool(np.isfinite(a6) and np.isfinite(model_frac_amp) and a6 >= 0.5 * model_frac_amp
                  and np.isfinite(a25) and a6 != 0 and 0.4 <= a25 / a6 <= 2.5)
        p2 = bool(np.isfinite(share1) and share1 < 0.6)
        p3 = bool(np.isfinite(cen_off) and cen_off <= 1.0)
        p4 = bool(not sat_prev)
        rows.append(dict(field=F, idx=i, ra=float(r.ra), dec=float(r.dec), mag=float(r.mag),
                         unit2=det, sid2=sid, period_best=float(r.period_best), amp_mag=float(r.amp_mag),
                         dchi_harm=float(r.dchi_harm), nn=float(U["nn"][sid]),
                         pix_amp6=a6, pix_amp25=a25, model_frac_amp=model_frac_amp,
                         share1=share1, cen_off=cen_off, sat_prev=sat_prev,
                         P1=int(p1), P2=int(p2), P3=int(p3), P4=int(p4),
                         pix_pass=int(p1 and p2 and p3 and p4), pix_status="ok",
                         hi_idx=";".join(map(str, hi)), lo_idx=";".join(map(str, lo))))
        print(f"pixel f{F} idx{i} pass={p1 and p2 and p3 and p4} a6={a6:.3f} cen={cen_off:.2f}", flush=True)
    PR = pd.DataFrame(rows)
    PR.to_csv(os.path.join(W, "results/pixel_results.csv"), index=False)
    open(os.path.join(W, "results/pixel_note.txt"), "w").write("vacuous-zero-K1K7" if len(PR)==0 else "pixel-vetted")
    # ---- colours: passers (pixel-pass or all prefilter) + 24 known-RR controls
    targets = []
    for _, r in PR.iterrows():
        targets.append(dict(kind="candidate_prefilter", ra=float(r.ra), dec=float(r.dec), mag146=float(r.mag) if "mag" in r else np.nan))
    krp = os.path.join(W, "results/known_ceph_recovery.csv")
    if os.path.exists(krp):
        KR = pd.read_csv(krp)
        hh = KR[(KR.in_harmonic == 1)].sort_values("dchi_harm", ascending=False).head(24) if "dchi_harm" in KR else KR.iloc[0:0]
        # positions from triggered meta
        pos = {}
        for F in range(6):
            d = np.load(os.path.join(WB, "joined", f"F{F}_triggered.npz")) if False else np.load(os.path.join(WB, "joined", f"f{F}_triggered.npz"))
            for i in range(len(d["ra"])):
                pos[(F, int(d["unit2"][i]), int(d["sid2"][i]))] = (float(d["ra"][i]), float(d["dec"][i]), float(d["mag"][i]))
        for _, r in hh.iterrows():
            kk = (int(r.field), int(r.unit2), int(r.sid2))
            if kk in pos:
                ra_, dec_, mg_ = pos[kk]
                targets.append(dict(kind="knownRR_control", ra=ra_, dec=dec_, mag146=mg_))
    crows = []
    for tg in targets:
        m62, n62 = measure_colour(tg["ra"], tg["dec"], "F087")  # Amendment A3: F062 footprint does not cover the fields
        m213, n213 = measure_colour(tg["ra"], tg["dec"], "F213")
        c62 = (m62 - tg["mag146"]) if np.isfinite(m62) else np.nan  # F087-F146
        c213 = (tg["mag146"] - m213) if np.isfinite(m213) else np.nan
        ok = bool(np.isfinite(c62) and np.isfinite(c213) and -0.5 <= c62 <= 5.0 and -1.0 <= c213 <= 3.5)
        chk = bool(np.isfinite(c62) and np.isfinite(c213))
        crows.append(dict(**tg, mag087=m62, n087=n62, mag213=m213, n213=n213,
                          col_087_146=c62, col_146_213=c213, colour_checked=int(chk), colour_pass=int(ok)))
        print("colour", tg["kind"], f"{c62:.2f}" if np.isfinite(c62) else "nan", flush=True)
    pd.DataFrame(crows).to_csv(os.path.join(W, "results/colour_results.csv"), index=False)
    # ---- Skydex check (control + candidates)
    lines = []
    def skydex(ra, dec, rad):
        try:
            cp = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "code/skydex/match.py"),
                                 str(ra), str(dec), str(rad)], capture_output=True, text=True, timeout=120,
                                cwd=ROOT)
            return (cp.stdout + cp.stderr).strip()[:2000]
        except Exception as e:
            return f"not checked: {e}"
    lines.append("CONTROL AT2026amvp cone 263.03981 73.05540 10:")
    lines.append(skydex(263.03981, 73.05540, 10))
    for _, r in PR.iterrows():
        if r.get("pix_pass", 0) == 1 or len(PR) <= 5:
            lines.append(f"CANDIDATE ra={r.ra} dec={r.dec} radius 2:")
            lines.append(skydex(float(r.ra), float(r.dec), 2))
    open(os.path.join(W, "results/skydex_checks.txt"), "w").write("\n".join(lines) + "\n")
    print("pixel+colour+skydex done; pixel passers:",
          int(PR.pix_pass.sum()) if len(PR) and "pix_pass" in PR else 0)


if __name__ == "__main__":
    main()
