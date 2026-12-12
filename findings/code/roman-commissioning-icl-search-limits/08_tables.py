import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, warnings
warnings.simplefilter("ignore")
import pandas as pd

EID = open("work/muse_icl/results/entry_id.txt").read().strip() if os.path.exists("work/muse_icl/results/entry_id.txt") else None
parts = []
def add(name, df):
    if df is None or len(df) == 0:
        return
    parts.append(f"### {name}\n" + df.to_csv(index=False))

try:
    F = pd.read_csv("work/muse_icl/results/cluster_final.csv")
    add("cluster_final.csv", F)
except Exception as e:
    parts.append(f"### cluster_final (missing: {e})")
for f in sorted(glob.glob("work/muse_icl/results/profiles_*_f158.csv")):
    try:
        d = pd.read_csv(f)
        d = d[d.kind == "cluster"]
        add(f.split("/")[-1] + " (cluster centres)", d)
    except Exception:
        pass
for f in sorted(glob.glob("work/muse_icl/results/profiles_*_second.csv")):
    try:
        add(f.split("/")[-1], pd.read_csv(f))
    except Exception:
        pass
for f in sorted(glob.glob("work/muse_icl/results/injections_*.csv")):
    if "all" in f:
        continue
    try:
        add(f.split("/")[-1], pd.read_csv(f))
    except Exception:
        pass
for f in sorted(glob.glob("work/muse_icl/results/tiles_*.csv")):
    try:
        d = pd.read_csv(f)
        add(f.split("/")[-1] + f" ({len(d)} tiles)", d[["prog", "cell", "visit", "ra_c", "dec_c", "exp_time", "second_filt"]])
    except Exception:
        pass
txt = "\n".join(parts)
out = "work/muse_icl/results/tables.txt"
with open(out, "w") as fh:
    fh.write(txt)
print("wrote", out, len(txt), "bytes; sections", txt.count("### "))
