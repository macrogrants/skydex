import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
OUT=pathlib.Path("work/muse_bulgegaia4xp"); OUT.mkdir(parents=True,exist_ok=True)
SRC="work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet"
t=pd.read_parquet(SRC)
print("parent rows",len(t),flush=True)
t["c062_213"]=t.ref_F062-t.ref_F213
t["c184_213"]=t.ref_F184-t.ref_F213
sub=t[np.isfinite(t.ref_F213)&(t.ref_F213>=15.0)&(t.ref_F213<=19.0)&(t.nn_d>=2.0)].copy()
print("sample (15<=F213<=19, nn_d>=2):",len(sub),flush=True)
print("ra range",sub.ra.min(),sub.ra.max(),"dec",sub.dec.min(),sub.dec.max(),flush=True)
for lo,hi in [(2,3),(3,5),(5,1e9)]:
    print(f" nn_d [{lo},{hi}): {int(((sub.nn_d>=lo)&(sub.nn_d<hi)).sum())}",flush=True)
for lo,hi in [(15,16),(16,17),(17,18),(18,19.01)]:
    print(f" F213 [{lo},{hi}): {int(((sub.ref_F213>=lo)&(sub.ref_F213<hi)).sum())}",flush=True)
print("c062_213 finite",int(np.isfinite(sub.c062_213).sum()),"c184_213 finite",int(np.isfinite(sub.c184_213).sum()),flush=True)
sub.to_parquet(OUT/"roman_bright_1054.parquet",index=False)
json.dump(dict(parent=int(len(t)),sample=int(len(sub))),open(OUT/"sample_counts.json","w"),indent=1)
print("done")
