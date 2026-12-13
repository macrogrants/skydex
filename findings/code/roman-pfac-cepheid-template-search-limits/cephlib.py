import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd

ROOT="."
DV=f"{ROOT}/work/muse_deepvar/results"
OUT=f"{ROOT}/work/muse_ceph/results"
RISES=(0.15,0.30)
PHIS=np.arange(20)*0.05  # 0.00..0.95

def load():
    lc=pd.read_parquet(f"{DV}/lightcurves.parquet")
    off=pd.read_csv(f"{DV}/ensemble_offsets.csv")
    corr={(r.date,r.filt):(r.offset if abs(r.offset)>=0.02 else 0.0) for r in off.itertuples()}
    jit=pd.read_csv(f"{DV}/jitter.csv").set_index("filt")["jitter"].to_dict()
    lc["c"]=[corr.get((d,f),0.0) for d,f in zip(lc.date.values,lc.filt.values)]
    lc["fluxc"]=lc.flux.values/(1+lc.c.values); lc["errc"]=lc.err.values/(1+lc.c.values)
    med=lc.groupby(["rid","filt"],observed=True)["fluxc"].transform("median")
    lc["med"]=med.values; lc["y"]=lc.fluxc.values/med.values-1.0; lc["dy"]=lc.errc.values/med.values
    lc["dyt"]=np.sqrt(lc.dy.values**2+np.array([jit[x] for x in lc.filt.values])**2)
    medu=lc.groupby(["rid","filt"],observed=True)["flux"].transform("median")
    lc["yu"]=lc.flux.values/medu.values-1.0
    lc["dyu"]=np.sqrt((lc.err.values/medu.values)**2+np.array([jit[x] for x in lc.filt.values])**2)
    return lc

def tier_flags(samp):
    def mag(f): return 31.4-2.5*np.log10(samp[f].astype(float))
    c1=mag("f_f087")-mag("f_f158"); c2=mag("f_f129")-mag("f_f158")
    finite=np.isfinite(c1)&np.isfinite(c2)
    samp=samp.copy(); samp["c87158"]=c1; samp["c129158"]=c2
    samp["mag_f158"]=mag("f_f158")
    samp["tier1_primary"]=finite&(c1>=0.20)&(c1<=0.90)&(c2>=0.00)&(c2<=0.20)
    samp["tier2_broad"]=finite&(c1>=-0.50)&(c1<=1.50)
    return samp

def tmpl_s(u,r):
    u=np.mod(u,1.0)
    return np.where(u<r, u/r, (1.0-u)/(1.0-r))

def fit_fixed(t,y,dy,P,r,phi,t0):
    """WLS y=c+A*s at fixed P,r,phi (phase origin t0). Returns A,sigA,dchi2,chi_const,s_model."""
    s=tmpl_s((t-t0)/P+phi,r)
    w=1.0/dy**2; W=float(w.sum())
    ybar=float(np.sum(w*y)/W); chi_c=float(np.sum(w*(y-ybar)**2))
    sbar=float(np.sum(w*s)/W)
    ds=s-sbar; yc=y-ybar
    denom=float(np.sum(w*ds*ds)); num=float(np.sum(w*ds*yc))
    if denom<=0: return dict(A=np.nan,sigA=np.nan,dchi2=0.0,chi_const=chi_c,s=s)
    A=num/denom; sigA=float(np.sqrt(1.0/denom)); dchi2=float(A*num)  # = A^2*denom >=0? A*num = A^2 denom
    return dict(A=float(A),sigA=sigA,dchi2=dchi2,chi_const=chi_c,s=s)

def sine_sameP(t,y,dy,P,t0):
    x=2*np.pi*(t-t0)/P
    A_mat=np.column_stack([np.ones_like(t),np.cos(x),np.sin(x)])
    w=1.0/dy**2; sw=np.sqrt(w)
    coef,_,_,_=np.linalg.lstsq(A_mat*sw[:,None],y*sw,rcond=None)
    model=A_mat@coef; chi=float(np.sum(w*(y-model)**2))
    ybar=float(np.sum(w*y)/np.sum(w)); chi_c=float(np.sum(w*(y-ybar)**2))
    return float(chi_c-chi), chi_c

def template_best(t,y,dy,freq,t0):
    """Full grid search. Returns dict with best fit + sine sameP + phase_cov."""
    w=1.0/dy**2; W=float(w.sum())
    ybar=float(np.sum(w*y)/W); yc=y-ybar
    chi_c=float(np.sum(w*yc**2))
    wy=w*yc  # sum w*s*yc = sum wy*s (since sum w*yc=0, sbar term vanishes in num)
    best=dict(dchi2=-1.0,P=np.nan,r=np.nan,phi=np.nan)
    # phase0 matrix (F,N)
    ph0=np.mod(np.outer(freq,(t-t0)),1.0)
    for r in RISES:
        for phi in PHIS:
            u=ph0+phi
            # mod into [0,1): ph0 in [0,1), phi<1 => u<2
            u=np.where(u>=1.0,u-1.0,u)
            s=np.where(u<r, u/r, (1.0-u)/(1.0-r))
            S1=s@w; S2=np.einsum('ij,ij,j->i',s,s,w); Sy=s@wy
            denom=S2-S1*S1/W
            with np.errstate(divide='ignore',invalid='ignore'):
                dchi=np.where(denom>0, Sy*Sy/np.where(denom>0,denom,np.nan), -1.0)
            k=int(np.argmax(dchi))
            if dchi[k]>best["dchi2"]:
                best=dict(dchi2=float(dchi[k]),P=float(1.0/freq[k]),r=float(r),phi=float(phi))
    # refit best exactly
    ff=fit_fixed(t,y,dy,best["P"],best["r"],best["phi"],t0)
    A=ff["A"]; sigA=ff["sigA"]
    dchi_sine,_=sine_sameP(t,y,dy,best["P"],t0)
    phase=np.mod((t-t0)/best["P"],1.0)
    pcov=float(len(np.unique(np.minimum((phase*10).astype(int),9)))/10.0)
    edge=int(best["P"]<=1.0+1e-9 or best["P"]>=50.0-1e-9)
    return dict(P_best=best["P"],r_best=best["r"],phi_best=best["phi"],A_ptp=float(A),sigA=float(sigA),
                template_snr=float(A/sigA) if sigA and np.isfinite(sigA) else np.nan,
                dchi2_tmpl=float(ff["dchi2"]),chi_const=float(chi_c),
                template_power=float(ff["dchi2"]/chi_c) if chi_c>0 else np.nan,
                dchi2_sine_sameP=float(dchi_sine),sine_ratio=float(ff["dchi2"]/dchi_sine) if dchi_sine>0 else np.nan,
                phase_cov=pcov,edge=int(edge))

def screen_pass(o):
    return int(bool(o["template_power"]>=0.30 and o["dchi2_tmpl"]>=60 and o["A_ptp"]>=0.30 and o["A_ptp"]>0
                    and o["template_snr"]>=8 and o["dchi2_tmpl"]>=1.10*o["dchi2_sine_sameP"] and o["phase_cov"]>=0.60))

def evaluate(t,y,dy,freq,t0=None):
    if t0 is None: t0=float(t.min())
    o=template_best(t,y,dy,freq,t0)
    o["screen_pass"]=screen_pass(o)
    return o

def wild_cells(g):
    cells=[]
    for (d,f),gg in g.groupby(["date","filt"],observed=True):
        if len(gg)>=3:
            m=float(np.median(gg.y.values))
            if abs(m)>0.25: cells.append(f"{d}/{f}:{m:+.2f}(n{len(gg)})")
    return ";".join(cells)
