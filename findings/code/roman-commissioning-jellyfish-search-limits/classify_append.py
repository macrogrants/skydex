import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, pandas as pd
# usage: classify_append.py <batchfile.csv>  (columns passer_id,cls,note)
batch = pd.read_csv(sys.argv[1])
path = "work/muse_jellyfish/results/classifications.csv"
if os.path.exists(path):
    old = pd.read_csv(path)
    old = old[~old.passer_id.isin(batch.passer_id)]
    out = pd.concat([old, batch], ignore_index=True)
else:
    out = batch
out = out.sort_values("passer_id")
out.to_csv(path, index=False)
print("total classified", len(out))
print(out.cls.value_counts().to_dict())
