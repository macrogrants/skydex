#!/usr/bin/env python
"""ZZ Ceti candidate RLMCV 09-011245: remaining checks.
 (a) pointing-synchronous origin: the two sinusoids refitted after removing ANY function of the exposure index modulo 108
     (the full pointing cycle) and modulo 12 (the dither cycle);
 (b) the nearest catalogued neighbours: fitted amplitude at f1 and f2 in their own light curves;
 (c) all detectors: stars with best frequency above 150 c/d and Z >= 30 that are NOT within 1.2 c/d of a harmonic of the dither
     frequency or of the 108-exposure cycle (empirical comb spacing from the artefact peak at 4 x f_dither);
 (d) companion within 0.5 arcsec: the star's mean F146 stamp minus the median of normalised stamps of isolated stars in the strip.
Output: work/lmcvar/zz/extra.json
usage (project root): python code/lmcvar/27_zz_extra.py
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
pv = importlib.import_module("07_pixverify")
ZZ = os.path.join(V.W, "zz"); S1 = os.path.join(V.W, "s1"); DET, SID = "wfi09", 11245; F1, F2 = 205.7277, 261.5806; out = {}

if __name__ == "__main__":
    meta = np.load(os.path.join(S1, f"{DET}_d1_meta.npz")); tfull = meta["t"]; good = meta["good"]
    inf = pd.read_csv(os.path.join(V.LC, f"{DET}_d1_exposures.csv")); st = pd.read_parquet(os.path.join(S1, f"{DET}_d1_stars.parquet")); R = np.load(os.path.join(S1, f"{DET}_d1_r.npy"), mmap_mode="r")
    i0 = int(np.where(st.sid.values == SID)[0][0]); nu = V.Nuisance(inf, good); t = tfull[good]; y = np.asarray(R[i0], "f8")[good]; ok = np.isfinite(y); idx = np.where(good)[0]
    B0 = nu.Q @ np.column_stack([fn(2 * np.pi * f * t) for f in (F1, F2) for fn in (np.cos, np.sin)])
    def amps(extra):
        Bx = np.column_stack([B0] + ([extra] if extra is not None else [])); c, *_ = np.linalg.lstsq(Bx[ok], y[ok], rcond=None); res = y[ok] - Bx[ok] @ c
        dof = ok.sum() - nu.npar - np.linalg.matrix_rank(Bx[ok]); cov = (res ** 2).sum() / dof * np.linalg.pinv(Bx[ok].T @ Bx[ok])
        return [dict(amp=float(np.hypot(c[2 * i], c[2 * i + 1])), err=float(np.sqrt((cov[2 * i, 2 * i] + cov[2 * i + 1, 2 * i + 1]) / 2))) for i in (0, 1)]
    fold = lambda n: (nu.Q @ np.eye(n)[idx % n])[:, 1:]
    out["pointing_cycle"] = dict(plain=amps(None), after_removing_any_function_of_index_mod_12=amps(fold(12)), after_removing_any_function_of_index_mod_108=amps(fold(108)),
                                 exposure_index_is_contiguous=bool(np.all(np.diff(inf.index.values) == 1)), n_good=int(good.sum()))
    print("pointing cycle:", json.dumps(out["pointing_cycle"]))
    # (b) neighbours
    cd = np.cos(np.radians(st.dec.values[i0])); sep = np.hypot((st.ra.values - st.ra.values[i0]) * cd, st.dec.values - st.dec.values[i0]) * 3600
    nb = np.where((sep < 1.6) & (sep > 0))[0]; rows = []
    def fit2(j):
        yy = np.asarray(R[j], "f8")[good]; o = np.isfinite(yy)
        if o.sum() < 300: return None
        c, *_ = np.linalg.lstsq(B0[o], yy[o], rcond=None); res = yy[o] - B0[o] @ c; s2 = (res ** 2).sum() / (o.sum() - nu.npar - 4); cov = s2 * np.linalg.inv(B0[o].T @ B0[o])
        return float(np.hypot(c[0], c[1])), float(np.hypot(c[2], c[3])), float(np.sqrt((cov[0, 0] + cov[1, 1]) / 2)), float(np.arctan2(c[1], c[0]) / (2 * np.pi)), float(np.arctan2(c[3], c[2]) / (2 * np.pi))
    tfit = fit2(i0)
    for j in nb:
        ft = fit2(j)
        if ft is None: rows.append(dict(sid=int(st.sid.values[j]), sep=float(sep[j]), f146=float(st.mag.values[j]), note="no usable light curve")); continue
        # the same fit on searched stars of the neighbour's brightness on this detector: how often is the amplitude this large by chance?
        cmp_ = np.where(st.searched.values & (np.abs(st.mag.values - st.mag.values[j]) < 0.3) & (np.arange(len(st)) != j) & (np.arange(len(st)) != i0))[0]
        if len(cmp_) > 2500: cmp_ = np.random.default_rng(1).choice(cmp_, 2500, replace=False)
        Ac = np.array([f[:2] for f in (fit2(q) for q in cmp_) if f is not None])
        rows.append(dict(sid=int(st.sid.values[j]), sep=float(sep[j]), f146=float(st.mag.values[j]), flux_ratio_to_target=float(10 ** (-0.4 * (st.mag.values[j] - st.mag.values[i0]))), amp_f1=ft[0], amp_f2=ft[1], amp_err=ft[2],
                         phase_f1_cyc=ft[3], phase_f2_cyc=ft[4], target_phase_f1_cyc=tfit[3], target_phase_f2_cyc=tfit[4], n_comparison_same_brightness=int(len(Ac)),
                         frac_comparison_amp_f1_ge=float((Ac[:, 0] >= ft[0]).mean()), frac_comparison_amp_f2_ge=float((Ac[:, 1] >= ft[1]).mean())))
    out["neighbours_within_1p6_arcsec"] = rows; print("neighbours:", json.dumps(rows))
    # (c) all detectors
    A = pd.concat([pd.read_parquet(os.path.join(S1, f"{d}_d1_stars.parquet"), columns=["sid", "det", "mag", "searched", "f", "Z"]) for d in V.DETS], ignore_index=True); A = A[A.searched & (A.f > 150)]
    fd = 243.897 / 4; fc = fd / 9; near = lambda f, f0: np.abs(f / f0 - np.round(f / f0)) * f0
    A["d_dither"] = near(A.f.values, fd); A["d_cycle"] = near(A.f.values, fc); off = A[(A.d_dither > 1.2) & (A.d_cycle > 1.2)]
    out["all_detectors_f_gt_150"] = dict(empirical_f_dither=fd, empirical_f_cycle108=fc, target_offsets=dict(f1_from_cycle_harmonic=float(near(np.array([F1]), fc)[0]), f2_from_cycle_harmonic=float(near(np.array([F2]), fc)[0]),
                                         f1_from_dither_harmonic=float(near(np.array([F1]), fd)[0]), f2_from_dither_harmonic=float(near(np.array([F2]), fd)[0]), f1_over_cycle=float(F1 / fc), f2_over_cycle=float(F2 / fc)),
                                         n_Z_ge_30=int((A.Z >= 30).sum()), n_Z_ge_30_off_harmonics=int((off.Z >= 30).sum()), n_Z_ge_24_off_harmonics=int((off.Z >= 24).sum()),
                                         off_harmonic_Z_ge_24=off[off.Z >= 24].sort_values("Z", ascending=False).round(3).to_dict("records"))
    print("all detectors f>150:", json.dumps(out["all_detectors_f_gt_150"]))
    # (d) companion within 0.5 arcsec
    z = dict(np.load(os.path.join(pv.PIX, "wfi09_c8.npz"))); infs = inf.iloc[z["use"]].reset_index(drop=True); stz = st.set_index("sid").loc[z["sid"]].reset_index()
    r, nup, goodp, quiet, cmexp = pv.strip_lc(z, stz, infs); pos = {s: i for i, s in enumerate(z["sid"])}
    imgs = {}; info = {}
    for it, s in enumerate(z["tsid"]):
        i = pos[int(s)]; Sx = z["stamps"][it].astype("f8") - z["sky"][i][:, None, None]; m = np.nanmean(Sx[goodp], axis=0); tot = np.nansum(m[5:10, 5:10])
        if not np.isfinite(tot) or tot <= 0: continue
        imgs[int(s)] = m / tot; info[int(s)] = (float(stz.mag.values[i]), float(stz.nn.values[i]), float(np.nanmean(z["off"][it, :, 0])), float(np.nanmean(z["off"][it, :, 1])))
    tm = info[SID][0]; refs = [s for s in imgs if s != SID and info[s][1] > 1.2 and abs(info[s][0] - tm) < 1.5 and abs(info[s][2]) < 0.1 and abs(info[s][3]) < 0.1]
    stack = np.array([imgs[s] for s in refs]); psf = np.median(stack, axis=0); yy, xx = np.mgrid[0:15, 0:15]; rr = np.hypot(xx - 7, yy - 7); ring = (rr > 1.6) & (rr <= 4.6)
    resid = imgs[SID] - psf; loo = np.array([np.max((imgs[s] - np.median(np.array([imgs[q] for q in refs if q != s]), axis=0))[ring]) for s in refs])
    j = np.argmax(np.where(ring, resid, -np.inf)); jy, jx = np.unravel_index(j, resid.shape)
    out["companion_within_0p5_arcsec"] = dict(n_reference_stars=len(refs), search_annulus_px=[1.6, 4.6], max_positive_residual_fraction_of_core_flux=float(resid[ring].max()), at_offset_px=[int(jx - 7), int(jy - 7)],
                                              reference_stars_same_statistic=dict(median=float(np.median(loo)), p90=float(np.percentile(loo, 90)), max=float(loo.max())), n_reference_with_larger=int((loo >= resid[ring].max()).sum()),
                                              core_residual_rms=float(np.std(resid[rr <= 1.6])), note="fractions of the flux in the central 5x5 pixels; a companion inside 1.6 px (0.18 arcsec) is not tested; catalogued neighbour at 0.73 arcsec lies outside the annulus")
    print("companion:", json.dumps(out["companion_within_0p5_arcsec"]))
    np.savez_compressed(os.path.join(ZZ, "companion_stamp.npz"), target=imgs[SID], psf=psf, resid=resid)
    json.dump(out, open(os.path.join(ZZ, "extra.json"), "w"), indent=1)
