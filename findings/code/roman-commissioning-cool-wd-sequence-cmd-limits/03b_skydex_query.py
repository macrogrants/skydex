import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import pandas as pd
for prog in (1062,1084):
    p=pd.read_parquet(f"work/muse_wdcool/results/passers_gaia_{prog}.parquet")
    a=p[p.tier=="A"][["ra","dec","m_f158","C1","C2"]].copy(); a.insert(0,"id",range(len(a)))
    a.to_csv(f"work/muse_wdcool/results/skydex_query_{prog}.csv",index=False); print(prog,len(a))
