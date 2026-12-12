import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, warnings, pickle
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_icl")
from icl_lib import *
from scipy.spatial import cKDTree

prog = str(sys.argv[1])
filt = sys.argv[2] if len(sys.argv) > 2 else "f158"   # f158 | second
only_clusters = None
if len(sys.argv) > 3 and sys.argv[3]:
    only_clusters = set(sys.argv[3].split(","))

cf = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})
cfp = cf[cf.prog == prog].copy()
if only_clusters:
    cfp = cfp[cfp.cluster_id.isin(only_clusters)]
tiles = pd.read_csv(f"work/muse_icl/results/tiles_{prog}.csv", dtype={"prog": str})
if filt == "second":
    tiles = tiles[tiles.key2.notna() & (tiles.key2 != "")].copy()
    tiles["use_key"] = tiles.key2
else:
    tiles["use_key"] = tiles.key
ra0 = float(tiles.ra0.iloc[0]); dec0 = float(tiles.dec0.iloc[0])

centres = centre_list(cfp)
if filt == "second":
    centres = [c for c in centres if c["kind"] == "cluster"]
# tangent coords of centres and tiles (tile actual centres recomputed for 2nd filter after header fetch in build? use F158 centres for assignment of 2nd-filter tiles: their own centres differ; assignment among themselves uses their stored ra_c/dec_c only approximately for f158. For second filter we recompute tile centres from W below per tile? Simpler: use tiles ra_c/dec_c for both (same cell names, centres close); assignment only partitions pixels among downloaded tiles, small centre offsets do not bias profiles materially and are stated. Documented in HANDOFF.)
for c in centres:
    c["X"], c["Y"] = tangent(c["ra"], c["dec"], ra0, dec0)
    c["X"] = float(c["X"]); c["Y"] = float(c["Y"])
    edges, ann = bins_ann(c["is_abell"])
    c["need"] = ann[1]
tiles["TX"], tiles["TY"] = tangent(tiles.ra_c.values, tiles.dec_c.values, ra0, dec0)
tree = cKDTree(np.column_stack([tiles.TX.values, tiles.TY.values]))

# A3: deduped sample2 for masks + merged bright (m<17) sources
_sample2 = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
_merged_all = pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet")
_bright = _merged_all[(_merged_all.m158 < 17) & (_merged_all.fl158 > 0)]
merged = pd.concat([_sample2, _bright], ignore_index=True)
print(prog, "mask sources", len(_sample2), "sample2 +", len(_bright), "bright", flush=True)
acc = {}
for ci, c in enumerate(centres):
    acc[ci] = Accum(c["is_abell"])

cache_dir = f"work/muse_icl/cache/{prog}"
tag = "f158" if filt == "f158" else "second"
os.makedirs(cache_dir, exist_ok=True)
t0 = time.time()
for ti, t in enumerate(tiles.itertuples()):
    W = (t.ra_ref, t.dec_ref, t.x_ref, t.y_ref, t.ps, t.pc00, t.pc01, t.pc10, t.pc11)
    cache_path = f"{cache_dir}/tile_{ti:04d}_{tag}.npz"
    try:
        if filt == "f158" and os.path.exists(cache_path):
            z = np.load(cache_path)
            sp = dict(sb=z["sb"], fin=z["fin"], maskf=z["maskf"], ra=z["ra"], dec=z["dec"])
        else:
            sp = build_tile(t.use_key, W, merged, ra0, dec0,
                            cache_path=cache_path if filt == "f158" else None)
    except Exception as e:
        print("TILEFAIL", prog, tag, t.cell, type(e).__name__, str(e)[:150], flush=True)
        continue
    Xsp, Ysp = tangent(sp["ra"].ravel(), sp["dec"].ravel(), ra0, dec0)
    # assignment: nearest kept tile centre
    _, nearest = tree.query(np.column_stack([Xsp, Ysp]), k=1, workers=1)
    mine = (nearest == ti)
    sb = sp["sb"].ravel(); fin = sp["fin"].ravel(); mk = sp["maskf"].ravel()
    for ci, c in enumerate(centres):
        if np.hypot(t.TX - c["X"], t.TY - c["Y"]) > c["need"] + 250:
            continue
        dx = Xsp - c["X"]; dy = Ysp - c["Y"]
        r = np.hypot(dx, dy)
        sel = mine & (r < c["need"])
        if not sel.any():
            continue
        acc[ci].add(dx[sel], dy[sel], sb[sel], fin[sel], mk[sel],
                    want_quad=(c["kind"] == "cluster"))
    if (ti + 1) % 20 == 0 or ti == len(tiles) - 1:
        print(prog, tag, ti + 1, "/", len(tiles), "elapsed", round(time.time() - t0, 1), flush=True)
    del sp

out_centres = []
for ci, c in enumerate(centres):
    a = acc[ci]
    rec = dict(ci=ci, **{k: c[k] for k in ("cid", "kind", "ra", "dec", "is_abell", "angle")})
    with open(f"work/muse_icl/results/accum_{prog}_{tag}_{ci:03d}.pkl", "wb") as f:
        pickle.dump(a, f)
    out_centres.append(rec)
pd.DataFrame(out_centres).to_csv(f"work/muse_icl/results/centres_{prog}_{tag}.csv", index=False)
print(prog, tag, "done centres", len(centres), "elapsed", round(time.time() - t0, 1), flush=True)
