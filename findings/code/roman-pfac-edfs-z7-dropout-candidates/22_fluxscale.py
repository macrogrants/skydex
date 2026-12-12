"""Flux-scale check: catalogue 0.2 arcsec aperture fluxes divided by the point-source encircled energy (the scale used throughout) against
Euclid Q1 template-fit fluxes in the nearest band, for compact (catalogue r50 < 0.12 arcsec) and extended (r50 > 0.2 arcsec) sources of EDFS.
usage: 22_fluxscale.py -> work/highz/sel/flux_scale_euclid.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
EE = json.load(open("work/highz/ee_fractions.json"))
E = pd.concat([pd.read_parquet(f, columns=["ra", "dec", "flux_y_templfit", "flux_j_templfit", "flux_h_templfit"]) for f in sorted(glob.glob("work/highz/ext/euclid/*.parquet"))[:25]], ignore_index=True)
M = pd.read_parquet("work/highz/master/1062_0.parquet"); cd = np.cos(np.radians(-49.3)); d, i = cKDTree(np.c_[E.ra * cd, E.dec]).query(np.c_[M.ra * cd, M.dec]); ok = d * 3600 < 0.2
M = M[ok].reset_index(drop=True); X = E.iloc[i[ok]].reset_index(drop=True); rows = []
for rf, ec in (("f106", "y"), ("f129", "j"), ("f158", "h")):
    r = M["f2_" + rf] / EE[rf][1]; e = X["flux_%s_templfit" % ec] * 1000.0; mag = 31.4 - 2.5 * np.log10(r.clip(lower=1e-3))          # Euclid fluxes are in microjansky
    for lo, hi in ((19, 21), (21, 23), (23, 25), (25, 26)):
        for nm, k in (("compact", M["r50_" + rf] < 0.12), ("extended", M["r50_" + rf] > 0.2)):
            k = k & (mag > lo) & (mag < hi) & np.isfinite(e)
            rows.append(dict(roman=rf, euclid=ec.upper(), mag_lo=lo, mag_hi=hi, sources=nm, n=int(k.sum()), median_euclid_over_roman=round(float(np.nanmedian(e[k] / r[k])), 3) if k.sum() >= 5 else np.nan))
R = pd.DataFrame(rows); R.to_csv("work/highz/sel/flux_scale_euclid.csv", index=False); print(R.to_string(index=False))
