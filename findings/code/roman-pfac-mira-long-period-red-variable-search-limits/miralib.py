import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle

ROOT="."  # project root (run from there)
DV=f"{ROOT}/work/muse_deepvar/results"
OUT=f"{ROOT}/work/muse_miradeep/results"
T=None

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
    # uncorrected normalised
    medu=lc.groupby(["rid","filt"],observed=True)["flux"].transform("median")
    lc["yu"]=lc.flux.values/medu.values-1.0
    lc["dyu"]=np.sqrt((lc.err.values/medu.values)**2+np.array([jit[x] for x in lc.filt.values])**2)
    return lc

def red_flags(samp):
    def mag(f): return 31.4-2.5*np.log10(samp[f].astype(float))
    c87158=mag("f_f087")-mag("f_f158"); c129158=mag("f_f129")-mag("f_f158")
    finite=np.isfinite(c87158)&np.isfinite(c129158)
    samp=samp.copy(); samp["c87158"]=c87158; samp["c129158"]=c129158
    samp["red_primary"]=finite&(c87158>=0.80)&(c129158>=0.10)
    samp["red_very"]=finite&(c87158>=1.00)
    samp["red_broad"]=finite&(c87158>=0.80)
    return samp

def wls_chi(t,y,dy,deg):
    # returns chi2, coefs in basis [(t-t0)/scale]^0..deg ; caller supplies scaled x separately via t as x
    x=t; w=1.0/dy**2
    A=np.vander(x,deg+1,increasing=True)
    Aw=A*np.sqrt(w)[:,None]; yw=y*np.sqrt(w)
    coef,res,_,_=np.linalg.lstsq(Aw,yw,rcond=None)
    model=A@coef; chi=float(np.sum(w*(y-model)**2))
    return chi,coef,model

def trend_stats(t,y,dy):
    tspan=float(t.max()-t.min()); x=(t-t.min())/max(tspan,1e-9)  # 0..1
    w=1.0/dy**2
    chi_c=float(np.sum(w*(y-np.sum(w*y)/np.sum(w))**2))
    chi_l,coef_l,mod_l=wls_chi(x,y,dy,1)
    chi_q,coef_q,mod_q=wls_chi(x,y,dy,2)
    # slope sigma from covariance of linear fit
    A=np.vander(x,2,increasing=True); Aw=A/np.sqrt(1.0/w)[:,None] if False else A*(np.sqrt(w)[:,None])
    try:
        cov=np.linalg.inv(Aw.T@Aw); sig_slope=float(np.sqrt(cov[1,1]))
    except Exception: sig_slope=np.nan
    slope=float(coef_l[1])  # per span (x in 0..1) == total change
    return dict(chi_const=chi_c,chi_lin=chi_l,chi_quad=chi_q,dchi2_lin=chi_c-chi_l,dchi2_quad=chi_c-chi_q,
                slope_span=slope,slope_sig=sig_slope,slope_snr=abs(slope)/sig_slope if sig_slope else np.nan,
                quad_range=float(mod_q.max()-mod_q.min()) if len(mod_q) else np.nan,
                lin_range=float(mod_l.max()-mod_l.min()) if len(mod_l) else np.nan,_mod_lin=mod_l,_mod_quad=mod_q)

def ls_stats(t,y,dy,freq):
    ls=LombScargle(t,y,dy,fit_mean=True,center_data=True,normalization="standard")
    pwr=ls.power(freq,method="auto"); k=int(np.argmax(pwr)); fbest=float(freq[k]); pbest=float(pwr[k])
    fap=np.nan
    # FAP only needed near the screen threshold (power>=0.30); saves time in controls
    if pbest>=0.25:
        try: fap=float(ls.false_alarm_probability(pbest,method="baluev"))
        except Exception: fap=np.nan
    else:
        fap=1.0
    far=np.abs(freq-fbest)>0.05*fbest; p2=float(pwr[far].max()) if far.any() else np.nan
    ms=ls.model(t,fbest); A=float((ms.max()-ms.min())/2)
    sigA=float(np.sqrt(2.0/np.sum(1.0/dy**2)))
    phase=(t*fbest)%1.0; pcov=float(len(np.unique(np.minimum((phase*10).astype(int),9)))/10.0)
    return dict(P_best=1.0/fbest,power=pbest,power2=p2,fap_baluev=fap,amp=A,sig_amp=sigA,
                amp_sig=A/max(sigA,1e-12),phase_cov=pcov), ls, fbest

def screen(ls,tr):
    ls_pass=int(ls["power"]>=0.30 and (np.isfinite(ls["fap_baluev"]) and ls["fap_baluev"]<=1e-4) and ls["amp"]>=0.15 and ls["amp_sig"]>=6)
    lin_pass=int(tr["dchi2_lin"]>=35 and abs(tr["slope_span"])>=0.30 and tr["slope_snr"]>=6)
    quad_pass=int(tr["dchi2_quad"]>=45 and tr["quad_range"]>=0.30)
    return ls_pass,lin_pass,quad_pass,int(bool(ls_pass or lin_pass or quad_pass))

def evaluate(t,y,dy,freq,do_fap=True):
    tr=trend_stats(t,y,dy)
    ls,L,fbest=ls_stats(t,y,dy,freq)
    if not do_fap: ls["fap_baluev"]=np.nan
    a,b,c,d=screen(ls,tr)
    out=dict(ls); out.update({k:v for k,v in tr.items() if not k.startswith("_")})
    out.update(ls_pass=a,lin_pass=b,quad_pass=c,screen_pass=d)
    return out,ls,tr

def wild_cells(g):
    cells=[]
    for (d,f),gg in g.groupby(["date","filt"]):
        if len(gg)>=3:
            m=float(np.median(gg.y.values))
            if abs(m)>0.25: cells.append(f"{d}/{f}:{m:+.2f}(n{len(gg)})")
    return ";".join(cells)
