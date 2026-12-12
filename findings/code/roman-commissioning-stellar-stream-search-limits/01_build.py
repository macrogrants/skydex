"""Build linked source list per program from cached highz L3 cats (family L only).
Adapted from code/highz/04_master.py (read-only): FoF 3px linking in cell pixels,
seeds aper02 S/N>=5, 100px unique-area edge exclusion; adds sharpness aggregation.
usage: 01_build.py <prog>  -> work/muse_streams/linked/<prog>.parquet
No line statistic is computed here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
prog = sys.argv[1]
ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
SEED_SN = 5.0; LINK = 3.0; MATCH = 4.5; EDGE = 100
os.makedirs("work/muse_streams/linked", exist_ok=True)
outp = "work/muse_streams/linked/%s.parquet" % prog
if os.path.exists(outp):
    print("exists", outp); sys.exit(0)
sys.path.insert(0, "code/highz"); import cellwcs
_fam = cellwcs.family(prog)
files = [f for f in sorted(glob.glob("work/highz/cat/%s/*.parquet" % prog)) if _fam.get(os.path.basename(f)[:-8]) == "L"]
print(prog, len(files), "family-L cells", flush=True)
out = []
for ic, fn in enumerate(files):
    cell = os.path.basename(fn)[:-8]
    D = pd.read_parquet(fn)
    D["visit"] = D.visit.astype(str); D["filt"] = D.filt.astype(str)
    D = D[np.isfinite(D.x_centroid) & np.isfinite(D.y_centroid)].reset_index(drop=True)
    if not len(D): continue
    D["sn2"] = D.aper02_flux / D.aper02_flux_err
    seed = D[D.filt.isin(ORDER) & (D.sn2 >= SEED_SN) & (D.x_centroid >= EDGE) & (D.x_centroid < 5000 - EDGE) & (D.y_centroid >= EDGE) & (D.y_centroid < 5000 - EDGE)]
    if len(seed) < 1: continue
    xy = seed[["x_centroid", "y_centroid"]].to_numpy("f8")
    pr = cKDTree(xy).query_pairs(LINK, output_type="ndarray")
    n = len(xy); nc, lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(n, n)), directed=False)
    w = np.clip(seed.sn2.to_numpy("f8"), 1, 50) ** 2
    sw = np.bincount(lab, w, nc)
    mx = np.bincount(lab, w * xy[:, 0], nc) / sw; my = np.bincount(lab, w * xy[:, 1], nc) / sw
    mra = np.bincount(lab, w * seed.ra.to_numpy(), nc) / sw; mdec = np.bincount(lab, w * seed.dec.to_numpy(), nc) / sw
    M = pd.DataFrame(dict(prog=prog, cell=cell, x=mx, y=my, ra=mra, dec=mdec, nseed=np.bincount(lab, minlength=nc)))
    mxy = np.c_[mx, my]
    acc = {f: dict(ndet=np.zeros(nc, "i2"), sw2=np.zeros(nc), sf2=np.zeros(nc), snmax=np.zeros(nc, "f4"),
                   r50=np.zeros(nc), fw=np.zeros(nc), ext=np.zeros(nc), sharp=np.zeros(nc), swt=np.zeros(nc)) for f in ORDER}
    for (visit, filt), g in D.groupby(["visit", "filt"], sort=False):
        if filt not in acc or len(g) < 3: continue
        a = acc[filt]; tr = cKDTree(g[["x_centroid", "y_centroid"]].to_numpy("f8"))
        d, i = tr.query(mxy, distance_upper_bound=MATCH); ok = np.isfinite(d); j = i[ok]
        f2 = g.aper02_flux.to_numpy("f8")[j]; e2 = g.aper02_flux_err.to_numpy("f8")[j]
        good = np.isfinite(f2) & np.isfinite(e2) & (e2 > 0)
        idx = np.where(ok)[0][good]; f2, e2, j = f2[good], e2[good], j[good]
        if not len(idx): continue
        a["ndet"][idx] += 1
        a["sw2"][idx] += 1 / e2 ** 2; a["sf2"][idx] += f2 / e2 ** 2
        sn = (f2 / e2).astype("f4"); a["snmax"][idx] = np.maximum(a["snmax"][idx], sn)
        wt = 1 / e2 ** 2; a["swt"][idx] += wt
        a["r50"][idx] += wt * np.nan_to_num(g.fluxfrac_radius_50.to_numpy("f8")[j])
        a["fw"][idx] += wt * np.nan_to_num(g.fwhm.to_numpy("f8")[j])
        a["ext"][idx] += wt * np.nan_to_num(g.is_extended.to_numpy("f8")[j])
        a["sharp"][idx] += wt * np.nan_to_num(g.sharpness.to_numpy("f8")[j])
    for f in ORDER:
        a = acc[f]
        if a["ndet"].max() == 0: continue
        with np.errstate(divide="ignore", invalid="ignore"):
            M["ndet_" + f] = a["ndet"]; M["snmax_" + f] = a["snmax"]
            M["f2_" + f] = (a["sf2"] / a["sw2"]).astype("f4"); M["e2_" + f] = (1 / np.sqrt(a["sw2"])).astype("f4")
            M["r50_" + f] = (a["r50"] / a["swt"]).astype("f4"); M["fwhm_" + f] = (a["fw"] / a["swt"]).astype("f4")
            M["ext_" + f] = (a["ext"] / a["swt"]).astype("f4"); M["sharp_" + f] = (a["sharp"] / a["swt"]).astype("f4")
    out.append(M)
    if ic % 50 == 0: print(ic, len(files), cell, len(M), flush=True)
if out:
    A = pd.concat(out, ignore_index=True); A.to_parquet(outp, index=False)
    print("done", prog, len(A), "linked sources in", len(out), "cells", flush=True)
