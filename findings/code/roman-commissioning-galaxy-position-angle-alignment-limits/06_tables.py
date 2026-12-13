import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import pandas as pd
R = "work/muse_paalign/results"
parts = []
def add(name):
    p = f"{R}/{name}.csv"
    if os.path.exists(p):
        try:
            d = pd.read_csv(p, dtype=str)
            parts.append(f"### {name}.csv\nrows={len(d)}\n" + d.to_csv(index=False))
        except Exception as e:
            parts.append(f"### {name}.csv\nREAD FAIL {e}\n")
    else:
        parts.append(f"### {name}.csv\nMISSING\n")
for n in ["exposure_selection","fetch_log","sample_counts","pa_distribution","psf_compare","psf_pa_by_det","pa_noise_repeat","pa_noise_splithalf","pair_profiles","summary_stats","shuffle_summary","planted_profiles","planted_perfield","gate_results","psf_vectors"]:
    add(n)
for n in ["summary.txt","counts.txt"]:
    p = f"{R}/{n}"
    if os.path.exists(p):
        parts.append(f"### {n}\n" + open(p).read())
open(f"{R}/tables.txt","w").write("\n".join(parts))
print("tables bytes", os.path.getsize(f"{R}/tables.txt"))
