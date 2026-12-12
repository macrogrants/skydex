"""Area and exposure per filter of a program, from the visit catalogues (coverage proxy of 04_master.py) on a grid of points.
For every family-L cell: a 24 x 24 grid over the unique tile (100..4900 px).  A grid point is covered by a visit coadd if that coadd's
catalogue has >= 2 sources within the radius holding 8 at its mean density (clipped to 6-20 arcsec).  Cells of neighbouring projection
regions overlap on the sky: each grid point is weighted by 1 / (number of family-L cells of the program whose unique tile holds it).
Reported per filter: area covered by >= 1 visit (deg2), median and 10th/90th percentile of the summed exposure time of the covering
coadds, median number of covering visits.  Joint areas: drop filter covered AND >= 2 redder filters covered (the area in which a class
can be selected).  This is the catalogue-level proxy; the fraction of positions with valid pixels is reported from the photometry.
usage: 14_area.py <prog> [k n]  -> work/highz/sel/area_<prog>[_k].csv (and the grid in area_grid_<prog>[_k].parquet)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, "code/highz"); import cellwcs
prog = sys.argv[1]; kpart, npart = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
ORDER = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]; NG = 24; TILE = (4800 * 0.055 / 3600) ** 2
C = cellwcs.cells(prog); cells = sorted(C.index)
meta = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/%s/meta_*.csv" % prog)], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
expt = {(r.cell, r.visit, r.filt): float(r.exptime) for r in meta.itertuples()}
g1 = 100 + (np.arange(NG) + 0.5) * 4800 / NG; gx, gy = [a.ravel() for a in np.meshgrid(g1, g1)]
ctree = cKDTree(np.c_[C.ra_c * np.cos(np.radians(C.dec_c.median())), C.dec_c]); rows = []
for ic, cell in enumerate(cells[kpart::npart]):
    ra, dec = cellwcs.pix2sky(prog, cell, gx, gy); mult = np.ones(len(gx))
    c = C.loc[cell]; near = ctree.query_ball_point([c.ra_c * np.cos(np.radians(C.dec_c.median())), c.dec_c], 0.12)
    for j in near:
        o = C.index[j]
        if o == cell: continue
        x, y = cellwcs.sky2pix(prog, o, ra, dec); mult += (x >= 100) & (x < 4900) & (y >= 100) & (y < 4900)
    D = pd.read_parquet("work/highz/cat/%s/%s.parquet" % (prog, cell), columns=["x_centroid", "y_centroid", "visit", "filt"])
    D["visit"] = D.visit.astype(str); D["filt"] = D.filt.astype(str); D = D[np.isfinite(D.x_centroid)]
    d = dict(cell=np.repeat(cell, len(gx)), x=gx, y=gy, w=1 / mult)
    for f in ORDER: d["n_" + f] = np.zeros(len(gx), "i2"); d["t_" + f] = np.zeros(len(gx), "f4")
    for (visit, filt), g in D.groupby(["visit", "filt"]):
        if filt not in ORDER or len(g) < 3: continue
        rcov = float(np.clip(np.sqrt(8 * 2.5e7 / (np.pi * len(g))), 6 / 0.055, 20 / 0.055))
        cov = cKDTree(g[["x_centroid", "y_centroid"]].to_numpy("f8")).query_ball_point(np.c_[gx, gy], rcov, return_length=True) >= 2
        d["n_" + filt] += cov; d["t_" + filt] += cov * expt.get((cell, visit, filt), 0.0)
    rows.append(pd.DataFrame(d))
G = pd.concat(rows, ignore_index=True); sfx = "" if npart == 1 else "_%d" % kpart
os.makedirs("work/highz/sel", exist_ok=True); G.to_parquet("work/highz/sel/area_grid_%s%s.parquet" % (prog, sfx), index=False)
if npart == 1 or all(os.path.exists("work/highz/sel/area_grid_%s_%d.parquet" % (prog, k)) for k in range(npart)):
    if npart > 1: G = pd.concat([pd.read_parquet("work/highz/sel/area_grid_%s_%d.parquet" % (prog, k)) for k in range(npart)], ignore_index=True)
    a1 = TILE / NG ** 2; out = []
    for f in ORDER:
        k = G["n_" + f] > 0
        if not k.any(): continue
        t = G.loc[k, "t_" + f]; out.append(dict(prog=prog, item=f, area_deg2=round(float((G.w[k]).sum() * a1), 4), exp_median_s=round(float(t.median())), exp_p10_s=round(float(t.quantile(0.1))),
                                              exp_p90_s=round(float(t.quantile(0.9))), nvisit_median=float(G.loc[k, "n_" + f].median())))
    have = [f for f in ORDER if (G["n_" + f] > 0).any()]
    for D_ in ("f087", "f106", "f129"):
        if D_ not in have: continue
        red = [f for f in have if ORDER.index(f) > ORDER.index(D_)]; k = (G["n_" + D_] > 0) & (np.array([G["n_" + f] > 0 for f in red]).sum(axis=0) >= 2)
        out.append(dict(prog=prog, item="class %s: drop filter and >= 2 redder filters" % D_, area_deg2=round(float(G.w[k].sum() * a1), 4)))
        if "f062" in have and D_ != "f062":
            k2 = k & (G.n_f062 > 0); out.append(dict(prog=prog, item="class %s, also F062" % D_, area_deg2=round(float(G.w[k2].sum() * a1), 4)))
    out.append(dict(prog=prog, item="any filter", area_deg2=round(float(G.w[np.array([G["n_" + f] > 0 for f in have]).any(axis=0)].sum() * a1), 4)))
    out.append(dict(prog=prog, item="cells (family L), tiles without overlap weighting", area_deg2=round(G.cell.nunique() * TILE, 4)))
    T = pd.DataFrame(out); T.to_csv("work/highz/sel/area_%s.csv" % prog, index=False); print(T.to_string(index=False))
