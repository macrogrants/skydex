#!/usr/bin/env python
"""Step 3b: fill the stars left without program-1006 photometry by 03_colors.py (the 49-dither visit does not
cover the whole 1018 footprint) from the mosaic visit 01002001: detector footprints (F146 s_region, cached by
the earlier agent in work/lmc/ext/p1006_footprints.csv) are chosen greedily by the number of still-uncovered
stars they contain; their catalogues are read in all 8 filters.  Updates work/lmcvar/colors.parquet in place
(only stars with no measurement in a filter are filled; column src_fill marks them)."""
import os, sys, re
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
from matplotlib.path import Path
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
sys.path.insert(0, os.path.join(V.ROOT, "code", "lmc"))
import common as LC
FILTS = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
R_MATCH = 0.12; MAXFP = 45


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


if __name__ == "__main__":
    col = pd.read_parquet(os.path.join(V.W, "colors.parquet"))
    refs = pd.concat([pd.read_parquet(os.path.join(V.LC, f"{d}_d1_ref.parquet"), columns=["sid", "ra", "dec"]).assign(det=d) for d in V.DETS], ignore_index=True)
    assert (refs.det.values == col.det.values).all() and (refs.sid.values == col.sid.values).all()
    need = (col.n_f062.values == 0) | (col.n_f106.values == 0)
    print("stars without F062/F106:", int(need.sum()), "of", len(col))
    FP = pd.read_csv(os.path.join(V.ROOT, "work", "lmc", "ext", "p1006_footprints.csv"), dtype=dict(vis=str, act=str, idx=str, det=str))
    FP = FP[FP.vis == "01002001"].reset_index(drop=True)
    K = pd.read_csv(os.path.join(V.ROOT, "work", "lmc", "ext", "p1006_cat_keys.csv"), dtype=dict(vis=str, exp=str, det=str)); K["idx"] = K.exp.str[11:14]
    cosd = np.cos(np.radians(-69.5)); pts = np.c_[refs.ra.values * cosd, refs.dec.values]
    inside = []
    for _, r in FP.iterrows():
        v = np.array([float(x) for x in re.findall(r"[-+]?\d+\.\d+", str(r.s_region))]).reshape(-1, 2)
        if len(v) < 3: inside.append(np.zeros(len(refs), bool)); continue
        c = v.mean(0); v = c + (v - c) * 0.985            # shrink a little: stay off the detector edge
        inside.append(Path(np.c_[v[:, 0] * cosd, v[:, 1]]).contains_points(pts))
    inside = np.array(inside)
    left = need.copy(); chosen = []
    while len(chosen) < MAXFP:
        cnt = (inside & left[None]).sum(1); k = int(np.argmax(cnt))
        if cnt[k] < 300: break
        chosen.append(k); left &= ~inside[k]
    print(f"chosen {len(chosen)} detector footprints of the mosaic visit; stars still uncovered: {int(left.sum())}")
    jobs = []
    for k in chosen:
        r = FP.iloc[k]
        for f in FILTS:
            kk = K[(K.vis == r.vis) & (K.idx == r.idx) & (K.det == r.det) & (K.filt == f)]
            if len(kk): jobs.append((f, kk.key.iloc[0], int(kk["size"].iloc[0])))
    tree = cKDTree(unit(refs.ra.values, refs.dec.values))
    rad = 2 * np.sin(np.radians(R_MATCH / 3600) / 2); rad1 = 2 * np.sin(np.radians(0.5 / 3600) / 2)

    def one(job):
        f, key, size = job
        try: c, meta, nb = LC.read_remote_parquet_columns(key, size, ["ra", "dec", "psf_flux", "psf_flux_err"])
        except Exception as e: return f, None, repr(e)
        ok = np.isfinite(c["ra"]) & np.isfinite(c["psf_flux"]) & (c["psf_flux"] > 0)
        ra, dec, fl = c["ra"][ok], c["dec"][ok], c["psf_flux"][ok].astype("f8"); sn = fl / np.maximum(c["psf_flux_err"][ok].astype("f8"), 1e-9)
        d, j = tree.query(unit(ra, dec), distance_upper_bound=rad1); g = np.isfinite(d) & (sn > 50)
        if g.sum() < 50: return f, None, f"only {g.sum()} bright matches"
        dra = np.median((ra[g] - refs.ra.values[j[g]]) * cosd); dde = np.median(dec[g] - refs.dec.values[j[g]])
        d, j = tree.query(unit(ra - dra / cosd, dec - dde), distance_upper_bound=rad); g = np.isfinite(d)
        return f, (j[g], fl[g], sn[g]), "ok"

    col["src_fill"] = False; nfail = 0
    with ThreadPoolExecutor(4) as ex:
        for n, (f, res, msg) in enumerate(ex.map(one, jobs)):
            if res is None: nfail += 1; continue
            j, fl, sn = res
            empty = col["n_" + f].values[j] == 0
            jj = j[empty]
            col.loc[col.index[jj], "m_" + f] = (31.4 - 2.5 * np.log10(fl[empty])).astype("f4"); col.loc[col.index[jj], "sn_" + f] = sn[empty].astype("f4")
            col.loc[col.index[jj], "n_" + f] = 1; col.loc[col.index[jj], "src_fill"] = True
            if n % 40 == 0: print(n, "/", len(jobs), flush=True)
    col.to_parquet(os.path.join(V.W, "colors.parquet"))
    print("failed reads:", nfail, "; coverage now:", {f: round(float((col['n_' + f] > 0).mean()), 3) for f in FILTS})
    print(col.groupby("det")[["n_f062", "n_f158"]].agg(lambda v: (v > 0).mean()).round(2).T.to_string())
