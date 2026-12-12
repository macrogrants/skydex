import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, glob
def robust(v):
    v=v[np.isfinite(v)]
    if len(v)<20: return (np.nan,np.nan,len(v))
    m=np.median(v); return m,1.4826*np.median(np.abs(v-m)),len(v)
for prog,files in [("1062",glob.glob("work/highz/master/1062_*.parquet")),("1084",glob.glob("work/highz/master/1084_*.parquet")),("1049",["work/muse_compactgal/master/1049_0.parquet"]),("1061",["work/muse_compactgal/master/1061_0.parquet"])]:
    D=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)
    m=31.4-2.5*np.log10(np.where(D.f2_f158.to_numpy(float)>0,D.f2_f158.to_numpy(float),np.nan))
    sn=D.f2_f158.to_numpy(float)/D.e2_f158.to_numpy(float)
    q=D.f4_f158.to_numpy(float)/D.f2_f158.to_numpy(float)
    print("\n==",prog,"n",len(D),"filters cols f158 ncovmax", D.ncov_f158.max() if "ncov_f158" in D else None)
    print(" nsns5_f158 dist (sn>=8,m<25):", pd.Series(D.nsn5_f158.to_numpy(float)[(sn>=8)&(m<25)]).value_counts().sort_index().to_dict())
    print(" ndet_f158 dist:", pd.Series(D.ndet_f158.to_numpy(float)[(sn>=8)&(m<25)]).value_counts().sort_index().head(8).to_dict())
    for lo in range(18,26):
        sel=(D.ext_f158.to_numpy(float)<0.10)&(sn>=8)&(m>=lo)&(m<lo+1)
        rm,rs,n=robust(D.r50_f158.to_numpy(float)[sel]); fm,fs,_=robust(D.fwhm_f158.to_numpy(float)[sel]); qm,qs,_=robust(q[sel]); em,es,_=robust(D.ext_f158.to_numpy(float)[sel])
        selg=(D.ext_f158.to_numpy(float)>0.9)&(sn>=8)&(m>=lo)&(m<lo+1)
        gm,gs,ng=robust(D.r50_f158.to_numpy(float)[selg])
        print(f" m{lo}-{lo+1} star n={n} r50 {rm:.3f}+-{rs:.3f} fwhm {fm:.3f}+-{fs:.3f} q {qm:.3f}+-{qs:.3f} extmed {em:.2f} | gal n={ng} r50 {gm:.3f}+-{gs:.3f}")
