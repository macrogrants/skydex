"""POST HOC (E18): list the ZTF points of SDSS J134604.41+494957.3 more than 5 robust sigma fainter than the band median (rule T5 count),
with date, band, field and catalogue flags, to see whether they cluster.  -> work/wd/fu/faint_points_1400.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np, pandas as pd
z = pd.read_csv("work/wd/fu/raw/1400/ztf_target.csv"); z = z[(z.catflags == 0) & (z.magerr > 0)].copy(); z["y"] = z.mag - z.groupby("oid").mag.transform("median")
out = []
for b, q in z.groupby("filtercode"):
    s = 1.4826 * np.median(np.abs(q.y - q.y.median())); f = q[q.y - q.y.median() > 5 * s].copy(); f["robust_sigma"] = s; f["n_sigma"] = (f.y - q.y.median()) / s; out.append(f)
F = pd.concat(out).sort_values("hjd"); cols = [c for c in ("hjd", "mjd", "filtercode", "field", "ccdid", "qid", "oid", "mag", "magerr", "y", "n_sigma", "airmass", "limitmag") if c in F.columns]
F[cols].to_csv("work/wd/fu/faint_points_1400.csv", index=False); print(F[cols].round(4).to_string()); print("nights:", sorted(set(np.floor(F.hjd - 0.5).astype(int))))
