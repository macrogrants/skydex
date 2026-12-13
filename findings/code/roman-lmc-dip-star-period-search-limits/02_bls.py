#!/usr/bin/env python
import os,sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_lmcdipperiods")
import numpy as np, pandas as pd
from blslib import bls_best, vet, scramble_y
W="work/muse_lmcdipperiods"
U=pd.read_csv(f"{W}/stars_unified.csv"); Z=np.load(f"{W}/lc_cache.npz",allow_pickle=True)
rows=[]
def run_one(i,kind,seed):
 n=int(Z["n"][i]); t=Z["t"][i,:n]; y=Z["y"][i,:n].copy(); dy=Z["dy"][i,:n]; dt=Z["date"][i,:n]
 if kind=="scr": y=scramble_y(y,dt,seed)
 elif kind=="inv": y=-y
 b=bls_best(t,y,dy)
 if b is None: return None
 v=vet(t,y,dy,dt,b,float(U.depth_cat[i]))
 return dict(idx=i,name=U.name[i],source=U.source[i],kind=kind,seed=seed,P=b["P"],power=b["power"],dur=b["dur"],t0=b["t0"],depth_bls=b["depth_bls"],power2=b["power2"],P2=b["P2"],
  SNR_fold=v["SNR_fold"],depth_fold=v["depth_fold"],n_in=v["n_in"],n_conf=v["n_conf"],n_contra=v["n_contra"],n_cov=v["n_cov"],passer=v["passer"],depth_cat=float(U.depth_cat[i]),dur_h=float(U.dur_h[i]),n_events_cat=int(U.n_events_cat[i]))
for i in range(len(U)):
 for kind,seed in [("real",0),("scr",20261212+i),("scr",20261213+i),("scr",20261214+i),("inv",0)]:
  r=run_one(i,kind,seed)
  if r: rows.append(r)
 if i%200==0: print("done",i,flush=True)
R=pd.DataFrame(rows); R.to_csv(f"{W}/bls_results.csv",index=False)
print(R.groupby("kind").passer.agg(["sum","count"]))
print(R[R.kind=="real"].sort_values("SNR_fold",ascending=False).head(20).to_string())
