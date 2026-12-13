"""Fix S_min from pooled scrambled screen by the Amendment-A2 formula.
Usage: 03_threshold.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); W = os.path.join(ROOT, "work/muse_bulgerrl")
vals = []
for f in sorted(glob.glob(os.path.join(W, "results/screen_f*_scrambled.csv"))):
    vals.append(pd.read_csv(f, usecols=["S_screen"]).S_screen.values)
v = np.concatenate(vals)
smin = float(max(50.0, np.percentile(v, 99)))
out = dict(S_min=smin, formula="max(50, pooled scrambled p99) (RULES Amendment A2)",
           n_scrambled=int(len(v)), scr_p50=float(np.percentile(v, 50)),
           scr_p99=float(np.percentile(v, 99)), scr_p999=float(np.percentile(v, 99.9)),
           scr_max=float(v.max()))
json.dump(out, open(os.path.join(W, "results/threshold.json"), "w"), indent=1)
print(out)
