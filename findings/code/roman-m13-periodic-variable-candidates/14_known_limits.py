#!/usr/bin/env python
"""Roman light-curve limits for catalogued short-period variables that the blind search did NOT flag.

For every catalogue variable (Clement, VSX, Gaia DR3) with period < 1 d and a searched Roman star within 0.3 arcsec,
measure on each date: robust scatter, 2-98 percentile range of 12-exposure means (in mmag), slope across the date,
the strongest periodogram peak, and the amplitude of a sinusoid at the catalogue frequency and at twice that frequency.
The expected F146 range is not known (catalogue amplitudes are optical), so the table gives measurements only.
Output: work/m13/results/known_limits.csv
"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perlib
from common import WORK
RES = os.path.join(WORK, "results")
k = pd.read_csv(os.path.join(RES, "known_recovery.csv"))
st = pd.read_parquet(os.path.join(RES, "startable.parquet"), columns=["det", "date", "sid", "ra", "dec", "mag", "qual", "ls_p1", "ls_f1", "sig_eff", "sat_frac", "nn"])
from scipy.spatial import cKDTree
rows = []
sel = k[k.src.isin(["Clement", "VSX", "GaiaDR3"]) & (k.period_d < 1.0)]
for d in (0, 1):
    s = st[(st.date == d) & st.qual].reset_index(drop=True)
    cd = np.cos(np.radians(36.46))
    tree = cKDTree(np.c_[s.ra * cd, s.dec] * 3600.0)
    dist, idx = tree.query(np.c_[sel.ra * cd, sel.dec] * 3600.0)
    for (i, r), dd, j in zip(sel.iterrows(), dist, idx):
        if dd > 0.3: continue
        ss = s.iloc[j]
        t, y, e = perlib.load_lc(ss.det, d, int(ss.sid))
        g = np.isfinite(y); t, y = t[g], y[g]; e = np.full(len(y), e)
        if len(y) < 200: continue
        nb = len(y) // 12; yb = y[:nb * 12].reshape(nb, 12).mean(1); tb = t[:nb * 12].reshape(nb, 12).mean(1)
        rng = np.percentile(yb, 98) - np.percentile(yb, 2)
        out = dict(src=r.src, name=r["name"], type=r.type, period_d=r.period_d, cat_mag=r.kmag, cat_amp_mag=r.kamp, date=d, det=ss.det, sid=int(ss.sid), sep=dd, mag_f146=ss.mag,
                   sat_frac=ss.sat_frac, rms_mmag=1085.7 * 1.4826 * np.median(np.abs(y - np.median(y))), range_binned_mmag=1085.7 * rng,
                   slope_mmag_per_h=1085.7 * np.polyfit(tb, yb, 1)[0] / 24.0, ls_p1=ss.ls_p1, ls_per_h=24 / ss.ls_f1)
        for nm, f in (("fcat", 1 / r.period_d), ("2fcat", 2 / r.period_d)):
            A = np.c_[np.ones_like(t), np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t), t - t.mean()]
            w = 1 / e; c, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
            cov = np.linalg.inv((A * w[:, None]).T @ (A * w[:, None])); chi = np.sum(((y - A @ c) * w) ** 2) / (len(y) - 4)
            amp = np.hypot(c[1], c[2]); ea = np.sqrt(0.5 * (cov[1, 1] + cov[2, 2]) * max(chi, 1))
            out[f"semiamp_{nm}_mmag"] = 1085.7 * amp; out[f"e_semiamp_{nm}_mmag"] = 1085.7 * ea
        rows.append(out)
o = pd.DataFrame(rows).sort_values(["name", "src", "date"])
o.to_csv(os.path.join(RES, "known_limits.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
print(o[["src", "name", "type", "period_d", "cat_mag", "cat_amp_mag", "date", "det", "mag_f146", "sat_frac", "rms_mmag", "range_binned_mmag", "ls_p1", "semiamp_fcat_mmag", "e_semiamp_fcat_mmag", "semiamp_2fcat_mmag"]].round(3).to_string())
