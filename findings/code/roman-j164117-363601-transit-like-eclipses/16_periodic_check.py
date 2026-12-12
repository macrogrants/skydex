#!/usr/bin/env python
"""Is the 10.5-h periodicity that the M13 variable-star list gives for M13-R257646 anything other than the dip itself?

  16_periodic_check.py <lightcurve.csv of the entry> <out json>
For each date: least-squares sinusoid (free amplitude and phase, plus a constant) at the listed frequency
(2.2861 cycles/day) and on a grid of 1.2 to 4 cycles/day, (1) on all points, (2) with the dip masked (+-0.75 h),
(3) on a noiseless trapezoid dip sampled at the same times (what a single dip alone gives), (4) on the residual
after subtracting the fitted trapezoid.  Errors from the scatter of the masked residuals.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np, pandas as pd

F0 = 2.286086      # cycles/day, joint frequency in the M13 list


def sinfit(t_h, y, f_cpd):
    w = 2 * np.pi * f_cpd / 24.0
    A = np.c_[np.ones_like(t_h), np.cos(w * t_h), np.sin(w * t_h)]
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    r = y - A @ c
    cov = np.linalg.inv(A.T @ A) * r.var(ddof=3)
    amp = float(np.hypot(c[1], c[2]))
    e = float(np.sqrt((c[1] ** 2 * cov[1, 1] + c[2] ** 2 * cov[2, 2]) / max(amp ** 2, 1e-30)))
    return amp, e, float(((y - y.mean()) ** 2).sum() - (r ** 2).sum())


def trap(t, depth, T14, fin):
    x = np.abs(t) / (T14 / 2)
    return -depth * np.clip((1 - x) / max(fin * 2, 1e-6), 0, 1)


d = pd.read_csv(sys.argv[1]); out = {}
for date, g in d.groupby("date"):
    g = g[np.isfinite(g.flux_rel_ap02)]
    t = g.hours_from_mid_event.values; y = g.flux_rel_ap02.values
    m = np.abs(t) > 0.75
    # trapezoid fitted on +-3 h
    best = None
    for depth in np.arange(0.06, 0.11, 0.002):
        for T14 in np.arange(0.7, 1.15, 0.02):
            for fin in (0.3, 0.35, 0.4, 0.45, 0.5):
                mod = trap(t, depth, T14, fin); c2 = ((y - np.median(y[m]) - mod) ** 2)[np.abs(t) < 3].sum()
                if best is None or c2 < best[0]: best = (c2, depth, T14, fin)
    mod = trap(t, *best[1:])
    res = {"n": int(len(t)), "span_h": float(np.ptp(t)), "trapezoid": dict(depth=float(best[1]), T14_h=float(best[2]), ingress_frac=float(best[3])),
           "rms_masked": float(np.std(y[m]))}
    for name, tt, yy in (("all_points", t, y), ("dip_masked", t[m], y[m]), ("dip_model_only", t, mod), ("dip_subtracted", t, y - mod)):
        a, e, dc = sinfit(tt, yy - np.median(yy), F0)
        fg = np.arange(1.2, 4.001, 0.02); amps = np.array([sinfit(tt, yy - np.median(yy), f)[0] for f in fg])
        res[name] = dict(amp_at_listed_f=a, amp_err=e, dchi2_like=dc, max_amp_on_grid=float(amps.max()), f_of_max=float(fg[amps.argmax()]),
                         median_amp_on_grid=float(np.median(amps)))
    out[str(date)] = res
    print(date, json.dumps(res, indent=1))
json.dump(out, open(sys.argv[2], "w"), indent=1)
