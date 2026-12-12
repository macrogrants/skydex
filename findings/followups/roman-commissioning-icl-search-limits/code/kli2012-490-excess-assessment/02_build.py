import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings, time
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_490")
from a490_lib import build_tile_multi, load_merged_1049, key_tag

# usage: 02_build.py <shard 0|1>
shard = int(sys.argv[1]) if len(sys.argv) > 1 else 0
P = pd.read_csv("work/muse_490/results/primary_tiles.csv")
V = pd.read_csv("work/muse_490/results/pervisit_tiles.csv")
keys = sorted(set(P.key) | set(V.key))
keys = [k for k in keys if int(key_tag(k), 16) % 2 == shard]
print("shard", shard, "keys", len(keys), flush=True)
merged, _ = load_merged_1049()
os.makedirs("work/muse_490/cache", exist_ok=True)
log = []
t0 = time.time()
for i, key in enumerate(keys):
    tag = key_tag(key)
    path = f"work/muse_490/cache/{tag}.npz"
    if os.path.exists(path):
        log.append(dict(key=key, tag=tag, status="cached")); continue
    try:
        out = build_tile_multi(key, merged)
        np.savez(path, sb=out["sb"], fin=out["fin"], mask=out["mask"], ra=out["ra"], dec=out["dec"])
        log.append(dict(key=key, tag=tag, status="built", ra_c=out["ra_c"], dec_c=out["dec_c"], exp_time=out["exp_time"]))
        print("built", i + 1, "/", len(keys), key.split("_")[-1], round(time.time() - t0, 1), flush=True)
    except Exception as e:
        log.append(dict(key=key, tag=tag, status=f"FAIL {type(e).__name__}: {str(e)[:120]}"))
        print("FAIL", key, type(e).__name__, str(e)[:120], flush=True)
pd.DataFrame(log).to_csv(f"work/muse_490/results/build_log_{shard}.csv", index=False)
print("done shard", shard, "elapsed", round(time.time() - t0, 1), flush=True)
