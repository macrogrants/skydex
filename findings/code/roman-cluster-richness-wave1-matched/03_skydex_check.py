import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import subprocess, sys
# Skydex index check at the 19 frozen centres. Record only; no centre correction claimed.
cmd = [".venv/bin/python", "code/skydex/match.py", "--csv", "work/muse_clusterrich/results/cluster_list.csv",
       "--ra-col", "ra", "--dec-col", "dec", "--id-col", "key", "--radius", "180",
       "--out", "work/muse_clusterrich/results/skydex_matches.csv"]
print(" ".join(cmd), flush=True)
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout); print(r.stderr, file=sys.stderr)
with open("work/muse_clusterrich/results/skydex_check.log", "w") as f:
    f.write(r.stdout); f.write(r.stderr)
print("exit", r.returncode)
