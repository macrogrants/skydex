import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
# centres: machine copy (audited, read-only source)
cf=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
cf.to_csv("work/muse_intrastars/results/clusters_frozen.csv",index=False)
print("clusters",len(cf)); print(cf[["cluster_id","prog","ra_used","dec_used","C1c"]].to_string())
# 1061 F158-only pooled morphology catalogue from catraw (frozen build)
ra0,dec0=52.46083,-52.58
cosd=np.cos(np.radians(dec0))
cols=["ra","dec","kron_flux","kron_flux_err","aper08_flux","aper08_flux_err","psf_flags","fluxfrac_radius_50","fwhm"]
files=sorted(glob.glob("work/muse_clusters/catraw/1061/*.parquet"))
print("1061 catraw files",len(files),flush=True)
parts=[]
for f in files:
    try: d=pd.read_parquet(f,columns=cols+["filt"])
    except Exception as e: print("skip",f,e); continue
    d=d[d.filt.astype(str).str.lower()=="f158"]
    if len(d)==0: continue
    dx=(d.ra.values-ra0)*cosd*3600; dy=(d.dec.values-dec0)*3600
    q=np.hypot(dx,dy)<=2100
    if q.sum()==0: continue
    d=d[q]
    fl=np.where(d.kron_flux.values>0,d.kron_flux.values,d.aper08_flux.values)
    fe=np.where(d.kron_flux.values>0,d.kron_flux_err.values,d.aper08_flux_err.values)
    parts.append(pd.DataFrame(dict(ra=d.ra.values,dec=d.dec.values,fl158=fl,fl158_e=fe,
        pf158=d.psf_flags.values,r50158=d.fluxfrac_radius_50.values,fwhm158=d.fwhm.values)))
D=pd.concat(parts,ignore_index=True); print("1061 F158 rows in region",len(D),flush=True)
D=D[np.isfinite(D.ra.values)&np.isfinite(D.dec.values)&np.isfinite(D.fl158.values)]
key=(np.round(D.ra.values*7200).astype(np.int64)*1000003+np.round(D.dec.values*7200).astype(np.int64))
D["k"]=key
out=D.groupby("k").agg(ra=("ra","median"),dec=("dec","median"),fl158=("fl158","median"),fl158_e=("fl158_e","median"),
    pf158=("pf158","median"),r50158=("r50158","median"),fwhm158=("fwhm158","median")).reset_index(drop=True)
out["m158"]=31.4-2.5*np.log10(np.where(out.fl158.values>0,out.fl158.values,np.nan))
out["sn158"]=out.fl158.values/np.where(out.fl158_e.values>0,out.fl158_e.values,np.nan)
out["prog"]=1061
os.makedirs("work/muse_intrastars/results",exist_ok=True)
out.to_parquet("work/muse_intrastars/results/sources_1061_f158.parquet",index=False)
print("saved 1061 pooled",len(out),flush=True)
