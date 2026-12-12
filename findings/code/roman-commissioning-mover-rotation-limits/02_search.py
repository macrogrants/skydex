import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json, sys
rng=np.random.default_rng(20261212)
A=pd.read_csv("work/muse_spin/tracklets.csv")
S=pd.read_csv("work/muse_spin/visit_summary.csv")

def prepare(g):
    g=g.sort_values("t_h").reset_index(drop=True)
    mu={}
    for f,gg in g.groupby("filt"):
        w=1/gg.ferr.values**2; mu[f]=np.average(gg.flux.values,weights=w)
    y=np.array([(r.flux-mu[r.filt])/mu[r.filt] for r in g.itertuples()])
    s=np.array([r.ferr/mu[r.filt] for r in g.itertuples()])
    filts=sorted(g.filt.unique()); fidx=np.array([filts.index(f) for f in g.filt])
    return g.t_h.values,y,s,fidx,filts

def grid(t):
    span=t.max()-t.min(); pmax=max(2.9*span,1.0)  # ~3x span (<=2span quotable handled separately)
    fmin=1.0/pmax; fmax=5.0  # P>=0.2h
    df=1.0/(10*max(span,0.05))
    freqs=np.arange(fmin,fmax+0.5*df,df)
    return freqs,span

def dchi2_curve(t,y,s,fidx,freqs):
    """Return dchi2[], a[], b[], cov diag arrays over freqs. Weighted, per-filter demeaning."""
    w=1.0/s**2
    ph=2*np.pi*np.outer(t,freqs)
    C=np.cos(ph); Sn=np.sin(ph)  # N x F
    # demean y, C, Sn per filter group (weighted)
    Y=y.copy(); Cd=C.copy(); Sd=Sn.copy()
    for gi in np.unique(fidx):
        m=fidx==gi; wm=w[m]; sw=wm.sum()
        if sw<=0: continue
        Y[m]-= np.sum(wm*y[m])/sw
        Cd[m]-= (wm[:,None]*C[m]).sum(axis=0)/sw
        Sd[m]-= (wm[:,None]*Sn[m]).sum(axis=0)/sw
    wY=w*Y
    Mcc=np.sum(w[:,None]*Cd*Cd,axis=0); Mss=np.sum(w[:,None]*Sd*Sd,axis=0); Mcs=np.sum(w[:,None]*Cd*Sd,axis=0)
    vc=np.sum(wY[:,None]*Cd,axis=0); vs=np.sum(wY[:,None]*Sd,axis=0)
    det=Mcc*Mss-Mcs**2; det=np.where(np.abs(det)<1e-300,np.nan,det)
    a=( Mss*vc-Mcs*vs)/det; b=(-Mcs*vc+Mcc*vs)/det
    dc=vc*a+vs*b
    return dc,a,b,Mcc,Mss,Mcs,det

def best_at(dc,a,b,freqs,t,Mcc,Mss,Mcs,det):
    j=int(np.nanargmax(dc)); P=1/freqs[j]; span=t.max()-t.min()
    Aamp=float(np.hypot(a[j],b[j]))
    # sigma_A propagated
    c00=Mss[j]/det[j]; c11=Mcc[j]/det[j]; c01=-Mcs[j]/det[j]
    if Aamp>0:
        varA=(a[j]**2*c00+b[j]**2*c11+2*a[j]*b[j]*c01)/Aamp**2
        sigA=float(np.sqrt(max(varA,0)))
    else: sigA=float("nan")
    return dict(j=j,period_h=float(P),dchi2=float(dc[j]),amp=Aamp,sig_amp=sigA,a=float(a[j]),b=float(b[j]),
                in_range=bool(0.2<=P<=2*span))

def permute_pairs(y,s,fidx,rng,block=False):
    yp=y.copy(); sp=s.copy()
    for gi in np.unique(fidx):
        idx=np.where(fidx==gi)[0]
        if len(idx)<2: continue
        if block:
            blocks=[idx[i:i+2] for i in range(0,len(idx),2)]
            order=rng.permutation(len(blocks))
            new=np.concatenate([blocks[k] for k in order])
        else:
            new=rng.permutation(idx)
        yp[idx]=y[new]; sp[idx]=s[new]
    return yp,sp

