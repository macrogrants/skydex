import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import blslib
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061ebls/results"); t0=time.time()
FILTS=("F062","F106","F146","F158","F213")
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); S=pd.read_csv(os.path.join(OUT,"seeds.csv")); C=pd.read_csv(os.path.join(OUT,"coverage.csv"))
searched=set(C[(C.n>=20)&(C.F062>=3)&(C.F106>=3)&(C.F146>=3)&(C.F158>=3)&(C.F213>=3)].idx.astype(int))
print("searched",len(searched),"points",len(P),flush=True)
rows=[]
for idx,g in P.sort_values(["idx","t"]).groupby("idx"):
    idx=int(idx)
    if idx not in searched: continue
    t=g.t.values.astype(float); y=g.mag_corr.values.astype(float); sg=g.sigma.values.astype(float); fl=g.filt.values.astype(str); w=1/(sg*sg)
    b,per_f,chi0=blslib.bls_grid(t,y,w,fl)
    ex=blslib.exact_fit(t,y,w,fl,b["f_best"],b["q"],b["startbin"])
    span=float(t.max()-t.min()); dof=max(len(t)-6,1)
    pre=blslib.prescreen_ok(ex); single=bool(blslib.prescreen_except_cycles(ex) and not pre)
    rows.append(dict(idx=idx,n=len(t),f_best=b["f_best"],P_best=1.0/b["f_best"],q=b["q"],startbin=b["startbin"],
        SR=b["SR"],depth_grid=b["depth_grid"],D=ex["D"],sigma_D=ex["sigma_D"],dchi2=ex["dchi2"],
        n_in=ex["n_in"],n_filt_in=ex["n_filt_in"],n_cycles=ex["n_cycles"],chi0=ex["chi0"],chi0dof=ex["chi0"]/dof,
        span=span,mag_med=float(np.median(y)),prescreen_core=pre,single_epoch=single))
    if len(rows)%500==0: print(len(rows),"elapsed",round(time.time()-t0,1),flush=True)
R=pd.DataFrame(rows); R=R.merge(S[["idx","ra","dec","mag158"]],on="idx",how="left")
R.to_csv(os.path.join(OUT,"bls_results.csv"),index=False)
pre=R[R.prescreen_core]; se=R[R.single_epoch]
print("prescreen PASS-tier",len(pre),"SINGLE_EPOCH",len(se),"searched",len(R),flush=True)
if len(pre): print(pre.sort_values("dchi2",ascending=False).head(30).to_string(index=False),flush=True)
if len(se): print("SINGLE:\n",se.sort_values("dchi2",ascending=False).head(20).to_string(index=False),flush=True)
# odd/even + per-filter diagnostics for prescreen + single-epoch
groups={}
for idx,g in P.sort_values(["idx","t"]).groupby("idx"): groups[int(idx)]=(g.t.values.astype(float),g.mag_corr.values.astype(float),1/g.sigma.values.astype(float)**2,g.filt.values.astype(str))
diag=[]
for _,r in R[R.prescreen_core|R.single_epoch].iterrows():
    idx=int(r.idx); t,y,w,fl=groups[idx]; ex=blslib.exact_fit(t,y,w,fl,float(r.f_best),float(r.q),int(r.startbin))
    m_in=ex["in_mask"]; cyc=ex.get("cycles_in",np.array([],dtype=int))
    rec=dict(idx=idx)
    for par,lab in ((0,"even"),(1,"odd")):
        sel=np.zeros(len(t),bool); ii=np.where(m_in)[0]
        keep=[k for k,c in zip(ii,cyc) if int(c)%2==par]; sel[keep]=True
        if sel.sum()>=1:
            # per-filter-mean demeaned depth for this subset: use exact fit trick by masking weight? simple weighted mean resid of subset vs out
            yd,_,_=blslib.demean(y,w,fl)
            rec[f"D_{lab}"]=float(np.sum(w[sel]*yd[sel])/np.sum(w[sel])) if w[sel].sum()>0 else np.nan
            rec[f"n_{lab}"]=int(sel.sum())
        else: rec[f"D_{lab}"]=np.nan; rec[f"n_{lab}"]=0
    for f in FILTS:
        rec[f"nin_{f}"]=int((m_in&(fl==f)).sum())
    diag.append(rec)
pd.DataFrame(diag).to_csv(os.path.join(OUT,"bls_diagnostics.csv"),index=False)
json.dump(dict(n_searched=int(len(R)),n_prescreen=int(R.prescreen_core.sum()),n_single_epoch=int(R.single_epoch.sum()),elapsed_s=float(time.time()-t0)),open(os.path.join(OUT,"bls_counts.json"),"w"),indent=1)
print("01 DONE",round(time.time()-t0,1),flush=True)
