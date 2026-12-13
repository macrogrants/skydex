import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, json, time, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R, vlib_copy as V
OUT=os.path.join(R.WORK,"results")
th=json.load(open(os.path.join(OUT,"thresholds.json"))); Z0=float(th["Z0"])
def template(t,P,pp2p,typ,ph0):
    u=((t/P+ph0)%1.0)
    ug=np.linspace(0,1,2000,endpoint=False)
    if typ=="RRc":
        s=np.sin(2*np.pi*u); sg=np.sin(2*np.pi*ug)
    else:
        s=np.where(u<0.15,-1+2*(u/0.15),1-2*((u-0.15)/0.85))
        sg=np.where(ug<0.15,-1+2*(ug/0.15),1-2*((ug-0.15)/0.85))
    s=s-np.mean(sg); s=s*pp2p/max(sg.max()-sg.min(),1e-12)
    return s.astype("f8")
rows=[]; t00=time.time()
for di in range(1,19):
    det="wfi%02d"%di
    _all,pool=R.load_pool(det,1)
    mt=np.load(os.path.join(R.S1,det+"_d1_meta.npz")); t=mt["t"]; good=mt["good"]; tg=t[good]; T=float(mt["T"])
    Q,npar,_nu=R.get_Q(det,good,1)
    row=R.row_index(det,1); r=np.load(os.path.join(R.S1,det+"_d1_r.npy"),mmap_mode="r")
    rng=np.random.default_rng(777+di)
    sel=rng.choice(len(pool),size=min(120,len(pool)),replace=False)
    idx=np.array([row[int(s)] for s in pool.sid.values[sel]])
    y0=np.array(r[idx][:,good],"f8")
    P=np.exp(rng.uniform(np.log(0.20),np.log(0.90),len(sel)))
    pp=np.exp(rng.uniform(np.log(0.08),np.log(0.60),len(sel)))
    typ=np.where(rng.random(len(sel))<0.5,"RRab","RRc"); ph0=rng.random(len(sel))
    y=y0.copy()
    for i in range(len(sel)):
        s=template(tg,P[i],pp[i],typ[i],ph0[i])
        y[i]+=s@Q.T
    gls=R.GLSLite(tg,Q,npar); b=gls.best(y.astype("f4"))
    A1=np.full(len(y),np.nan)
    for s0 in range(0,len(y),4000):
        sl=slice(s0,min(len(y),s0+4000)); c,_r,_n,_extra=V.sinfit(tg,y[sl],b["f"][sl],nharm=1,Q=Q); A1[sl]=np.hypot(c[:,1],c[:,2])
    fref=b["f"].copy(); p2p=np.full(len(y),np.nan)
    ii=np.where((b["Z"]>=Z0)&(A1>=0.035)&(1/b["f"]>=0.20)&(1/b["f"]<=0.90))[0]
    if len(ii):
        F=R.refine_features(tg,y[ii],b["f"][ii],T,Q,npar); fref[ii]=F["f_ref"]; p2p[ii]=F["p2p"]
    rec=(b["Z"]>=Z0)&(A1>=0.035)&(1/fref>=0.20)&(1/fref<=0.90)&(p2p>=0.08)&(np.abs(fref-1/P)<=0.6/T)
    d=pd.DataFrame(dict(det=det,sid=pool.sid.values[sel],mag=pool.mag.values[sel],nn=pool.nn.values[sel],P_inj=P,pp_inj=pp,typ=typ,f_inj=1/P,f_rec=fref,Z=b["Z"],A1=A1,p2p=p2p,recovered=rec))
    rows.append(d); print(det,"inj rec",int(rec.sum()),"/",len(sel),"elapsed",round(time.time()-t00,1),flush=True)
    pd.concat(rows).to_csv(os.path.join(OUT,"injections.csv"),index=False)
print("DONE")
