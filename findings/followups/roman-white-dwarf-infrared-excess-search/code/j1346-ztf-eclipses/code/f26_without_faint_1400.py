"""POST HOC (E18): is the 0.21499 d peak of SDSS J134604.41+494957.3 made by the 7 faint points? g+r periodogram (as T2: floating mean,
0.03-20 d, step 1/(10 span)) with and without them; per-band sinusoid amplitudes at the peak without them.  -> work/wd/fu/without_faint_1400.json"""
import os, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle
P0 = json.load(open("work/wd/fu/ztf_1400_before_inject.json"))["peak"]["period_d"]
z = pd.read_csv("work/wd/fu/raw/1400/ztf_target.csv"); z = z[(z.catflags == 0) & (z.magerr > 0)].copy(); z["y"] = z.mag - z.groupby("oid").mag.transform("median"); z["t"] = z.hjd - 2400000.5
F = pd.read_csv("work/wd/fu/faint_points_1400.csv"); bad = z.hjd.round(6).isin(F.hjd.round(6))
res = dict(post_hoc=True, period_tested_d=P0, n_faint_removed=int(bad.sum()))
for lab, d in (("all", z), ("without_faint", z[~bad])):
    q = d[d.filtercode.isin(["zg", "zr"])]; span = q.t.max() - q.t.min(); f = np.arange(1 / 20.0, 1 / 0.03, 1 / (10 * span))
    p = LombScargle(q.t, q.y, q.magerr, fit_mean=True).power(f); k = int(np.argmax(p)); kk = int(np.argmin(np.abs(f - 1 / P0)))
    win = slice(max(kk - 20, 0), kk + 21); j = win.start + int(np.argmax(p[win]))
    amp = {}
    for b, qb in d.groupby("filtercode"):
        w = 2 * np.pi * qb.t.values / P0; A = np.column_stack([np.ones(len(qb)), np.cos(w), np.sin(w)]) / qb.magerr.values[:, None]; cov = np.linalg.inv(A.T @ A); pp = cov @ A.T @ (qb.y.values / qb.magerr.values)
        r = qb.y.values / qb.magerr.values - A @ pp; sc = max(1.0, float(r @ r) / (len(qb) - 3)); a = float(np.hypot(pp[1], pp[2])); J = np.array([0, pp[1] / a, pp[2] / a]); amp[b] = dict(n=len(qb), amp=a, e_amp=float(np.sqrt(J @ cov @ J * sc)))
    res[lab] = dict(n_gr=len(q), highest_peak_period_d=float(1 / f[k]), highest_power=float(p[k]), power_near_P0=float(p[j]), period_near_P0=float(1 / f[j]), rank_note="highest" if abs(1 / f[k] - P0) / P0 < 1e-3 else "not highest", amplitudes_at_P0=amp)
json.dump(res, open("work/wd/fu/without_faint_1400.json", "w"), indent=1); print(json.dumps(res, indent=1))
