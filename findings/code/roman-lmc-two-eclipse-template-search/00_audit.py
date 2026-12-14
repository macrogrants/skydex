import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Step 0 audit: shapes/counts/dedup globs only (no statistic printed)."""
import sys, json, glob
sys.path.insert(0, "code/muse_lmcebls")
import numpy as np, pandas as pd
from common2 import *

os.makedirs(W, exist_ok=True)
info = {}
tot = 0; tot_ref = 0
for det in DETS:
    st = load_stars(det, 1); mjd, good = load_meta(det, 1); r = load_r(det, 1)
    sid_ok = bool((st.sid.values == np.arange(len(st))).all())
    info[det] = dict(nref=len(st), searched=int(st.searched.sum()), nexp=int(len(mjd)),
                     ngood=int(good.sum()), rshape=list(r.shape),
                     tspan=float(mjd.max() - mjd.min()), sid_is_rowidx=sid_ok,
                     mjd0=float(mjd.min()), mjd1=float(mjd.max()))
    tot += int(st.searched.sum()); tot_ref += len(st)
    print(det, info[det], flush=True)
# dedup globs
deds = {}
for pat in ["code/*lmcebsat*", "work/*lmcebsat*", "skydex/*lmcebsat*",
            "code/*lmcvarnative*", "work/*lmcvarnative*", "PLAN_BACKGROUND.md", "progress-muse.md"]:
    deds[pat] = sorted(glob.glob(os.path.join(ROOT, pat)))
k1006 = os.path.join(ROOT, "work", "lmc", "ext", "p1006_cat_keys.csv")
n1006 = sum(1 for _ in open(k1006)) - 1 if os.path.exists(k1006) else None
out = dict(searched_total=tot, ref_total=tot_ref, dets=info, dedup_globs=deds, p1006_keys=n1006)
json.dump(out, open(os.path.join(W, "audit.json"), "w"), indent=1, default=str)
print(json.dumps(dict(searched_total=tot, dedup=deds, p1006_keys=n1006), indent=1))
assert tot > 1000000
for det in DETS:
    assert info[det]["sid_is_rowidx"], det
print("AUDIT OK")
