import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
TARGETS={"NGC1433":(9.04,29.78),"NGC3213":(21.984,31.71),"NGC7145":(23.60,31.86),"PGC028923":(27.79,32.22)}
def err_model(M,suf):
    fc=f"aper02_flux_{suf}"; ec=f"aper02_flux_err_{suf}"
    sub=M[np.isfinite(M[fc])&(M[fc]>0)&np.isfinite(M[ec])&(M[ec]>0)]
    lf=np.log10(sub[fc].values); e=sub[ec].values
    bins=np.quantile(lf,np.linspace(0,1,21)); bins=np.unique(bins)
    cen=[]; med=[]
    for lo,hi in zip(bins[:-1],bins[1:]):
        s=(lf>=lo)&(lf<hi)
        if s.sum()>50: cen.append(np.median(lf[s])); med.append(np.median(e[s]))
    return np.array(cen),np.array(med)
def err_at(model,flux):
    cen,med=model; return np.exp(np.interp(np.log10(np.maximum(flux,1e-3)),cen,np.log(np.maximum(med,1e-3))))
def mag2flux(m): return 10**((31.4-m)/2.5)
rng=np.random.default_rng(20261212)
allrows=[]
for name,(dist,dm) in TARGETS.items():
    peak=dm-8.5
    M=pd.read_parquet(f"work/muse_gc/sample/{name}_matched.parquet")
    m158=err_model(M,"158"); m062=err_model(M,"062")
    rows=[]
    for off in np.arange(-2.0,3.0,0.5):
        lo=peak+off; n=2000
        mag158=rng.uniform(lo,lo+0.5,n); col=rng.uniform(0.9,2.4,n)
        f158=mag2flux(mag158); f062=mag2flux(mag158+col)
        e158=err_at(m158,f158); e062=err_at(m062,f062)
        o158=f158+rng.normal(0,e158); o062=f062+rng.normal(0,e062)
        with np.errstate(divide="ignore",invalid="ignore"):
            mm158=np.where(o158>0,31.4-2.5*np.log10(o158),np.nan)
            cc=np.where((o158>0)&(o062>0),-2.5*np.log10(o062/o158),np.nan)
        rec=(o158/e158>=8)&(o062/e062>=5)&(mm158>=peak-1.5)&(mm158<=peak+1.5)&(cc>=0.7)&(cc<=2.8)
        rows.append(dict(target=name,mag_lo=lo,mag_hi=lo+0.5,n=n,recovered=int(rec.sum()),frac=float(rec.mean())))
    R=pd.DataFrame(rows); R.to_csv(f"work/muse_gc/results/{name}_injection.csv",index=False)
    # recovery averaged over GCLF-weighted mags in window: integrate gaussian sigma1.2 over bins in [-1.5,1.5]
    from math import erf
    w=[]
    for _,r in R.iterrows():
        # weight = GCLF prob in bin
        a=(r.mag_lo-peak)/1.2; b=(r.mag_hi-peak)/1.2
        w.append(0.5*(erf(b/np.sqrt(2))-erf(a/np.sqrt(2))))
    w=np.array(w); inw=(R.mag_lo>=peak-1.5)&(R.mag_hi<=peak+1.5)
    rec_win=float(np.sum(w[inw]*R.frac.values[inw])/np.sum(w[inw])) if inw.sum() else np.nan
    print(name,f"peak={peak:.2f} GCLF-weighted recovery in window={rec_win:.3f}")
    print(R.to_string(index=False))
    allrows.append(dict(target=name,peak=peak,recovery_window=rec_win))
    R.assign(recovery_window=rec_win).to_csv(f"work/muse_gc/results/{name}_injection.csv",index=False)
S=pd.DataFrame(allrows); S.to_csv("work/muse_gc/results/injection_summary.csv",index=False)
print(S.to_string(index=False))
