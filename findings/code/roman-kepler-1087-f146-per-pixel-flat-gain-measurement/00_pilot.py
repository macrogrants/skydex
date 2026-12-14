"""muse_kepflatpix 00_pilot: determinism mechanics only (RULES.md).
One sample frame (first sample exposure, wfi01) measured twice through
the identical path; require identical usable masks, kept blocks >=100
and max|f1-f2| == 0. No pattern statistic is computed."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"code/muse_kepflatpix")
import numpy as np, pandas as pd
import pixlib
W="work/muse_kepflatpix"
man=pd.read_csv(f"{W}/sample.csv", dtype={"exp":str})
r=man.iloc[0]; exp=str(r["exp"]); det="wfi01"
a=pixlib.measure_frame_full(exp,det)
b=pixlib.measure_frame_full(exp,det)
same_u=bool(np.array_equal(a["usable"],b["usable"]))
same_ub=bool(np.array_equal(a["usable_b"],b["usable_b"]))
m=np.isfinite(a["f"])&np.isfinite(b["f"])
maxd=float(np.max(np.abs(a["f"][m]-b["f"][m]))) if m.any() else np.nan
maxG=float(np.nanmax(np.abs(a["G"]-b["G"]))) if np.isfinite(a["G"]).any() else np.nan
ok = same_u and same_ub and a["nblocks"]>=100 and maxd==0.0 and maxG==0.0
lines=[f"pilot {exp} {det} shape={a['shape']} nblocks={a['nblocks']} frac0={a['frac0']:.4f}",
 f"same_usable={same_u} same_usable_bright={same_ub} maxabs_df={maxd} maxabs_dG={maxG}",
 f"status={'PASS' if ok else 'FAIL'}"]
open(f"{W}/pilot_report.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
if not ok:
    raise SystemExit("pilot FAIL")
