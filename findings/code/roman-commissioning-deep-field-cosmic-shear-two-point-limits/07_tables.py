import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import pandas as pd
R="work/muse_shear2pt/results"; parts=[]
def add(name,df):
    parts.append(f"### {name}\nrows={len(df)}\n"); parts.append(df.to_csv(index=False))
for name in ["audit_reuse","exposure_selection","fetch_log","source_counts","psf_vectors","match_log","source_counts_measure","xi_profiles","summary_stats","diagnostics","random_rotations","planted_profiles","gate_results","systematics_budget"]:
    p=f"{R}/{name}.csv"
    if os.path.exists(p):
        try: add(name,pd.read_csv(p,dtype=str))
        except Exception as e: parts.append(f"### {name}\nREAD FAIL {e}\n")
open(f"{R}/tables.txt","w").write("\n".join(parts))
print("tables bytes",os.path.getsize(f"{R}/tables.txt"))
