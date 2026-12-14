import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import blslib
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061ebls/results"); t0=time.time()
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); R=pd.read_csv(os.path.join(OUT,"bls_results.csv"))
quiet=R[(~R.prescreen_core)&(~R.single_epoch)&(R.chi0dof<2)].sort_values("idx").head(300)
groups={}
for idx,g in P.sort_values(["idx","t"]).groupby("idx"): groups[int(idx)]=(g.t.values.astype(float),g.mag_corr.values.astype(float),1/g.sigma.values.astype(float)**2,g.filt.values.astype(str))
rows=[]
for ii,idx in enumerate(quiet.idx.astype(int)):
    t,y,w,fl=groups[idx]; span=float(t.max()-t.min())
    for D in (0.15,0.30,0.60):
        for Per in (0.03,0.08,0.20):
            for q in (0.05,0.12):
                ftrue=1.0/Per; ph=((t*ftrue+0.13)%1.0)
                yi=y.copy(); yi[ph<q]+=D
                b,_,_=blslib.bls_grid(t,yi,w,fl)
                ex=blslib.exact_fit(t,yi,w,fl,b["f_best"],b["q"],b["startbin"])
                pre=bool(blslib.prescreen_ok(ex))
                frec=b["f_best"]; alias=False
                for kk in range(-12,13):
                    if abs(frec-(ftrue+kk/max(span,1e-9)))<=0.5: alias=True; break
                rows.append(dict(idx=idx,Dinj=D,P=Per,q=q,n=len(t),prescreen=pre,alias_recovered=bool(pre and alias),
                                 f_rec=frec,P_rec=1.0/frec if frec else np.nan,q_rec=b["q"],D_rec=ex["D"],dchi2=ex["dchi2"],SR=b["SR"]))
    if (ii+1)%25==0: print("hosts",ii+1,"elapsed",round(time.time()-t0,1),flush=True)
DF=pd.DataFrame(rows); DF.to_csv(os.path.join(OUT,"injections.csv"),index=False)
summ=DF.groupby(["Dinj","P","q"]).alias_recovered.agg(["sum","count","mean"]).reset_index(); summ.to_csv(os.path.join(OUT,"injection_summary.csv"),index=False)
print(summ.to_string(index=False),flush=True); print("03 DONE",round(time.time()-t0,1),flush=True)
