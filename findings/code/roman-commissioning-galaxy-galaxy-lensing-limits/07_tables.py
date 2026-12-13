import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import pandas as pd
R="work/muse_gglens/results"; parts=[]
def add(name,df):
    parts.append(f"### {name}\nrows={len(df)}\n"); parts.append(df.to_csv(index=False))
for name in ["stepzero_counts","stepzero2_counts","stepzero3_counts","exposure_selection_1049","fetch_log_1049","source_counts_1049","psf_vectors_1049","match_log_1049","source_counts_measure","profiles","summary_wm","gate_results","systematics_budget","random_rotations","planted_profiles","random_points"]:
    p=f"{R}/{name}.csv"
    if os.path.exists(p):
        try: add(name,pd.read_csv(p,dtype=str))
        except Exception as e: parts.append(f"### {name}\nREAD FAIL {e}\n")
parts.append("### psf_summary\n"+open(f"{R}/psf_summary.txt").read())
parts.append("### verdict\n"+open(f"{R}/verdict.txt").read())
open(f"{R}/tables.txt","w").write("\n".join(parts))
print("tables bytes",os.path.getsize(f"{R}/tables.txt"))
