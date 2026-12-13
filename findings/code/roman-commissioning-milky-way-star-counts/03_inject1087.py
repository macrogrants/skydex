import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# 1087 catalogue-level injections (RULES v1+A1). Templates/donors from the
# every-10th-exposure subsample pooled bright/quality rows.
TH=json.load(open("work/muse_starcounts/thresholds.json")); THR=TH["thr1087"]; K=TH["k1087"]; FL=TH["floor1087"]; SEED=int(TH["seed"])
NT=2000
files=sorted(glob.glob("work/pm/kepler1087/roman/*_f146.parquet"))[::10]
cols=["fwhm","psf_flux","psf_flux_err","psf_flags"]
ch=[]
for f in files:
    d=pd.read_parquet(f,columns=cols)
    d=d[np.isfinite(d.psf_flux)&np.isfinite(d.psf_flux_err)&(d.psf_flux_err>0)&np.isfinite(d.fwhm)]
    m=31.4-2.5*np.log10(np.where(d.psf_flux.values>0,d.psf_flux.values,np.nan))
    sn=d.psf_flux.values/d.psf_flux_err.values
    q=np.isfinite(m)&(sn>=5)&(m>=17)&(m<=27.5)&(d.psf_flags.values==0)
    ch.append(pd.DataFrame(dict(m=m[q],sn=sn[q],fwhm=d.fwhm.values[q],pe=d.psf_flux_err.values[q])))
Q=pd.concat(ch,ignore_index=True); print("1087 donor pool",len(Q),flush=True)
bright=Q[(Q.sn>=20)&(Q.sn<120)&(Q.m>=20)&(Q.m<=23.5)]
star_t=bright[bright.fwhm<THR]; gal_t=bright[bright.fwhm>=THR]
print("templates star",len(star_t),"gal",len(gal_t),flush=True)
o=np.argsort(Q.m.values); dm=Q.m.values[o]; dpe=Q.pe.values[o]
def sample_pe(rng,mt,n):
    lo=np.searchsorted(dm,mt-1.0); hi=np.searchsorted(dm,mt+1.0)
    if hi-lo<50: lo=max(0,lo-500); hi=min(len(dm),hi+500)
    return dpe[rng.integers(lo,hi,size=n)]
rng=np.random.default_rng(SEED+1087); rows=[]
for kind,templ in [("star",star_t),("gal",gal_t)]:
    tfw=templ.fwhm.values
    for mt in np.arange(17.75,25.76,0.5):
        idx=rng.integers(0,len(templ),size=NT); pe=sample_pe(rng,float(mt),NT)
        true_fl=10**((31.4-float(mt))/2.5); obs=true_fl+rng.normal(0,pe)
        sn=np.where(pe>0,obs/pe,-99); mobs=np.where(obs>0,31.4-2.5*np.log10(np.where(obs>0,obs,np.nan)),np.nan)
        sig=np.sqrt(FL**2+(K/np.maximum(sn,1.0))**2)
        fw=np.clip(tfw[idx]+rng.normal(0,sig),0.05,None)
        base=(obs>0)&(sn>=5)&(mobs>=17)&(mobs<=27.5)
        for cut,mask in [("star",base&(fw<THR)),("gal",base&(fw>=THR))]:
            fr=float(np.mean(mask)); rows.append(dict(prog="1087",kind=kind,cut=cut,mag_true=round(float(mt),2),n_inj=NT,n_pass=int(mask.sum()),frac=fr,frac_err=float(np.sqrt(fr*(1-fr)/NT))))
        print(kind,round(float(mt),2),flush=True)
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/inject_1087.csv",index=False)
print("saved 1087",flush=True)
