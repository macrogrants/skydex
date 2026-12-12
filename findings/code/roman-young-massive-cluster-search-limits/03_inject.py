import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
TARGETS={
 "NGC1433":dict(dist=9.04),"NGC3213":dict(dist=21.984),"NGC7145":dict(dist=23.60),"PGC028923":dict(dist=27.79),
}
for v in TARGETS.values(): v["DM"]=5*np.log10(v["dist"]*1e6/10)
errtab=pd.read_csv("work/muse_ymclusters/results/err_vs_flux.csv")
def median_err(name,filt,flux):
    t=errtab[(errtab.target==name)&(errtab.filt==filt)]
    if not len(t): return np.full_like(flux,20.0,dtype=float)
    # interpolate in log flux using bin centres
    centres=np.sqrt(t.lo.values*np.maximum(t.hi.values,1))
    centres[0]=t.lo.values[0]
    return np.exp(np.interp(np.log10(np.maximum(flux,1)),np.log10(np.maximum(centres,1)),np.log(np.maximum(t.median_err.values,1e-3))))
rng=np.random.default_rng(20261212)
N=20000
rows=[]
for name,cfg in TARGETS.items():
    DM=cfg["DM"]; ka=206265.0/(cfg["dist"]*1e3)
    for hl in [3.0,5.0,10.0]:
        M158=rng.uniform(-14,-8,N)
        # NOTE: injection window is M[-14,-8]; recovery in frozen box M[-15,-8.5] computed on that draw (fraction of injected mags inside box is part of it); also report in-box-only recovery
        inr=(M158>=-15)&(M158<=-8.5)
        col=rng.uniform(-0.4,0.7,N)
        mag158=DM+M158; mag062=mag158+col
        f158=10**((31.4-mag158)/2.5); f062=10**((31.4-mag062)/2.5)
        e158=median_err(name,"158",f158); e062=median_err(name,"062",f062)
        sn158=f158/np.maximum(e158,1e-9); sn062=f062/np.maximum(e062,1e-9)
        colerr=np.sqrt((1.0857/np.maximum(sn158,1e-9))**2+(1.0857/np.maximum(sn062,1e-9))**2)
        hl_as=hl*ka/1000.0  # Amendment A2: pc -> arcsec (ka is arcsec/kpc)
        r50s158=rng.normal(0.13,0.015,N); r50s062=rng.normal(0.103,0.012,N)
        r158=np.sqrt(np.maximum(r50s158,0)**2+hl_as**2)+rng.normal(0,0.03*(10/np.maximum(sn158,1)),N)
        r062=np.sqrt(np.maximum(r50s062,0)**2+hl_as**2)+rng.normal(0,0.03*(10/np.maximum(sn062,1)),N)
        ell=np.abs(rng.normal(0.08,0.08,N))
        rec=(sn158>=8)&(sn062>=5)&(colerr<=0.35)&(col>=-0.6)&(col<=0.9)&inr&(r158>0.18)&(r158<=0.45)&(r062<=0.40)&(ell<=0.45)
        recB=(sn158>=8)&(sn062>=5)&(colerr<=0.35)&(col>=-0.6)&(col<=0.9)&inr&(r158>=0.08)&(r158<=0.18)&(ell<=0.45)
        rec_inbox=rec[inr]; recB_inbox=recB[inr]
        rows.append(dict(target=name,hl_pc=hl,n=N,rec_all=float(rec.mean()),rec_inbox=float(rec_inbox.mean()) if inr.any() else np.nan,rec_tierB_inbox=float(recB_inbox.mean()) if inr.any() else np.nan,
                         frac_mag_inbox=float(inr.mean()),r158_med=float(np.median(r158))))
        print(name,f"hl={hl}pc rec_all={rec.mean():.3f} rec_inbox={rec_inbox.mean():.3f} r158_med={np.median(r158):.3f}",flush=True)
        # by mag bin (inbox)
        for lo,hi in [(-14,-12),(-12,-10),(-10,-8)]:
            sel=inr&(M158>=lo)&(M158<hi)
            if sel.sum()>50:
                rows.append(dict(target=name,hl_pc=hl,n=int(sel.sum()),rec_all=float(rec[sel].mean()),rec_inbox=float(rec[sel].mean()),frac_mag_inbox=np.nan,r158_med=float(np.median(r158[sel]))))
pd.DataFrame(rows).to_csv("work/muse_ymclusters/results/injection.csv",index=False)
print("done inject")
