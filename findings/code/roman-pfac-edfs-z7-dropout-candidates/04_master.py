"""Catalogue-level master list per sky cell from the L4 catalogues of the L3 per-visit coadds (fetched by 01_fetch_l3cat.py).
All visits and filters of a cell share one pixel grid (0.055 arcsec), so detections are linked in pixel coordinates.
  seeds   : detections in any filter with catalogue S/N (aper02, r = 0.2 arcsec) >= SEED_SN, linked friends-of-friends at 3 px
            (any filter, so that the reversed-filter-order control uses the same master list)
  per filter and source: number of visit coadds covering the position.  A visit coadd covers only part of a cell (detector gaps, tile
            edges); it is taken to cover a position if its catalogue has >= 2 sources within a radius that would hold 8 sources at the
            catalogue's mean density over the cell (clipped to 6-20 arcsec).  [First version: >= 3 sources within 20 arcsec, which
            counted positions inside detector gaps as covered; changed in amendment 4 of the rules file.]  This is only a catalogue-level
            proxy: true coverage is decided in the pixels (06_forced.py).
            number of coadds with a detection within 4.5 px (0.25 arcsec) at any S/N, inverse-variance mean aper02/aper04 flux (nJy),
            best single-visit S/N, first/last date of detection, date of every covering visit
  only sources in the unique part of the cell (100 px from the edge) are kept.
usage: 04_master.py <prog> [k n]     -> work/highz/master/<prog>_<k>.parquet"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
prog = sys.argv[1]; kpart, npart = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]; RED = ["f129", "f146", "f158", "f184", "f213"]
SEED_SN = 5.0; LINK = 3.0; MATCH = 4.5; COVR = 20 / 0.055; EDGE = 100
meta = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/%s/meta_*.csv" % prog)], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
meta["mjd"] = pd.to_datetime(meta.t_mean).map(lambda t: t.to_julian_date() - 2400000.5)
mjd = {(r.cell, r.visit, r.filt): r.mjd for r in meta.itertuples()}; expt = {(r.cell, r.visit, r.filt): float(r.exptime) for r in meta.itertuples()}
sys.path.insert(0, "code/highz"); import cellwcs
_fam = cellwcs.family(prog)     # only the newer build of the sky cells (family L) is used: see cellwcs.py
files = [f for f in sorted(glob.glob("work/highz/cat/%s/*.parquet" % prog)) if _fam.get(os.path.basename(f)[:-8]) == "L"][kpart::npart]
os.makedirs("work/highz/master", exist_ok=True); out = []
for ic, fn in enumerate(files):
    cell = os.path.basename(fn)[:-8]; D = pd.read_parquet(fn)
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
    sw = np.bincount(lab, w, nc); mx = np.bincount(lab, w * xy[:, 0], nc) / sw; my = np.bincount(lab, w * xy[:, 1], nc) / sw
    mra = np.bincount(lab, w * seed.ra.to_numpy(), nc) / sw; mdec = np.bincount(lab, w * seed.dec.to_numpy(), nc) / sw
    M = pd.DataFrame(dict(prog=prog, cell=cell, x=mx, y=my, ra=mra, dec=mdec, nseed=np.bincount(lab, minlength=nc)))
    mxy = np.c_[mx, my]
    acc = {f: dict(ncov=np.zeros(nc, "i2"), ndet=np.zeros(nc, "i2"), sw2=np.zeros(nc), sf2=np.zeros(nc), sw4=np.zeros(nc), sf4=np.zeros(nc), snmax=np.zeros(nc, "f4"),
                   nsn5=np.zeros(nc, "i2"), t0=np.full(nc, np.inf), t1=np.full(nc, -np.inf), tc0=np.full(nc, np.inf), tc1=np.full(nc, -np.inf), expcov=np.zeros(nc),
                   r50=np.zeros(nc), fw=np.zeros(nc), ext=np.zeros(nc), swt=np.zeros(nc), psf=np.zeros(nc), flag=np.zeros(nc, "i4")) for f in ORDER}
    for (visit, filt), g in D.groupby(["visit", "filt"], sort=False):
        if filt not in acc or len(g) < 3: continue
        a = acc[filt]; gxy = g[["x_centroid", "y_centroid"]].to_numpy("f8"); tr = cKDTree(gxy)
        rcov = float(np.clip(np.sqrt(8 * 2.5e7 / (np.pi * len(g))), 6 / 0.055, 20 / 0.055))
        cov = tr.query_ball_point(mxy, rcov, return_length=True) >= 2
        t = mjd.get((cell, visit, filt), np.nan)
        a["ncov"] += cov; a["expcov"] += cov * expt.get((cell, visit, filt), 0.0)
        a["tc0"] = np.where(cov, np.minimum(a["tc0"], t), a["tc0"]); a["tc1"] = np.where(cov, np.maximum(a["tc1"], t), a["tc1"])
        d, i = tr.query(mxy, distance_upper_bound=MATCH); ok = np.isfinite(d); j = i[ok]
        f2 = g.aper02_flux.to_numpy("f8")[j]; e2 = g.aper02_flux_err.to_numpy("f8")[j]; f4 = g.aper04_flux.to_numpy("f8")[j]; e4 = g.aper04_flux_err.to_numpy("f8")[j]
        good = np.isfinite(f2) & np.isfinite(e2) & (e2 > 0) & np.isfinite(f4) & np.isfinite(e4) & (e4 > 0)
        idx = np.where(ok)[0][good]; f2, e2, f4, e4, j = f2[good], e2[good], f4[good], e4[good], j[good]
        a["ndet"][idx] += 1; a["sw2"][idx] += 1 / e2 ** 2; a["sf2"][idx] += f2 / e2 ** 2; a["sw4"][idx] += 1 / e4 ** 2; a["sf4"][idx] += f4 / e4 ** 2
        sn = (f2 / e2).astype("f4"); a["snmax"][idx] = np.maximum(a["snmax"][idx], sn); a["nsn5"][idx] += sn >= 5
        a["t0"][idx] = np.minimum(a["t0"][idx], t); a["t1"][idx] = np.maximum(a["t1"][idx], t)
        wt = 1 / e2 ** 2; a["swt"][idx] += wt
        a["r50"][idx] += wt * np.nan_to_num(g.fluxfrac_radius_50.to_numpy("f8")[j]); a["fw"][idx] += wt * np.nan_to_num(g.fwhm.to_numpy("f8")[j])
        a["ext"][idx] += wt * np.nan_to_num(g.is_extended.to_numpy("f8")[j]); a["psf"][idx] += wt * np.nan_to_num(g.psf_flux.to_numpy("f8")[j])
        a["flag"][idx] |= g.image_flags.to_numpy("i8")[j].astype("i4")
    for f in ORDER:
        a = acc[f]
        if a["ncov"].max() == 0: continue
        with np.errstate(divide="ignore", invalid="ignore"):
            M["ncov_" + f] = a["ncov"]; M["ndet_" + f] = a["ndet"]; M["nsn5_" + f] = a["nsn5"]; M["exp_" + f] = a["expcov"].astype("f4")
            M["f2_" + f] = (a["sf2"] / a["sw2"]).astype("f4"); M["e2_" + f] = (1 / np.sqrt(a["sw2"])).astype("f4")
            M["f4_" + f] = (a["sf4"] / a["sw4"]).astype("f4"); M["e4_" + f] = (1 / np.sqrt(a["sw4"])).astype("f4")
            M["snmax_" + f] = a["snmax"]; M["t0_" + f] = a["t0"]; M["t1_" + f] = a["t1"]; M["tc0_" + f] = a["tc0"]; M["tc1_" + f] = a["tc1"]
            M["r50_" + f] = (a["r50"] / a["swt"]).astype("f4"); M["fwhm_" + f] = (a["fw"] / a["swt"]).astype("f4"); M["ext_" + f] = (a["ext"] / a["swt"]).astype("f4")
            M["psf_" + f] = (a["psf"] / a["swt"]).astype("f4"); M["flag_" + f] = a["flag"]
    out.append(M)
    if ic % 50 == 0: print(ic, len(files), cell, len(M), flush=True)
if out:
    A = pd.concat(out, ignore_index=True); A.to_parquet("work/highz/master/%s_%d.parquet" % (prog, kpart), index=False)
    print("done", prog, kpart, len(A), "master sources in", len(out), "cells", flush=True)
