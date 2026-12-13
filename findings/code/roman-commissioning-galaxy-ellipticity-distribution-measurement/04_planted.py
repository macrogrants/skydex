import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
OUT="work/muse_galellip"
rng=np.random.default_rng(20261212)
# real star e pool: rebuild star sample from cons (same cuts as 02)
frames=[]
for prog in ("1049","1062","1084"):
    d=pd.read_parquet(f"{OUT}/cons_{prog}.parquet")
    m=(d.filt=="f158")&(d.mag.values>=19)&(d.mag.values<25)&(d.sn08.values>=10)&(d.psf_flags_med.values==0)&(d.nrows.values>=3)&(d.nvis.values>=2)&(d.ext_mean.values<=0.2)&(d.semimajor.values<0.25)&(d.r50.values<0.20)
    frames.append(d[m])
S=pd.concat(frames,ignore_index=True)
star_e=S.ellipticity.values.astype(float)
n=200000
e_int=rng.beta(2.0,3.0,size=n)*0.95
e_star_in=rng.choice(star_e,size=n,replace=True)
e_obs=np.sqrt(e_int**2+e_star_in**2)
clip=float(np.mean(e_obs>=0.999))
e_obs=np.clip(e_obs,0,0.999)
e_star_est=rng.choice(star_e,size=n,replace=True)
true_rms=float(np.sqrt(np.mean(e_int**2)))
est_D=float(np.mean(e_obs**2)-np.mean(e_star_est**2))
est_rms=float(np.sqrt(max(0.0,est_D)))
row=dict(n=n,true_rms_int=true_rms,recovered_rms_int=est_rms,diff=est_rms-true_rms,
         star_pool_n=int(len(star_e)),clip_frac_ge_0p999=clip,seed=20261212,
         note="catalogue-level quadrature arithmetic/binning test only; intrinsic drawn Beta(2,3)*0.95, combined in quadrature with resampled real star e, corr via independent star resample")
pd.DataFrame([row]).to_csv(f"{OUT}/planted.csv",index=False)
print(row)
