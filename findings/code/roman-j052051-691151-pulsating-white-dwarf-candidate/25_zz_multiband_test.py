#!/usr/bin/env python
"""ZZ Ceti candidate RLMCV 09-011245: the two periods in the independent eight-filter series of program 1006
(2026-11-09/10, 480 exposures of 66 s covering the star), and per-filter mean fluxes for the energy distribution.

Rule fixed before this script was first run (recorded in CUTS.md, amendment Z1): the test statistic is the largest
Z of a single sinusoid, common fractional amplitude in all filters, inverse-variance weights per filter, at trial
frequencies within f +- 1/T of each of the two date-B frequencies (f1 = 205.73, f2 = 261.58 c/d); the comparison
sample is every date-B reference star within 60 arcsec with F146 within 1.0 mag of the target and >= 80 percent of
the exposures; a period counts as recovered if no more than 1 percent of comparison stars reach the target's Z.
Output: work/lmcvar/zz/multiband_test.json, multiband_lightcurve.csv, multiband_periodogram.csv, multiband_amp_by_filter.csv, sed_roman.csv
usage (project root): python code/lmcvar/25_zz_multiband_test.py
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np, pandas as pd
from astropy.time import Time
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
ZZ = os.path.join(V.W, "zz"); SID = 11245; F1, F2 = 205.7277, 261.5806
FILTS = ["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"]
BAD = (1 << 1) | (1 << 12)

if __name__ == "__main__":
    X = pd.read_csv(os.path.join(ZZ, "multiband_exposures.csv"), dtype={"det": str}); X = X[X.status == "ok"].copy()
    X["mjd"] = (Time(list(X.start_time), format="isot", scale="utc").mjd + Time(list(X.end_time), format="isot", scale="utc").mjd) / 2
    Fl = pd.read_parquet(os.path.join(ZZ, "multiband_flux.parquet")).merge(X[["exp", "program", "filt", "mjd", "det"]], on="exp")
    Fl = Fl[(Fl.flux > 0) & ((Fl.pflag & BAD) == 0)]
    st = pd.read_csv(os.path.join(ZZ, "multiband_stars.csv")); tmag = float(st[st.sid == SID].mag.iloc[0])
    out = {"coverage": X.groupby(["program", "filt"]).size().unstack(fill_value=0).to_dict()}
    # ---- per-filter mean fluxes of the target (all programs), for the energy distribution
    sed = []
    for (prog, f), g in Fl[Fl.sid == SID].groupby(["program", "filt"]):
        m = np.median(g.flux); sd = 1.4826 * np.median(np.abs(g.flux - m)) if len(g) > 2 else np.std(g.flux)
        sed.append(dict(program=prog, filt=f, n=len(g), flux_nJy=m, rms_nJy=sd, err_nJy=sd / np.sqrt(len(g)), ab=31.4 - 2.5 * np.log10(m), ab_err=1.0857 * sd / np.sqrt(len(g)) / m, median_cat_err_nJy=float(np.median(g.err)), mjd_min=g.mjd.min(), mjd_max=g.mjd.max()))
    S = pd.DataFrame(sed); S.round(5).to_csv(os.path.join(ZZ, "sed_roman.csv"), index=False); print(S.round(4).to_string(index=False))
    # ---- program 1006 series
    D = Fl[Fl.program == 1006].copy(); E = X[X.program == 1006].sort_values("mjd"); t0 = E.mjd.min(); T = E.mjd.max() - t0
    exps = E.exp.values; ei = {e: i for i, e in enumerate(exps)}; sids = np.sort(D.sid.unique()); si = {s: i for i, s in enumerate(sids)}
    A = np.full((len(sids), len(exps)), np.nan); A[D.sid.map(si).values, D.exp.map(ei).values] = D.flux.values
    filt = E.filt.values; t = E.mjd.values - t0; mag = st.set_index("sid").mag.reindex(sids).values
    r = np.full_like(A, np.nan); w = np.zeros_like(A)
    for f in FILTS:
        c = filt == f; a = A[:, c]; med = np.nanmedian(a, axis=1, keepdims=True); rr = a / med - 1
        # common mode: median over stars brighter than F146 21.5 with complete coverage in this filter
        ref = (mag < 21.5) & (np.isfinite(rr).mean(1) > 0.9) & (sids != SID)
        s0 = 1.4826 * np.nanmedian(np.abs(rr - np.nanmedian(rr, axis=1, keepdims=True)), axis=1); ref &= s0 < 2 * np.nanmedian(s0[ref])
        cm = np.nanmedian(rr[ref], axis=0); rr = rr - cm[None]
        rr -= np.nanmedian(rr, axis=1, keepdims=True); sd = 1.4826 * np.nanmedian(np.abs(rr), axis=1, keepdims=True)
        rr[np.abs(rr) > 5 * sd] = np.nan                      # single wild points
        r[:, c] = rr; w[:, c] = np.where(np.isfinite(rr), 1 / np.maximum(sd, 1e-4) ** 2, 0)
        out.setdefault("rms_target_by_filter", {})[f] = float(sd[si[SID], 0]); out.setdefault("n_ref_by_filter", {})[f] = int(ref.sum())
    y = np.nan_to_num(r); ok = np.isfinite(r)
    cover = ok.mean(1); it = si[SID]
    comp = (np.abs(mag - tmag) <= 1.0) & (cover >= 0.8) & (sids != SID)
    print("program 1006: %d exposures, T = %.3f d, target coverage %.2f, comparison stars %d" % (len(exps), T, cover[it], comp.sum()))

    def zstat(fgrid):
        """weighted single-sinusoid Z for every star at each frequency (per-filter means already removed)"""
        Z = np.empty((len(y), len(fgrid))); amp = np.empty_like(Z); n = ok.sum(1); yy = (w * y * y).sum(1)
        for k, f in enumerate(fgrid):
            c = np.cos(2 * np.pi * f * t); s = np.sin(2 * np.pi * f * t)
            # remove per-filter weighted means of the basis for each star (approximation: unweighted per-filter mean over valid points)
            CC = (w * c * c).sum(1); SS = (w * s * s).sum(1); CS = (w * c * s).sum(1); YC = (w * y * c).sum(1); YS = (w * y * s).sum(1)
            den = CC * SS - CS ** 2; a = (YC * SS - YS * CS) / den; b = (YS * CC - YC * CS) / den
            red = a * YC + b * YS; Z[:, k] = (n - 8 - 2) / 2 * red / np.maximum(yy - red, 1e-30); amp[:, k] = np.hypot(a, b)
        return Z, amp
    res = {}
    for lab, f0 in (("f1", F1), ("f2", F2)):
        fg = f0 + np.linspace(-1, 1, 41) / T; Z, amp = zstat(fg); k = np.argmax(Z, axis=1); zmax = Z[np.arange(len(Z)), k]
        zt = zmax[it]; zc = zmax[comp]
        res[lab] = dict(f_date_B=f0, f_best=float(fg[k[it]]), P_best_s=float(86400 / fg[k[it]]), Z_target=float(zt), amp_target=float(amp[it, k[it]]), n_comparison=int(comp.sum()), n_comparison_ge_target=int((zc >= zt).sum()),
                        p_empirical=float(((zc >= zt).sum() + 1) / (comp.sum() + 1)), comparison_Z_median=float(np.median(zc)), comparison_Z_p99=float(np.percentile(zc, 99)), comparison_Z_max=float(zc.max()))
        print(lab, json.dumps(res[lab]))
    out["test_1006"] = res
    # sensitivity: inject the date-B fractional amplitudes into every comparison star (random phase)
    rng = np.random.default_rng(20261211); y_keep = y.copy(); sens = {}
    for lab, f0, a0 in (("f1", F1, 0.00418), ("f2", F2, 0.00348)):
        fg = f0 + np.linspace(-1, 1, 41) / T; hits = []; z99 = np.percentile(zstat(fg)[0].max(1)[comp], 99)
        for rep in range(5):
            ph = rng.uniform(0, 2 * np.pi, len(y))[:, None]; y[:] = y_keep + np.where(ok, a0 * np.cos(2 * np.pi * f0 * t[None] + ph), 0)
            hits.append((zstat(fg)[0].max(1)[comp] > z99).mean())
        y[:] = y_keep; sens[lab] = dict(amp_injected=a0, z99_uninjected=float(z99), detection_probability=float(np.mean(hits)))
    out["sensitivity_1006"] = sens; print("sensitivity:", json.dumps(sens))
    # blind: whole band 150-360 c/d for the target and comparison stars
    fg = np.arange(150, 360, 1 / (8 * T)); Z, amp = zstat(fg); kt = np.argsort(Z[it])[::-1]
    # top separated peaks of the target
    peaks = []
    for k in kt:
        if all(abs(fg[k] - p[0]) > 1.5 / T for p in peaks): peaks.append((float(fg[k]), float(Z[it, k]), float(amp[it, k])))
        if len(peaks) == 5: break
    pd.DataFrame(dict(f_cd=fg, period_s=86400 / fg, Z_target=Z[it], amp_target=amp[it], Z_comparison_median=np.median(Z[comp], axis=0), Z_comparison_p99=np.percentile(Z[comp], 99, axis=0))).round(4).to_csv(os.path.join(ZZ, "multiband_periodogram.csv"), index=False)
    zb = Z.max(1); out["blind_1006"] = dict(band=[150, 360], target_top_peaks=[dict(f=p[0], P_s=86400 / p[0], Z=p[1], amp=p[2]) for p in peaks], target_band_max=float(zb[it]), comparison_band_max_median=float(np.median(zb[comp])),
                              comparison_band_max_p99=float(np.percentile(zb[comp], 99)), n_comparison_band_max_ge_target=int((zb[comp] >= zb[it]).sum()), n_comparison=int(comp.sum()))
    print("blind:", json.dumps(out["blind_1006"]))
    # per-filter amplitude at the best f1 and f2 (phase free per filter) and joint two-frequency fit with common phase
    per = []
    for lab in ("f1", "f2"):
        f = res[lab]["f_best"]
        for fl in FILTS:
            c = (filt == fl) & ok[it]; B = np.c_[np.cos(2 * np.pi * f * t[c]), np.sin(2 * np.pi * f * t[c]), np.ones(c.sum())]
            co, *_ = np.linalg.lstsq(B, y[it, c], rcond=None); rs = y[it, c] - B @ co; s2 = (rs ** 2).sum() / (c.sum() - 3); cov = s2 * np.linalg.inv(B.T @ B)
            per.append(dict(mode=lab, filt=fl, n=int(c.sum()), amp=float(np.hypot(co[0], co[1])), amp_err=float(np.sqrt((cov[0, 0] + cov[1, 1]) / 2)), phase_cyc=float(np.arctan2(co[1], co[0]) / (2 * np.pi)), rms=float(np.sqrt(s2))))
    Pf = pd.DataFrame(per); Pf.round(5).to_csv(os.path.join(ZZ, "multiband_amp_by_filter.csv"), index=False); print(Pf.round(4).to_string(index=False))
    lc = pd.DataFrame(dict(mjd_mid=E.mjd.values, hours=t * 24, filt=filt, det=E.det.values, resid=r[it], weight_sd=np.where(w[it] > 0, 1 / np.sqrt(np.maximum(w[it], 1e-12)), np.nan), flux_nJy=A[it]))
    lc.round(6).to_csv(os.path.join(ZZ, "multiband_lightcurve.csv"), index=False)
    json.dump(out, open(os.path.join(ZZ, "multiband_test.json"), "w"), indent=1, default=str)
