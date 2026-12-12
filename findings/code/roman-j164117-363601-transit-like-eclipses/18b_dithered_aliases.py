#!/usr/bin/env python
"""Which period aliases does the dithered F146 block of 2026-10-02 exclude?

  18b_dithered_aliases.py <prefix written by 18_dithered_f146.py>
Model: the trapezoid fitted to the events (depth 8.5 percent, total duration 0.905 h, ingress fraction 0.40) placed
one period (33.23884 d / N) before the first event; compared with the star's relative flux in the four dithered
exposures that contain it (0.2 arcsec aperture; error per exposure = scatter of the comparison stars in that
exposure).  The same comparison for no dimming.  Output: <prefix>_aliases.csv
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys
import numpy as np, pandas as pd
R = pd.read_csv(sys.argv[1] + ".csv"); DT = 33.23884 * 24.0
DEPTH, T14, FIN = 0.085, 0.905, 0.40


def trap(dt):
    x = np.abs(dt) / (T14 / 2)
    return DEPTH * np.clip((1 - x) / (2 * FIN), 0, 1)


rows = []
for flux in ("aper02_flux", "psf_flux", "aper04_flux"):
    q = R[(R.date == 0) & (R.kind == "dithered_block") & (R.flux == flux)].dropna(subset=["star_rel"])
    b = R[(R.date == 0) & (R.kind == "baseline") & (R.flux == flux)].star_rel.mean()
    y = 1 - q.star_rel.values / b; e = q.comp_scatter.values; h = q.h.values
    print(flux, "exposures at", np.round(h, 3), "dimming", np.round(y, 4), "+-", np.round(e, 4), "mean %.4f +- %.4f" % (y.mean(), np.sqrt((e ** 2).sum()) / len(e)))
    rows.append(dict(flux=flux, N=0, P_h=np.nan, predicted_mean_dimming=0.0, observed_mean_dimming=y.mean(), err=np.sqrt((e ** 2).sum()) / len(e), chi2=float(((y / e) ** 2).sum()), n=len(y)))
    for N in range(76, 87):
        P = DT / N; m = trap(h + P)
        rows.append(dict(flux=flux, N=N, P_h=P, predicted_mean_dimming=m.mean(), observed_mean_dimming=y.mean(), err=np.sqrt((e ** 2).sum()) / len(e),
                         chi2=float((((y - m) / e) ** 2).sum()), n=len(y)))
A = pd.DataFrame(rows); A["sigma_off"] = (A.predicted_mean_dimming - A.observed_mean_dimming) / A.err
A.to_csv(sys.argv[1] + "_aliases.csv", index=False)
pd.set_option("display.width", 200); print(A[A.flux == "aper02_flux"].round(4).to_string()); print(A[A.flux == "psf_flux"].round(4).to_string())
