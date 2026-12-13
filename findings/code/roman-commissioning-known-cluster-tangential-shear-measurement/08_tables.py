import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import pandas as pd
W="work/muse_clustershear"; R=f"{W}/results"
parts=[]
def add(name,df):
    parts.append(f"### {name}\nrows={len(df)}\n")
    parts.append(df.to_csv(index=False))
for name in ["audit_stats","pa_test","fetch_log","psf_vectors","match_log","pooled_profiles","per_cluster_profiles","cluster_summary","pooled_summary","random_summary","planted_profiles","diagnostics_profiles","ndet_sensitivity","abell_parent_secondary","pixel_checks"]:
    p=f"{R}/{name}.csv"
    if os.path.exists(p):
        try: add(name,pd.read_csv(p,dtype=str))
        except Exception as e: parts.append(f"### {name}\nREAD FAIL {e}\n")
# slim source counts per prog
for prog in ["1049","1061","1062","1084"]:
    p=f"{R}/sources_{prog}.parquet"
    if os.path.exists(p):
        d=pd.read_parquet(p); parts.append(f"### sources_{prog} counts\nsources_with_shapes={len(d)} ndet>=1={int((d.n_det>=1).sum())} ndet>=2={int((d.n_det>=2).sum())} ndet>=3={int((d.n_det>=3).sum())}\n")
open(f"{R}/tables.txt","w").write("\n".join(parts))
print("tables bytes", os.path.getsize(f"{R}/tables.txt"))
