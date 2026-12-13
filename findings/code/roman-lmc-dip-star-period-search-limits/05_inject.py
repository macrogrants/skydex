#!/usr/bin/env python
import os,sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_lmcdipperiods")
import numpy as np, pandas as pd
from blslib import bls_best, vet, scramble_y
W="work/muse_lmcdipperiods"
U=pd.read_csv(f"{W}/stars_unified.csv"); Z=np.load(f"{W}/lc_cache.npz")
rng=np.random.default_rng(777); rows=[]
for P in [0.3,0.6,1.2,2.5,5.0,10.0]:
 for depth in [0.08,0.25]:
  dur=float(np.clip(0.05*P,0.04,0.16))
  for j in range(40):
   i=int(rng.integers(len(U))); n=int(Z["n"][i]); t=Z["t"][i,:n]; y0=Z["y"][i,:n].copy(); dy=Z["dy"][i,:n]; dt=Z["date"][i,:n]
   y=scramble_y(y0,dt,777000+int(rng.integers(10**6)))
   ph0=rng.uniform(0,P); ph=((t-ph0)/P)%1.0; ine=ph*P<=dur
   yinj=y.copy(); yinj[ine]=((1+y[ine])*(1-depth)-1)
   b=bls_best(t,yinj,dy)
   if b is None: continue
   v=vet(t,yinj,dy,dt,b,depth)
   prec=bool(abs(b["P"]/P-1)<0.01); harm=bool(abs(b["P"]/(2*P)-1)<0.01 or abs(b["P"]/(P/2)-1)<0.01)
   rows.append(dict(Pinj=P,depthinj=depth,dur=dur,idx=i,Pbest=b["P"],power=b["power"],SNR_fold=v["SNR_fold"],n_conf=v["n_conf"],n_contra=v["n_contra"],passer=v["passer"],precise=prec,harmonic=harm,pass_precise=bool(v["passer"] and prec)))
R=pd.DataFrame(rows); R.to_csv(f"{W}/injections.csv",index=False)
g=R.groupby(["Pinj","depthinj"]).agg(n=("passer","size"),precise=("precise","mean"),harmonic=("harmonic","mean"),passer=("passer","mean"),pass_precise=("pass_precise","mean"))
print(g.to_string())
