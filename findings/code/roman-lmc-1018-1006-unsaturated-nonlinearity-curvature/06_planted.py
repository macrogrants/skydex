import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, "code/muse_lmcnonlin")
"""Planted validation C5 (frozen): increment recovery on the C2b subsample,
global slope with per-(prog,filt) intercepts, identical clipped fit.
Fit convention y = alpha - k*x. Planted logR' = logR - k_inj*x must return
k' = k_base + k_inj; PASS iff 0.0035 <= (k' - k_base) <= 0.0065 for k_inj=0.005
and the zero-injection rerun returns k_base exactly (arithmetic control)."""
import json
import numpy as np, pandas as pd
from common_fit import clipped_slope_strata

W = "work/muse_lmcnonlin"
S = pd.read_parquet(f"{W}/subsample60k.parquet")
x = S["x"].to_numpy(float); y = S["logR"].to_numpy(float)
pf = (S["prog"] + "_" + S["filt"]).to_numpy()
k_base, se_base, nu = clipped_slope_strata(x, y, pf)
k_null, _, _ = clipped_slope_strata(x, y, pf)
KINJ = 0.005
k_inj, se_inj, _ = clipped_slope_strata(x, y - KINJ * x, pf)
inc = float(k_inj - k_base)
res = {"k_base_global": float(k_base), "se_base": float(se_base), "n_sub": int(len(S)),
       "n_used": int(nu), "k_null_rerun": float(k_null), "null_exact": bool(k_null == k_base),
       "k_injected_fit": float(k_inj), "increment": inc, "k_inj": KINJ,
       "pass": bool(0.0035 <= inc <= 0.0065 and k_null == k_base)}
with open(f"{W}/planted.json", "w") as fh: json.dump(res, fh, indent=1)
pd.DataFrame([res]).to_csv(f"{W}/planted.csv", index=False)
print(json.dumps(res, indent=1))
print("DONE 06_planted")
