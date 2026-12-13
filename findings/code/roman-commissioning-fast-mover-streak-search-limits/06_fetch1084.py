import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys; sys.path.insert(0,"code")
import pandas as pd, numpy as np, pyarrow as pa, pyarrow.parquet as pq
from s3util import get
COLS=["x_psf","y_psf","ra_psf","dec_psf","ra_psf_err","dec_psf_err","semimajor","semiminor","fwhm","ellipticity","nn_distance","det_significance","sharpness","roundness1","is_extended","aper01_flux","aper02_flux","aper04_flux","aper08_flux","psf_flux","psf_flux_err","warning_flags","image_flags","psf_flags","psf_gof"]
W="work/muse_streaks"; out=f"{W}/cat1084_slim"; tmp=f"{W}/tmp1084"; os.makedirs(out,exist_ok=True); os.makedirs(tmp,exist_ok=True)
EX=pd.read_csv(f"{W}/exposures_1084_subset.csv")
for i,r in EX.iterrows():
    exp=r["exp"]; filt=str(r["filt"]).lower(); dest=f"{out}/{exp}_{filt}.parquet"
    if os.path.exists(dest): continue
    tabs=[]
    for det in range(1,19):
        key=f"roman/public/1084/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"; f=get(key,f"{tmp}/{os.path.basename(key)}")
        t=pq.read_table(f,columns=COLS); n=t.num_rows
        tabs.append(t.append_column("det",pa.array(np.full(n,det,np.int8)))); os.remove(f)
    t=pa.concat_tables(tabs); d=t.to_pandas()
    pf=d["psf_flux"].values.astype(float); pe=d["psf_flux_err"].values.astype(float); sn=np.where(pe>0,pf/np.where(pe>0,pe,1),np.nan)
    m=(pf>0)&np.isfinite(sn)&(sn>=3.5); d=d.loc[m].copy(); d["sn_psf"]=sn[m].astype("float32")
    d.to_parquet(dest,index=False,compression="zstd")
    print(i,exp,filt,len(d),flush=True)
print("done 1084 fetch")
