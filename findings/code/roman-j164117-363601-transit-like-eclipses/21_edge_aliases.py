#!/usr/bin/env python
"""Shortest period aliases of the M13 candidate: partial eclipses at the edges of the two series.

  21_edge_aliases.py <lightcurve.csv of the entry> <out csv>
For P = 33.23884 d / N (N = 78..88) the fitted trapezoid (depth 8.5 percent, 0.905 h, ingress fraction 0.40) is
placed one period before and after each event; chi-square of the points within 1.5 h of the predicted mid-times
with and without it (local baseline = median of the points outside the predicted eclipse).  The difference is
divided by 1.43, the reduced chi-square of the event fit.  13_fit_candidate.py only tested aliases whose extra
eclipse is at least 60 percent covered; this covers the partially covered ones.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys
import numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); DT = 33.23884 * 24; DEPTH, T14, FIN = 0.085, 0.905, 0.40


def trap(dt):
    x = np.abs(dt) / (T14 / 2)
    return DEPTH * np.clip((1 - x) / (2 * FIN), 0, 1)


rows = []
for N in range(78, 89):
    P = DT / N; c2 = c0 = 0.0; n = 0
    for date, g in d.groupby("date"):
        g = g[np.isfinite(g.flux_rel_ap02)]
        h = g.hours_from_mid_event.values; y = g.flux_rel_ap02.values; e = g.err_ap02.values
        m = trap(h + P) + trap(h - P); w = np.abs(np.abs(h) - P) < 1.5
        if w.sum() < 5: continue
        base = np.median(y[w & (m == 0)]) if (w & (m == 0)).sum() > 5 else 0.0
        c2 += (((y[w] - base + m[w]) / e[w]) ** 2).sum(); c0 += (((y[w] - base) / e[w]) ** 2).sum(); n += int((m > 0).sum())
    dc = (c2 - c0) / 1.43
    rows.append(dict(N=N, P_h=round(P, 4), points_in_predicted_eclipse=n, dchi2_scaled=round(dc, 1), sigma=round(float(np.sqrt(max(dc, 0))), 1)))
A = pd.DataFrame(rows); A.to_csv(sys.argv[2], index=False); print(A.to_string())