results=[]; inj_rows=[]; ctrl_summary=[]
NCTRL=200
for vis,g in A.groupby("visit"):
    obj=g.object.iloc[0]
    t,y,s,fidx,filts=prepare(g)
    span=float(t.max()-t.min()) if len(t)>1 else 0.0
    # dof const
    dof=len(t)-len(filts)
    print(vis,"n",len(t),"span",round(span,3),"dof",dof,flush=True)
    if dof<=0:
        results.append(dict(object=obj,visit=vis,n=len(t),span_h=span,status="NOT_SEARCHABLE_singleton_filters",dof_const=0))
        continue
    freqs,span2=grid(t); periods=1/freqs
    dc,a,b,Mcc,Mss,Mcs,det=dchi2_curve(t,y,s,fidx,freqs)
    rb=best_at(dc,a,b,freqs,t,Mcc,Mss,Mcs,det)
    # controls
    ctrl_max=[]
    for kind in ("scramble","block","const"):
        for k in range(NCTRL):
            if kind=="scramble": yp,sp=permute_pairs(y,s,fidx,rng,False)
            elif kind=="block": yp,sp=permute_pairs(y,s,fidx,rng,True)
            else: yp=rng.normal(0,s); sp=s.copy()
            dcc,_,_,_,_,_,_=dchi2_curve(t,yp,sp,fidx,freqs)
            ctrl_max.append(float(np.nanmax(dcc)))
        arr=np.array(ctrl_max[-NCTRL:])
        ctrl_summary.append(dict(visit=vis,kind=kind,n=NCTRL,max_med=float(np.median(arr)),max_p99=float(np.percentile(arr,99)),max_overall=float(arr.max())))
    ctrl_max=np.array(ctrl_max)
    thr99=float(np.percentile(ctrl_max,99)); thrmax=float(ctrl_max.max())
    det_flag = bool(rb["dchi2"]>thrmax and rb["dchi2"]>thr99 and rb["in_range"] and rb["amp"]>=0.05 and rb["amp"]>3*rb["sig_amp"])
    results.append(dict(object=obj,visit=vis,n=len(t),span_h=span,status="DETECTION" if det_flag else "no_detection",
        dof_const=int(dof),best_period_h=rb["period_h"],best_dchi2=rb["dchi2"],best_amp=rb["amp"],sig_amp=rb["sig_amp"],
        amp_over_sig=rb["amp"]/rb["sig_amp"] if rb["sig_amp"] else np.nan,in_range=rb["in_range"],
        ctrl_p99=thr99,ctrl_max=thrmax,ctrl_med=float(np.median(ctrl_max)),n_ctrl=len(ctrl_max),
        n_ctrl_ge_real=int((ctrl_max>=rb["dchi2"]).sum())))
    # injections
    Pinj=[p for p in (0.5,1.0,2.0,4.0,8.0) if p<=2*span]
    for P in Pinj:
        for Ainj in (0.05,0.10,0.20,0.40):
            rec=0; recP=0; trials=20
            for k in range(trials):
                ph=rng.uniform(0,2*np.pi)
                yi=Ainj*np.sin(2*np.pi*t/P+ph)+rng.normal(0,s)
                dcc,aa,bb,m1,m2,m3,dt_=dchi2_curve(t,yi,s,fidx,freqs)
                ib=best_at(dcc,aa,bb,freqs,t,m1,m2,m3,dt_)
                ok=bool(ib["dchi2"]>thr99 and ib["dchi2"]>thrmax and ib["in_range"] and ib["amp"]>=0.05 and ib["amp"]>3*ib["sig_amp"])
                rec+=ok
                if ok and abs(ib["period_h"]-P)/P<0.2: recP+=1
            inj_rows.append(dict(visit=vis,object=obj,span_h=span,P_inj=P,A_inj=Ainj,trials=trials,recovered=rec,recovered_correctP=recP))
    print(" ->",results[-1],flush=True)

R=pd.DataFrame(results); R.to_csv("work/muse_spin/period_results.csv",index=False)
pd.DataFrame(ctrl_summary).to_csv("work/muse_spin/control_maxima.csv",index=False)
I=pd.DataFrame(inj_rows); I.to_csv("work/muse_spin/injections.csv",index=False)

# A90 per visit: at reference periods span/2 and min(span,4) pick nearest injected P
a90=[]
for vis,g in I.groupby("visit"):
    span=g.span_h.iloc[0]
    for label,Ptarget in [("P=span/2",span/2),("P=min(span,4h)",min(span,4.0))]:
        if Ptarget<0.2: continue
        Pinj_vals=sorted(g.P_inj.unique())
        Puse=min(Pinj_vals,key=lambda p:abs(p-Ptarget))
        gg=g[g.P_inj==Puse].sort_values("A_inj")
        rec=gg.recovered.values/ gg.trials.values
        val=np.nan
        for Ainj,r in zip(gg.A_inj.values,rec):
            if r>=0.9: val=float(Ainj); break
        a90.append(dict(visit=vis,ref=label,P_ref_used=Puse,span_h=span,A90=val,
                        detail="; ".join(f"A={a:.2f}:{rr:.2f}" for a,rr in zip(gg.A_inj.values,rec))))
pd.DataFrame(a90).to_csv("work/muse_spin/amplitude_limits.csv",index=False)
print(R.to_string(index=False))
print("done")
