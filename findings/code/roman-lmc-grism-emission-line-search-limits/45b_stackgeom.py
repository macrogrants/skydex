import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Stacked-profile geometry test (diagnostic, 2026-12-12): median-stack aligned, plateau-normalised
# profiles of pool stars per det-exp; fit (dt,dk,alpha) to the stack. Split-half repeat for error.
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_grism_lmc"); import speclib as L
from scipy.ndimage import median_filter
sys.path.insert(0,"code/muse_grism_lmc")
from importlib import util
spec=util.spec_from_file_location("rf","code/muse_grism_lmc/45_refit.py"); rf=util.module_from_spec(spec); spec.loader.exec_module(rf)
FM=rf.FM
def stack_prof(exp,subset=None,seed=0):
    det=int(exp.split("_wfi")[1][:2]); mod=FM["GRISM_1088_%02d"%det]
    G=pd.read_csv("work/muse_grism_lmc/spec/geom/%s.csv"%exp)
    pool=G[(G.scat<0.7)&(G.m_f158<20.5)].reset_index(drop=True)
    if subset is not None: pool=pool.iloc[subset]
    d,meta=L.load_frame(exp); d=d-L.background(d)
    sg=np.arange(-700.,801.,1.0); P=[]
    for r in pool.itertuples():
        one,t=rf.profile(d,r.x0,r.y0,r.a,r.b)
        if one is None: continue
        tsurf=float(rf.evalk(mod["t_ref"],r.x0,r.y0))
        sm=median_filter(np.nan_to_num(one),21); pl=np.percentile(sm,90)
        if pl<=0: continue
        P.append(np.interp(sg,t-tsurf,sm/pl,left=np.nan,right=np.nan))
    P=np.array(P); return sg,np.nanmedian(P,axis=0),len(P),det
def fitstack(sg,st,det):
    mod=FM["GRISM_1088_%02d"%det]; kc=float(rf.evalk(mod["k"],2044,2044))
    lg=np.arange(700.,2000.1,1.0); w,ae=L.aeff(det,"GRISM"); R0=np.interp(lg,w,ae,left=0,right=0)/lg
    ok=np.isfinite(st); best=(np.inf,None)
    for dk in np.arange(-0.06,0.0601,0.01):
        k=kc+dk
        for alpha in np.arange(-2.,2.01,0.5):
            R=R0*(lg/1468.)**alpha
            for dt in np.arange(-60.,60.1,2.0):
                lam=1000.+k*(sg-dt); m=np.nan_to_num(np.interp(lam,lg,R,left=0,right=0)*k)
                mm=m[ok]; yy=st[ok]; K=(mm*yy).sum()/max((mm*mm).sum(),1e-30); c=np.median((yy-K*mm)**2)
                if c<best[0]: best=(c,(float(dt),float(dk),float(alpha),float(K)))
    c,(dt,dk,alpha,K)=best
    # refine dt
    for dt2 in np.arange(dt-2,dt+2.01,0.5):
        k=kc+dk; R=R0*(lg/1468.)**alpha; lam=1000.+k*(sg-dt2); m=np.nan_to_num(np.interp(lam,lg,R,left=0,right=0)*k)
        mm=m[ok]; yy=st[ok]; K2=(mm*yy).sum()/max((mm*mm).sum(),1e-30); c2=np.median((yy-K2*mm)**2)
        if c2<c: c,dt,K=c2,float(dt2),float(K2)
    lam=1000.+(kc+dk)*(sg-dt); mm=np.nan_to_num(np.interp(lam,lg,R0*(lg/1468.)**alpha,left=0,right=0)*(kc+dk)*K)
    return dict(dt=dt,dk=dk,alpha=alpha,K=K,med_mse=float(c),wrms=float(np.sqrt(np.nanmean((st-mm)**2))))
for exp in sys.argv[1:]:
    sg,st,n,det=stack_prof(exp); f=fitstack(sg,st,det); print(exp,"n",n,f,flush=True)
    rng=np.random.default_rng(1); idx=rng.permutation(n)
    # subset needs same pool ordering/count as stack_prof internal pool; approximate split by re-running with indices over pool rows (profile rejects may differ slightly)
    G=pd.read_csv("work/muse_grism_lmc/spec/geom/%s.csv"%exp); pool=G[(G.scat<0.7)&(G.m_f158<20.5)].reset_index(drop=True)
    for lab,sub in [("halfA",idx[:len(idx)//2]),("halfB",idx[len(idx)//2:])]:
        sg2,st2,n2,_=stack_prof(exp,subset=sub); print(" ",lab,n2,fitstack(sg2,st2,det),flush=True)
