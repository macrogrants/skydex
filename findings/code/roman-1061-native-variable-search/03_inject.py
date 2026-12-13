import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lslib
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061varnative/results"); t0=time.time()
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); R=pd.read_csv(os.path.join(OUT,"ls_results.csv"))
quiet=R[(~R.prescreen_core)&(R.chi0dof<2)].sort_values("idx").head(400)
groups={}
for idx,g in P.sort_values(["idx","t"]).groupby("idx"): groups[int(idx)]=(g.t.values.astype(float),g.mag_corr.values.astype(float),1/g.sigma.values.astype(float)**2,g.filt.values.astype(str))
rows=[]
for ii,idx in enumerate(quiet.idx.astype(int)):
    t,y,w,fl=groups[idx]; span=float(t.max()-t.min())
    meds=[np.median(t[fl==f]) for f in ("F213","F062","F158") if (fl==f).any()]
    dtb=float(np.median(np.diff(sorted(meds)))) if len(meds)>1 else span
    for A in (0.05,0.10,0.20,0.40):
        for Per in (0.02,0.05,0.10,0.20):
            for ph in (0.0,0.37):
                ftrue=1.0/Per; yi=y+A*np.sin(2*np.pi*(ftrue*t+ph))
                rs=lslib.best(t,yi,w,fl)
                pre=bool(rs["power"]>=0.75 and rs["dchi2"]>=40 and rs["A_obs"]>=0.10)
                frec=rs["f_best"]; alias=False
                for kk in range(-12,13):
                    if abs(frec-(ftrue+kk/max(span,1e-9)))<=0.6 or (dtb>0 and abs(frec-(ftrue+kk/dtb))<=0.6): alias=True; break
                rows.append(dict(idx=idx,A=A,P=Per,phase=ph,n=len(t),prescreen=pre,alias_recovered=bool(pre and alias),f_rec=frec,power=rs["power"],dchi2=rs["dchi2"],A_obs=rs["A_obs"]))
    if (ii+1)%50==0: print("hosts",ii+1,"elapsed",round(time.time()-t0,1),flush=True)
D=pd.DataFrame(rows); D.to_csv(os.path.join(OUT,"injections.csv"),index=False)
summ=D.groupby(["A","P"]).alias_recovered.agg(["sum","count","mean"]).reset_index(); summ.to_csv(os.path.join(OUT,"injection_summary.csv"),index=False)
print(summ.to_string(index=False),flush=True); print("03 DONE",round(time.time()-t0,1),flush=True)
