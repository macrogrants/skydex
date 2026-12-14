import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
OUT=pathlib.Path("work/muse_gaiadr41007xp"); OUT.mkdir(parents=True,exist_ok=True)
SRC="work/muse_1007orphan/sample_1007.parquet"
t=pd.read_parquet(SRC)
print("parent rows (n_det>=3 clusters)",len(t),flush=True)
sub=t[np.isfinite(t.mag)&(t.mag>=15.0)&(t.mag<=20.0)&(t.nn_arcsec>=2.0)&(t.sharp_med>=0.3)&(t.sharp_med<=1.3)].copy()
print("sample (15<=F146<=20, nn>=2, sharp in [0.3,1.3]):",len(sub),flush=True)
print("ra range",sub.ra.min(),sub.ra.max(),"dec",sub.dec.min(),sub.dec.max(),flush=True)
for lo,hi in [(2,3),(3,5),(5,1e9)]:
    print(f" nn [{lo},{hi}): {int(((sub.nn_arcsec>=lo)&(sub.nn_arcsec<hi)).sum())}",flush=True)
for lo,hi in [(15,16),(16,17),(17,18),(18,19),(19,20.01)]:
    print(f" F146 [{lo},{hi}): {int(((sub.mag>=lo)&(sub.mag<hi)).sum())}",flush=True)
sub.to_parquet(OUT/"roman_sample_1007.parquet",index=False)
json.dump(dict(parent=int(len(t)),sample=int(len(sub))),open(OUT/"sample_counts.json","w"),indent=1)
print("done")
