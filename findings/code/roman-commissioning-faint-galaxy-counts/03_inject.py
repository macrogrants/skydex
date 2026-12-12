import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Catalogue-level injections (RULES.md completeness model). Thresholds/scatter
# constants are FROZEN in work/muse_faintcounts/thresholds.json (Amendment A1,
# written after bright calibration and before counts). Edit that file only
# by a dated amendment in RULES.md before any counts run.
# usage: 03_inject.py <prog> [ntrial_per_bin]
prog=sys.argv[1]; NT=int(sys.argv[2]) if len(sys.argv)>2 else 4000
TH=json.load(open("work/muse_faintcounts/thresholds.json"))
R50_MIN=TH["r50_min"]; FWHM_MIN=TH["fwhm_min"]; KP_MIN=TH["kp_min"]
K_FWHM=TH["k_fwhm"]; K_LOGR=TH["k_logr"]; K_KP=TH["k_kp"]; SEED=int(TH.get("seed",20261212))
def is_gal(r50,fwhm,kp):
    return (r50>=R50_MIN)&(fwhm>=FWHM_MIN)&(kp>=KP_MIN)
def ab(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet")
d=d[np.isfinite(d.m158)&np.isfinite(d.sn158)&np.isfinite(d.fl158_e)&(d.fl158_e>0)]
qual=d[(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)]
bright=qual[(qual.sn158>=20)&(qual.sn158<120)&(qual.m158>=20)&(qual.m158<=23.5)&np.isfinite(qual.r50158)&np.isfinite(qual.fwhm158)&np.isfinite(qual.kron_psf_ratio)]
gal_t=bright[(bright.ext158>=0.5)&is_gal(bright.r50158.values,bright.fwhm158.values,bright.kron_psf_ratio.values)]
star_t=bright[(bright.ext158<0.5)]
print(prog,"bright gal templates",len(gal_t),"star templates",len(star_t),flush=True)
# donor errors: observed mag bins
don_m=qual.m158.values; don_ke=qual.fl158_e.values; don_pe=qual.psf158_e.values
order=np.argsort(don_m); don_m,don_ke,don_pe=don_m[order],don_ke[order],don_pe[order]
def sample_errs(rng,mt,n):
    lo=np.searchsorted(don_m,mt-1.0); hi=np.searchsorted(don_m,mt+1.0)
    if hi-lo<50: lo=max(0,lo-500); hi=min(len(don_m),hi+500)
    idx=rng.integers(lo,hi,size=n); return don_ke[idx],don_pe[idx]
rng=np.random.default_rng(SEED+int(prog))
centres=np.arange(20.25,26.76,0.5)
rows=[]
# size terciles of gal templates (this field)
if len(gal_t):
    t1,t2=np.nanpercentile(gal_t.r50158.values,[33.3,66.7])
else: t1=t2=np.nan
for kind,templ in [("gal",gal_t),("star",star_t)]:
    if len(templ)==0: continue
    tr50=templ.r50158.values; tfw=templ.fwhm158.values; tkp=templ.kron_psf_ratio.values
    for mt in centres:
        idx=rng.integers(0,len(templ),size=NT)
        ke,pe=sample_errs(rng,mt,NT)
        true_fl=10**((31.4-mt)/2.5)
        obs_kron=true_fl+rng.normal(0,ke)
        sn=np.where(ke>0,obs_kron/ke,-99)
        # psf flux obs: template ratio applied to true kron, noise pe
        obs_psf=np.where(tkp[idx]>0,true_fl/np.maximum(tkp[idx],0.01),np.nan)+rng.normal(0,np.nan_to_num(pe,nan=np.nanmedian(pe) if np.isfinite(pe).any() else 1.0))
        kp_obs=np.where(obs_psf>0,obs_kron/np.where(obs_psf>0,obs_psf,np.nan),np.nan)
        fw_obs=np.clip(tfw[idx]+rng.normal(0,K_FWHM/np.maximum(sn,1.0)),0.03,None)
        r50_obs=tr50[idx]*np.exp(rng.normal(0,K_LOGR/np.maximum(sn,1.0)))
        mobs=ab(obs_kron)
        rec=(obs_kron>0)&(sn>=5)&(mobs>=17)&(mobs<=27.5)&is_gal(r50_obs,fw_obs,kp_obs)
        # recovery should attribute to TRUE mag bin (mt), which is the injection design
        frac=float(np.mean(rec)); err=float(np.sqrt(frac*(1-frac)/NT))
        rows.append(dict(prog=prog,kind=kind,mag_true=mt,n_inj=NT,n_rec=int(rec.sum()),frac=frac,frac_err=err))
        if kind=="gal":
            sz=tr50[idx]
            for lab,mask in [("small",sz<=t1),("mid",(sz>t1)&(sz<=t2)),("large",sz>t2)]:
                f=float(np.mean(rec[mask])) if mask.sum() else np.nan
                rows.append(dict(prog=prog,kind=f"gal_{lab}",mag_true=mt,n_inj=int(mask.sum()),n_rec=int(rec[mask].sum()),frac=f,frac_err=float(np.sqrt(max(f*(1-f),0)/max(mask.sum(),1)))))
        print(prog,kind,round(float(mt),2),"frac",round(frac,4),flush=True)
out=pd.DataFrame(rows); out.to_csv(f"work/muse_faintcounts/results/inject_{prog}.csv",index=False)
print(out.to_string(index=False),flush=True)
