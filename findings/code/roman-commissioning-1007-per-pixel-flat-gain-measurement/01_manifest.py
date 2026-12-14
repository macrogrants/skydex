"""muse_1007flatpix 01_manifest: frozen 64-exposure sample copied read-only
from muse_1007skyflat/sample.csv, plus the frozen stratified random split
(RULES.md). Outputs work/muse_1007flatpix/sample.csv + manifest_report.txt."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
OUT="work/muse_1007flatpix"
SRC="work/muse_1007skyflat/sample.csv"
if not os.path.exists(SRC):
    raise SystemExit(f"sample source missing (read-only): {SRC}")
man=pd.read_csv(SRC,dtype={"exp":str})
assert len(man)==64, len(man)
assert man["filt"].nunique()==8 and set(man["repeat"])=={2,3}
assert set(man["pointing_half"])=={"early","late"}
# frozen stratified random split: per (filt,pointing_idx) in sorted order,
# seeded coin flip decides which repeat goes to R1.
rng=np.random.default_rng(20261214)
assign={}
for (filt,pidx),g in man.sort_values(["filt","pointing_idx","repeat"]).groupby(["filt","pointing_idx"],sort=True):
    exps=sorted(g["exp"].astype(str))
    assert len(exps)==2
    r1=exps[0] if rng.random()<0.5 else exps[1]
    for e in exps:
        assign[e]="R1" if e==r1 else "R2"
man["rhalf"]=[assign[str(e)] for e in man["exp"]]
assert (man["rhalf"]=="R1").sum()==32 and (man["rhalf"]=="R2").sum()==32
# per filter each random half must contain one exposure per pointing
for (filt,pidx),g in man.groupby(["filt","pointing_idx"]):
    assert set(g["rhalf"])=={"R1","R2"}
os.makedirs(OUT,exist_ok=True)
man.to_csv(f"{OUT}/sample.csv",index=False)
lines=[f"manifest {pd.Timestamp.utcnow().isoformat()}",
 f"source sample (read-only): {SRC}",
 f"sample exposures: {len(man)} (8 filters x pointings [0,5,11,16] x repeats 2,3); det-exposures={len(man)*18}; groups=144",
 "pointing halves: early(pointings 0,5)=%d late(11,16)=%d"%((man.pointing_half=="early").sum(),(man.pointing_half=="late").sum()),
 "random halves: R1=%d R2=%d (stratified by pointing, seed 20261214)"%((man.rhalf=="R1").sum(),(man.rhalf=="R2").sum()),
 "filters: "+", ".join(sorted(man.filt.unique())),
 "sample exps: "+", ".join(man.exp.astype(str))]
open(f"{OUT}/manifest_report.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
