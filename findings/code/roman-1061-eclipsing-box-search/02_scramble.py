import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import blslib
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061ebls/results"); t0=time.time()
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); R=pd.read_csv(os.path.join(OUT,"bls_results.csv"))
groups={}
for idx,g in P.sort_values(["idx","t"]).groupby("idx"): groups[int(idx)]=(g.t.values.astype(float),g.mag_corr.values.astype(float),1/g.sigma.values.astype(float)**2,g.filt.values.astype(str))
def scramble_y(y,fl,rng):
    out=y.copy()
    for f in np.unique(fl):
        m=fl==f; out[m]=rng.permutation(y[m])
    return out
def full_eval(t,y,w,fl):
    b,_,_=blslib.bls_grid(t,y,w,fl)
    ex=blslib.exact_fit(t,y,w,fl,b["f_best"],b["q"],b["startbin"])
    return b,ex
rows=[]
for _,r in R[R.prescreen_core].iterrows():
    idx=int(r.idx); t,y,w,fl=groups[idx]; rng=np.random.default_rng(20261213+(idx%1000000))
    cnt=0
    for k in range(200):
        ys=scramble_y(y,fl,rng); bs,_=full_eval(t,ys,w,fl)
        if bs["SR"]>=r.SR: cnt+=1
    p_emp=(1+cnt)/201
    loo_min=1e18; loo_D=1e18
    for j in range(len(t)):
        m=np.ones(len(t),bool); m[j]=False
        ex=blslib.exact_fit(t[m],y[m],w[m],fl[m],float(r.f_best),float(r.q),int(r.startbin))
        loo_min=min(loo_min,ex["dchi2"]); loo_D=min(loo_D,ex["D"])
    tier="PASS" if (p_emp<=0.01 and loo_min>=25 and loo_D>=0.10) else "FAIL"
    rows.append(dict(idx=idx,tier=tier,p_emp=p_emp,n_scr_ge=cnt,loo_min_dchi2=loo_min,loo_min_D=loo_D))
    print(idx,tier,"p",round(p_emp,4),"loo",round(loo_min,1),round(loo_D,3),"elapsed",round(time.time()-t0,1),flush=True)
V=pd.DataFrame(rows); V.to_csv(os.path.join(OUT,"scramble_vet.csv"),index=False)
idxs=sorted(R.idx.astype(int).tolist()); k=max(1,len(idxs)//2000); sub=idxs[::k][:2000]
gc=0; subs=[]
for j,idx in enumerate(sub):
    t,y,w,fl=groups[idx]; rng=np.random.default_rng(777000+j); ys=scramble_y(y,fl,rng)
    bs,exs=full_eval(t,ys,w,fl)
    ok=bool(blslib.prescreen_ok(exs)); gc+=ok
    subs.append(dict(idx=idx,control_prescreen=ok,SR=bs["SR"],dchi2=exs["dchi2"],D=exs["D"]))
    if (j+1)%250==0: print("control",j+1,"pass",gc,"elapsed",round(time.time()-t0,1),flush=True)
pd.DataFrame(subs).to_csv(os.path.join(OUT,"global_control.csv"),index=False)
info=dict(n_prescreen=int(len(rows)),n_pass=int((V.tier=="PASS").sum()) if len(V) else 0,n_control=int(len(subs)),control_prescreen_pass=int(gc),elapsed_s=float(time.time()-t0))
json.dump(info,open(os.path.join(OUT,"vet_counts.json"),"w"),indent=1); print(json.dumps(info),flush=True); print("02 DONE",round(time.time()-t0,1),flush=True)
