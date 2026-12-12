"""Merge per-cell score tables, remove duplicates between overlapping cells (1 arcsec, deeper kept), print the cut flow
and the real-versus-control counts per machine grade; match the known-lens list where one exists.
usage: 03b_merge.py <prog> [known_csv]"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
prog = sys.argv[1]
std = set(open("work/lens/cells_%s_use.txt" % prog).read().split())      # standard-grid cells searched
fs = [f for f in sorted(glob.glob("work/lens/score/%s/*.parquet" % prog)) if not f.endswith("_segs.parquet") and os.path.basename(f)[:-8] in std]
d = pd.concat([pd.read_parquet(f) for f in fs if os.path.getsize(f) > 2000], ignore_index=True)
ncell = len(fs)
d = d.sort_values("sig158").reset_index(drop=True)
dec0 = np.radians(d.dec.median())
xy = np.c_[d.ra * np.cos(dec0), d.dec] * 3600
tr = cKDTree(xy)
drop = set()
for i, j in sorted(tr.query_pairs(1.0)):
    if i in drop or j in drop:
        continue
    drop.add(max(i, j))
d = d.drop(index=list(drop)).reset_index(drop=True)
# bright-contamination veto (amendment 6): fraction of pixels beyond 3.3" brighter than 5 sigma in the F158 full stack
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as LL
yy, xx = np.mgrid[0:LL.S, 0:LL.S]; outer = np.hypot(xx - LL.HS, yy - LL.HS) > 3.3 / LL.PIX
d["crowd"] = np.nan
for cell, gp in d.groupby("cell"):
    z = np.load("work/lens/cut/%s/%s.npz" % (prog, cell), allow_pickle=True)
    di = [str(f) for f in z["filts"]].index("f158")
    c = z["cut"][gp.idx.values, di, 0]; sg = z["sig"][gp.idx.values, di, 0]
    d.loc[gp.index, "crowd"] = (c[:, outer] > 5 * sg[:, None]).mean(axis=1)
d["sample0"] = d["sample"]
d.loc[(d.crowd > 0.40) & (d["sample"] != "none"), "sample"] = "veto"
d.to_parquet("work/lens/score_%s.parquet" % prog)
segs = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("work/lens/score/%s/*_segs.parquet" % prog)) if os.path.getsize(f) > 2000 and os.path.basename(f)[:-13] in std], ignore_index=True)
segs = segs.merge(d[["cell", "idx"]], on=["cell", "idx"])
segs.to_parquet("work/lens/segs_%s.parquet" % prog)
L = []
L.append("program %s: %d cells with targets tables, %d stored targets after removing %d duplicates" % (prog, ncell, len(d), len(drop)))
L.append("samples: " + str(d["sample"].value_counts().to_dict()))
for smp in ("red", "blue"):
    g = d[d["sample"] == smp]
    L.append("--- %s sample: %d targets" % (smp, len(g)))
    for mode in ("real", "Q", "R", "X"):
        c = g["g_" + mode].value_counts().to_dict()
        L.append("  %-4s A %4d  B %4d  N %5d  U %3d | targets with ARC %4d, PAIR %4d, tangential-before-curvature %4d" % (
            mode, c.get("A", 0), c.get("B", 0), c.get("N", 0), c.get("U", 0), (g["narc_" + mode] > 0).sum(), (g["npair_" + mode] > 0).sum(), (g["nnc_" + mode] > 0).sum()))
    L.append("  real: RING(a) %d, RING(b)>=7 %d" % (g.ring_a.fillna(False).astype(bool).sum(), (g.ring_b >= 7).sum()))
if len(sys.argv) > 2:
    k = pd.read_csv(sys.argv[2])
    kxy = np.c_[k.ra * np.cos(dec0), k.dec] * 3600
    dist, ix = tr.query(kxy)           # tree is on the pre-dedup table; rebuild on d
    tr2 = cKDTree(np.c_[d.ra * np.cos(dec0), d.dec] * 3600)
    dist, ix = tr2.query(kxy)
    # footprint: within 20" of any stored target counts as inside the searched area
    k["nearest_arcsec"] = dist
    k["in_area"] = [len(x) > 0 for x in tr2.query_ball_point(kxy, 30.0)]
    m = dist < np.where(k.src.values == "Faure2008", 2.5, 1.5)     # Faure 2008 positions are given to 0.1 s / 1 arcsec
    for c in ("cell", "idx", "sample", "g_real", "mag15", "gcol", "pri"):
        k[c] = np.where(m, d[c].values[ix], None)
    k["t_ra"] = np.where(m, d.ra.values[ix], np.nan); k["t_dec"] = np.where(m, d.dec.values[ix], np.nan)
    k.to_csv("work/lens/known/known_%s_matched.csv" % prog, index=False)
    L.append("--- known lenses/candidates: %d entries, %d inside the searched area (a stored target within 30\")" % (len(k), k.in_area.sum()))
    ka = k[k.in_area]
    t = ka.groupby(["src", "tier"]).apply(lambda g: pd.Series(dict(n=len(g), has_target=g.cell.notna().sum(), red=(g["sample"] == "red").sum(),
                                                                   blue=(g["sample"] == "blue").sum(), MA=(g.g_real == "A").sum(), MB=(g.g_real == "B").sum())))
    L.append(t.to_string())
open("work/lens/merge_%s.txt" % prog, "w").write("\n".join(L) + "\n")
print("\n".join(L))
