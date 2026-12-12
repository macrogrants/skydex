#!/usr/bin/env python
"""Step 17: Roman-only period of the known SX Phe star M13 V55 (V1580 Her), as an independent check of the Skydex entry
roman-m13-v55-period-correction (which combined ZTF and Roman).  Uses the PSF-catalogue light curves of the two dates only.
  - per-date frequency and error, weighted mean;
  - coherent two-date fit on a comb of aliases (spacing 1/gap), delta chi-square of each alias relative to the best one, in units of
    the reduced chi-square of the best fit (the per-point errors are not used; the scatter about the best fit sets the scale);
  - the same statistic at three fixed frequencies: the VSX catalogue period 0.0405050 d, the period of the existing entry
    (25.687888 c/d = 56.05759 min) and the best Roman alias.
Outputs: work/m13/results/v55_roman_only.csv, v55_roman_only.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perlib
from common import WORK
RES = os.path.join(WORK, "results")
c = pd.read_csv(os.path.join(RES, "candidates_final.csv")); r = c[c.name == "M13-R032032"].iloc[0]
L = [perlib.load_lc(getattr(r, f"det_d{d}"), d, int(getattr(r, f"sid_d{d}"))) for d in (0, 1)]
tt, yy, sd = [], [], []
for d, (t, y, e) in enumerate(L):
    t, y = perlib.clip(t, y); T = t.max() - t.min(); tt.append(t); yy.append(y)
    s = perlib.single_date(t, y, 25.75, T); sd.append(s)
w = np.array([1 / s["e_f"] ** 2 for s in sd]); fw = float((w * [s["f"] for s in sd]).sum() / w.sum()); efw = float(1 / np.sqrt(w.sum()))
t = np.r_[tt[0], tt[1]]; y = np.r_[yy[0], yy[1]]; bl = np.r_[np.zeros(len(tt[0]), int), np.ones(len(tt[1]), int)]; tref = t.mean(); t = t - tref
gap = tt[1].mean() - tt[0].mean(); span = t.max() - t.min()
fs = np.arange(24.4, 26.2, 1.0 / (60 * span)); c2 = np.array([perlib.chi2_at(t, y, f, 1, bl)[0] for f in fs])
kb = int(np.argmin(c2)); s2 = c2[kb] / (len(t) - 4)
# local minima = aliases
mins = [k for k in range(1, len(fs) - 1) if c2[k] < c2[k - 1] and c2[k] <= c2[k + 1]]
rows = [dict(kind="alias", f_cpd=fs[k], P_min=1440 / fs[k], n_alias_from_best=int(round((fs[k] - fs[kb]) * gap)), dchi2_raw=c2[k] - c2[kb], dchi2_scaled=(c2[k] - c2[kb]) / s2) for k in mins if abs(fs[k] - fs[kb]) < 8.5 / gap]
fix = [("VSX catalogue period 0.0405050 d", 1 / 0.0405050), ("existing Skydex entry, 56.05759 min", 25.687888), ("best Roman-only alias", fs[kb])]
for nm, f in fix:
    # allow the fixed value its own nearest comb tooth: chi-square at exactly f, and at the nearest local minimum within half a tooth
    ce = perlib.chi2_at(t, y, f, 1, bl)[0]; near = [k for k in mins if abs(fs[k] - f) < 0.5 / gap]; cn = min([c2[k] for k in near]) if near else np.nan
    rows.append(dict(kind="fixed: " + nm, f_cpd=f, P_min=1440 / f, n_alias_from_best=int(round((f - fs[kb]) * gap)), dchi2_raw=ce - c2[kb], dchi2_scaled=(ce - c2[kb]) / s2,
                     dchi2_scaled_nearest_tooth=(cn - c2[kb]) / s2 if near else np.nan))
T = pd.DataFrame(rows); T.to_csv(os.path.join(RES, "v55_roman_only.csv"), index=False)
txt = [f"M13 V55 = V1580 Her = M13-R032032, F146 {r.mag_f146:.2f}; Roman program 1055 F146 catalogue photometry only",
       *[f"date {d}: f = {s['f']:.4f} +/- {s['e_f']:.4f} c/d (P = {1440 / s['f']:.3f} min), semi-amplitude {100 * s['amp']:.2f} +/- {100 * s['e_amp']:.2f} percent, {s['n']} points, scatter {100 * s['rms']:.2f} percent" for d, s in enumerate(sd)],
       f"weighted mean of the two dates: f = {fw:.4f} +/- {efw:.4f} c/d, P = {1440 / fw:.3f} +/- {1440 * efw / fw ** 2:.3f} min",
       f"gap between the dates {gap:.4f} d -> alias spacing {1 / gap:.5f} c/d = {1440 / fw ** 2 / gap * 60:.2f} s in period",
       f"coherent fit: best alias f = {fs[kb]:.5f} c/d (P = {1440 / fs[kb]:.4f} min); reduced chi-square scale {s2:.3e} (scatter {100 * np.sqrt(s2):.2f} percent per point); {len(t)} points",
       "delta chi-square is given raw (in squared fractional-flux units, not meaningful by itself) and scaled by the reduced chi-square of the best fit", "", T.round(5).to_string(index=False)]
open(os.path.join(RES, "v55_roman_only.txt"), "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
