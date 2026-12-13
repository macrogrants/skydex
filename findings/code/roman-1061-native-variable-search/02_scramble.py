import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lslib
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061varnative/results"); t0=time.time()
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); R=pd.read_csv(os.path.join(OUT,"ls_results.csv"))
groups={}
for idx,g in P.sort_values(["idx","t"]).groupby("idx"): groups[int(idx)]=(g.t.values.astype(float),g.mag_corr.values.astype(float),1/g.sigma.values.astype(float)**2,g.filt.values.astype(str))
def prescreen(r): return bool(r["power"]>=0.75 and r["dchi2"]>=40 and r["A_obs"]>=0.10)
def scramble_y(y,fl,rng):
    out=y.copy()
    for f in np.unique(fl):
        m=fl==f; out[m]=rng.permutation(y[m])
    return out
rows=[]
for _,r in R[R.prescreen_core].iterrows():
    idx=int(r.idx); t,y,w,fl=groups[idx]; rng=np.random.default_rng(20261213+(idx%1000000))
    cnt=0
    for k in range(200):
        ys=scramble_y(y,fl,rng); rs=lslib.best(t,ys,w,fl)
        if rs["dchi2"]>=r.dchi2: cnt+=1
    p_emp=(1+cnt)/201
    loo_min=1e18; loo_A=1e18
    for j in range(len(t)):
        m=np.ones(len(t),bool); m[j]=False
        d,A,a,b,c0,_=lslib.fit_at(t[m],y[m],w[m],fl[m],float(r.f_best)); loo_min=min(loo_min,d); loo_A=min(loo_A,A)
    tier="PASS" if (p_emp<=0.01 and loo_min>=25 and loo_A>=0.07) else "FAIL"
    rows.append(dict(idx=idx,tier=tier,p_emp=p_emp,n_scr_ge=cnt,loo_min_dchi2=loo_min,loo_min_A=loo_A))
    print(idx,tier,"p",round(p_emp,4),"loo",round(loo_min,1),round(loo_A,3),"elapsed",round(time.time()-t0,1),flush=True)
V=pd.DataFrame(rows); V.to_csv(os.path.join(OUT,"scramble_vet.csv"),index=False)
# global control: 2000 subsample deterministic every k-th searched by ls order
idxs=sorted(R.idx.astype(int).tolist()); k=max(1,len(idxs)//2000); sub=idxs[::k][:2000]
gc=0; subs=[]
for j,idx in enumerate(sub):
    t,y,w,fl=groups[idx]; rng=np.random.default_rng(777000+j); ys=scramble_y(y,fl,rng); rs=lslib.best(t,ys,w,fl)
    ok=bool(rs["power"]>=0.75 and rs["dchi2"]>=40 and rs["A_obs"]>=0.10)
    gc+=ok; subs.append(dict(idx=idx,control_prescreen=ok,power=rs["power"],dchi2=rs["dchi2"],A_obs=rs["A_obs"]))
    if (j+1)%500==0: print("control",j+1,"pass",gc,"elapsed",round(time.time()-t0,1),flush=True)
pd.DataFrame(subs).to_csv(os.path.join(OUT,"global_control.csv"),index=False)
info=dict(n_prescreen=int(len(rows)),n_pass=int((V.tier=="PASS").sum()) if len(V) else 0,n_control=int(len(subs)),control_prescreen_pass=int(gc),elapsed_s=float(time.time()-t0))
json.dump(info,open(os.path.join(OUT,"vet_counts.json"),"w"),indent=1); print(json.dumps(info),flush=True); print("02 DONE",round(time.time()-t0,1),flush=True)
