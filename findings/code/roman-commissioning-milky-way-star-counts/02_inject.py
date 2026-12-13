import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Catalogue-level injections (RULES.md v1 + A1 thresholds, frozen before counts).
# F158 fields. usage: 02_inject.py <prog> [ntrial]
prog=sys.argv[1]; NT=int(sys.argv[2]) if len(sys.argv)>2 else 2000
TH=json.load(open("work/muse_starcounts/thresholds.json"))
R50M=TH["r50_max"]; FWHMM=TH["fwhm_max"]; KF=TH["k_fwhm"]; KL=TH["k_logr"]; SEED=int(TH["seed"])
def ab(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
cols=["m158","sn158","fl158","fl158_e","psf158","psf158_e","ext158","r50158","fwhm158","kron_psf_ratio","pf158"]
d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=cols)
d=d[np.isfinite(d.m158)&np.isfinite(d.sn158)&np.isfinite(d.fl158_e)&(d.fl158_e>0)]
qual=d[(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)]
bright=qual[(qual.sn158>=20)&(qual.sn158<120)&(qual.m158>=20)&(qual.m158<=23.5)&np.isfinite(qual.r50158)&np.isfinite(qual.fwhm158)&np.isfinite(qual.kron_psf_ratio)]
gal_t=bright[(bright.ext158>=0.5)&(bright.r50158>=TH["gal_r50_min"])&(bright.fwhm158>=TH["gal_fwhm_min"])&(bright.kron_psf_ratio>=TH["gal_kp_min"])]
star_t=bright[(bright.ext158<0.5)]
print(prog,"templates star",len(star_t),"gal",len(gal_t),"qual",len(qual),flush=True)
don_m=qual.m158.values; don_ke=qual.fl158_e.values; don_pe=qual.psf158_e.values
o=np.argsort(don_m); don_m,don_ke,don_pe=don_m[o],don_ke[o],don_pe[o]
def sample_errs(rng,mt,n):
    lo=np.searchsorted(don_m,mt-1.0); hi=np.searchsorted(don_m,mt+1.0)
    if hi-lo<50: lo=max(0,lo-500); hi=min(len(don_m),hi+500)
    idx=rng.integers(lo,hi,size=n); return don_ke[idx],don_pe[idx]
rng=np.random.default_rng(SEED+int(prog))
centres=np.arange(17.75,26.76,0.5); rows=[]
for kind,templ in [("star",star_t),("gal",gal_t)]:
    tr50=templ.r50158.values; tfw=templ.fwhm158.values; tkp=templ.kron_psf_ratio.values
    for mt in centres:
        idx=rng.integers(0,len(templ),size=NT)
        ke,pe=sample_errs(rng,mt,NT); pe=np.nan_to_num(pe,nan=float(np.nanmedian(pe)) if np.isfinite(pe).any() else 1.0)
        true_fl=10**((31.4-mt)/2.5)
        obs=true_fl+rng.normal(0,ke); sn=np.where(ke>0,obs/ke,-99)
        obs_psf=np.where(tkp[idx]>0,true_fl/np.maximum(tkp[idx],0.01),np.nan)+rng.normal(0,pe)
        kp=np.where(obs_psf>0,obs/np.where(obs_psf>0,obs_psf,np.nan),np.nan)
        fw=np.clip(tfw[idx]+rng.normal(0,KF/np.maximum(sn,1.0)),0.03,None)
        r50=tr50[idx]*np.exp(rng.normal(0,KL/np.maximum(sn,1.0)))
        mobs=ab(obs); base=(obs>0)&(sn>=5)&(mobs>=17)&(mobs<=27.5)
        starpass=base&(r50<R50M)&(fw<FWHMM)
        galpass=base&(r50>=TH["gal_r50_min"])&(fw>=TH["gal_fwhm_min"])&(kp>=TH["gal_kp_min"])
        for cut,mask in [("star",starpass),("gal",galpass)]:
            fr=float(np.mean(mask)); rows.append(dict(prog=prog,kind=kind,cut=cut,mag_true=round(float(mt),2),n_inj=NT,n_pass=int(mask.sum()),frac=fr,frac_err=float(np.sqrt(fr*(1-fr)/NT))))
        print(prog,kind,round(float(mt),2),"starfrac",round(float(np.mean(starpass)),4),"galfrac",round(float(np.mean(galpass)),4),flush=True)
pd.DataFrame(rows).to_csv(f"work/muse_starcounts/results/inject_{prog}.csv",index=False)
print("saved",prog,flush=True)
