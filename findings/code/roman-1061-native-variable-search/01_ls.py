import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lslib
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061varnative/results"); t0=time.time()
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); S=pd.read_csv(os.path.join(OUT,"seeds.csv")); C=pd.read_csv(os.path.join(OUT,"coverage.csv"))
searched=set(C[(C.n>=12)&(C.F062>=4)&(C.F158>=3)&(C.F213>=3)].idx.astype(int))
print("searched",len(searched),"points",len(P),flush=True)
rows=[]; groups={}
for idx,g in P.sort_values(["idx","t"]).groupby("idx"):
    idx=int(idx)
    if idx not in searched: continue
    t=g.t.values.astype(float); y=g.mag_corr.values.astype(float); sg=g.sigma.values.astype(float); fl=g.filt.values.astype(str); w=1/(sg*sg)
    groups[idx]=(t,y,w,fl)
    r=lslib.best(t,y,w,fl)
    span=float(t.max()-t.min()); dof=max(len(t)-5,1)
    rows.append(dict(idx=idx,n=len(t),f_best=r["f_best"],P_best=r["P_best"],power=r["power"],dchi2=r["dchi2"],A_obs=r["A_obs"],chi0=r["chi0"],chi0dof=r["chi0"]/dof,span=span,mag_med=float(np.median(y)),prescreen_core=bool(r["power"]>=0.75 and r["dchi2"]>=40 and r["A_obs"]>=0.10)))
    if len(rows)%2000==0: print(len(rows),"elapsed",round(time.time()-t0,1),flush=True)
R=pd.DataFrame(rows); R=R.merge(S[["idx","ra","dec","mag158"]],on="idx",how="left")
R["fap_analytic"]=1-(1-np.exp(-R.dchi2/2))**100
R.to_csv(os.path.join(OUT,"ls_results.csv"),index=False)
print("prescreen",int(R.prescreen_core.sum()),"searched",len(R),flush=True)
if R.prescreen_core.sum(): print(R[R.prescreen_core].sort_values("dchi2",ascending=False).head(30).to_string(index=False),flush=True)
json.dump(dict(n_searched=int(len(R)),n_prescreen=int(R.prescreen_core.sum()),elapsed_s=float(time.time()-t0)),open(os.path.join(OUT,"ls_counts.json"),"w"),indent=1)
print("01 DONE",round(time.time()-t0,1),flush=True)
