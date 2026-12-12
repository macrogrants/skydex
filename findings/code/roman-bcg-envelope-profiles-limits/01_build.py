import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_bcgenvelope")
from bcg_lib import build_tile

prog = sys.argv[1]
B = pd.read_csv("work/muse_bcgenvelope/results/bcg_list.csv", dtype={"prog": str})
centres = [(float(r.ra), float(r.dec)) for _, r in B[B.prog == prog].iterrows()]
T = pd.read_csv(f"work/muse_bcgenvelope/results/tiles_bcg_{prog}.csv", dtype={"prog": str, "visit": str})
_sample2 = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
_merged_all = pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet")
_bright = _merged_all[(_merged_all.m158 < 17) & (_merged_all.fl158 > 0)]
merged = pd.concat([_sample2, _bright], ignore_index=True)
print(prog, "mask sources", len(merged), "tiles", len(T), "bcg centres", centres, flush=True)
cache_dir = f"work/muse_bcgenvelope/cache/{prog}"
os.makedirs(cache_dir, exist_ok=True)
t0 = time.time()
ok = fail = 0
for _, t in T.iterrows():
    ti = int(t.tile_idx)
    cp = f"{cache_dir}/tile_{ti:04d}.npz"
    if os.path.exists(cp):
        ok += 1; continue
    try:
        sp = build_tile(t.key, merged, centres)
        np.savez_compressed(cp, sb=sp["sb"], fin=sp["fin"], maskf=sp["maskf"], ra=sp["ra"], dec=sp["dec"])
        ok += 1
    except Exception as e:
        print("TILEFAIL", t.cell, type(e).__name__, str(e)[:200], flush=True)
        fail += 1
        continue
    del sp
    if (ti + 1) % 10 == 0:
        print(prog, ti + 1, "/", len(T), "ok", ok, "fail", fail, "elapsed", round(time.time() - t0, 1), flush=True)
print(prog, "build done ok", ok, "fail", fail, "elapsed", round(time.time() - t0, 1), flush=True)
