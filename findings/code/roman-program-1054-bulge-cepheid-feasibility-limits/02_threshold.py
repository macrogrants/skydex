"""S_min from scrambled pooled p99 (frozen formula). Usage: 02_threshold.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
W = os.path.join(ROOT, "work/muse_bulgeceph")
scr = pd.read_csv(os.path.join(W, "results/screen_scrambled.csv"))
S = float(max(50.0, np.nanpercentile(scr.S_screen.values, 99)))
th = dict(S_min=S, formula="max(50, pooled scrambled p99) RULES frozen",
          n_scrambled=int(len(scr)), scr_p50=float(np.nanpercentile(scr.S_screen, 50)),
          scr_p99=float(np.nanpercentile(scr.S_screen, 99)),
          scr_p999=float(np.nanpercentile(scr.S_screen, 99.9)),
          scr_max=float(np.nanmax(scr.S_screen.values)))
json.dump(th, open(os.path.join(W, "results/threshold.json"), "w"), indent=1)
print(th)
