import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("00_sample")
OUT=pathlib.Path("work/muse_gaiadr41043xp")
SRC="work/muse_1043deepvar/parent.csv"
t=pd.read_csv(SRC)
print("parent rows",len(t),flush=True)
t["c062_158"]=t.mag_f062-t.mag_f158
sub=t[np.isfinite(t.mag_f158)&(t.mag_f158>=15.0)&(t.mag_f158<=19.0)&np.isfinite(t.mag_f062)&(t.nn_med>=2.0)].copy()
print("sample (mag_f158 15-19, mag_f062 finite, nn_med>=2):",len(sub),flush=True)
print("ra range",sub.ra.min(),sub.ra.max(),"dec",sub.dec.min(),sub.dec.max(),flush=True)
for lo,hi in [(2,3),(3,5),(5,1e9)]:
    print(f" nn_med [{lo},{hi}): {int(((sub.nn_med>=lo)&(sub.nn_med<hi)).sum())}",flush=True)
for lo,hi in [(15,16),(16,17),(17,18),(18,19.01)]:
    print(f" mag_f158 [{lo},{hi}): {int(((sub.mag_f158>=lo)&(sub.mag_f158<hi)).sum())}",flush=True)
print("c062_158 finite",int(np.isfinite(sub.c062_158).sum()),flush=True)
sub.to_parquet(OUT/"roman_bright_1043.parquet",index=False)
json.dump(dict(parent=int(len(t)),sample=int(len(sub))),open(OUT/"sample_counts.json","w"),indent=1)
print("done")
