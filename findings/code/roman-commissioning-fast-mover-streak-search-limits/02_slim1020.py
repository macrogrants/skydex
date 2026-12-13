import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import glob, numpy as np, pandas as pd
COLS=["x_psf","y_psf","ra_psf","dec_psf","ra_psf_err","dec_psf_err","semimajor","semiminor","fwhm","ellipticity","nn_distance","det_significance","sharpness","roundness1","is_extended","aper01_flux","aper02_flux","aper04_flux","aper08_flux","psf_flux","psf_flux_err","warning_flags","image_flags","psf_flags","psf_gof","det"]
src=sorted(glob.glob("work/movers/cat/1020/*.parquet")); out="work/muse_streaks/cat1020_slim"; os.makedirs(out,exist_ok=True)
ntot=0; done=0
for i,f in enumerate(src):
    dest=os.path.join(out,os.path.basename(f))
    if os.path.exists(dest): done+=1; continue
    d=pd.read_parquet(f,columns=COLS)
    pf=d["psf_flux"].values.astype(float); pe=d["psf_flux_err"].values.astype(float)
    sn=np.where(pe>0,pf/np.where(pe>0,pe,1),np.nan)
    m=(pf>0)&np.isfinite(sn)&(sn>=3.5)
    d=d.loc[m].copy(); d["sn_psf"]=sn[m].astype("float32")
    d.to_parquet(dest,index=False,compression="zstd"); ntot+=len(d)
    if i%50==0: print(i,f,len(d),flush=True)
print("done slim1020 files",len(src),"skipped",done,"new rows",ntot)
