import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
out=[]
for prog in ["1049","1062","1084"]:
    G=pd.read_parquet("work/muse_mergers/parent_%s.parquet"%prog)
    print(prog, len(G), list(G.columns), flush=True)
    base=G[(G.m158>=18.0)&(G.m158<=23.5)&(G.sn08>=15)&(G.extf>0.5)&(G.psf_flags==0)&(G.nrows>=3)&(G.nvis>=2)]
    print(prog,"base bright extended",len(base), flush=True)
    for ellmax in [0.3,0.35,0.4,0.5]:
        for semimin in [0.5,0.7,0.9]:
            for magmax in [23.0,23.5]:
                m=base[(base.ellipticity<=ellmax)&(base.semimajor>=semimin)&(base.semimajor<=3.0)&(base.r50>=0.3)&(base.nn_distance>=2.0)&(base.m158<=magmax)]
                out.append(dict(prog=prog,ellmax=ellmax,semimin=semimin,magmax=magmax,n=len(m)))
    # quantiles for context
    for c in ["m158","ellipticity","semimajor","r50","nn_distance","sn08"]:
        if c in base: print(prog,c, np.nanpercentile(base[c].dropna(),[10,50,90,99]).round(3).tolist(), flush=True)
pd.DataFrame(out).to_csv("work/muse_ringgal/counts_grid.csv",index=False)
print(pd.DataFrame(out).to_string(index=False))
