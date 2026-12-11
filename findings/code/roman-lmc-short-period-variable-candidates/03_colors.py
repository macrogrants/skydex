#!/usr/bin/env python
"""Step 3: multi-band photometry of every date-B reference star from Roman program 1006 (same field,
eight WFI filters, 2026-11-09/10; NOT simultaneous with the time series).

Three dithers of the 49-point visit 01001001 (idx 001, 025, 049) are read per filter and detector with HTTP
range requests (5 columns of the per-exposure L4 catalogues).  Stars are matched within 0.12 arcsec after
removing the median offset of each catalogue; the per-filter flux is the median of the matched measurements.

Output: work/lmcvar/colors.parquet (det, sid, m_<filt>, n_<filt>), work/lmcvar/colors_log.csv
"""
import os, sys, argparse, re
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
sys.path.insert(0, os.path.join(V.ROOT, "code", "lmc"))
import common as LC          # earlier agent's I/O helper (remote parquet column reader); imported, not modified

FILTS = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
IDX = ["001", "025", "049"]
R_MATCH = 0.12


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--threads", type=int, default=5); a = ap.parse_args()
    K = pd.read_csv(os.path.join(V.ROOT, "work", "lmc", "ext", "p1006_cat_keys.csv"), dtype=dict(vis=str, exp=str, det=str))
    K["idx"] = K.exp.str[11:14]
    K = K[(K.vis == "01001001") & K.idx.isin(IDX)].reset_index(drop=True)
    refs = []
    for det in V.DETS:
        r = pd.read_parquet(os.path.join(V.LC, f"{det}_d1_ref.parquet"), columns=["sid", "ra", "dec"]); r["det"] = det; refs.append(r)
    ref = pd.concat(refs, ignore_index=True)
    xyz = unit(ref.ra.values, ref.dec.values); tree = cKDTree(xyz)
    rad = 2 * np.sin(np.radians(R_MATCH / 3600) / 2); rad1 = 2 * np.sin(np.radians(0.5 / 3600) / 2)
    cosd = np.cos(np.radians(-69.5))

    def one(i):
        k = K.iloc[i]
        try:
            c, meta, nb = LC.read_remote_parquet_columns(k.key, int(k["size"]), ["ra", "dec", "psf_flux", "psf_flux_err", "psf_flags"])
        except Exception as e:
            return i, None, repr(e)
        ok = np.isfinite(c["ra"]) & np.isfinite(c["psf_flux"]) & (c["psf_flux"] > 0)
        ra, dec, fl = c["ra"][ok], c["dec"][ok], c["psf_flux"][ok].astype("f8")
        sn = fl / np.maximum(c["psf_flux_err"][ok].astype("f8"), 1e-9)
        # median offset from bright isolated matches, then tight match
        d, j = tree.query(unit(ra, dec), distance_upper_bound=rad1)
        g = np.isfinite(d) & (sn > 50)
        if g.sum() < 50: return i, None, f"only {g.sum()} bright matches"
        dra = np.median((ra[g] - ref.ra.values[j[g]]) * cosd); dde = np.median(dec[g] - ref.dec.values[j[g]])
        d, j = tree.query(unit(ra - dra / cosd, dec - dde), distance_upper_bound=rad)
        g = np.isfinite(d)
        et = meta.get("roman.meta.exposure.exposure_time", meta.get("roman.meta.exposure.effective_exposure_time", ""))
        return i, (j[g], fl[g].astype("f4"), sn[g].astype("f4")), f"ok n={g.sum()} off=({dra * 3600:+.3f},{dde * 3600:+.3f}) exptime={et} start={meta.get('roman.meta.exposure.start_time', '')}"

    n = len(ref)
    acc = {f: [np.full(n, np.nan, "f4") for _ in IDX] for f in FILTS}
    accsn = {f: [np.full(n, np.nan, "f4") for _ in IDX] for f in FILTS}
    logrows = []
    with ThreadPoolExecutor(a.threads) as ex:
        for i, res, msg in ex.map(one, range(len(K))):
            k = K.iloc[i]; logrows.append(dict(filt=k.filt, det=k.det, idx=k.idx, msg=msg))
            if res is None: print("FAILED", k.key, msg, flush=True); continue
            j, fl, sn = res; s = IDX.index(k.idx)
            # a star can be in two detectors' catalogues of one pointing only at edges; keep the higher S/N
            cur = accsn[k.filt][s][j]; up = ~(cur >= sn)
            acc[k.filt][s][j[up]] = fl[up]; accsn[k.filt][s][j[up]] = sn[up]
            if len(logrows) % 50 == 0: print(len(logrows), "/", len(K), k.filt, k.det, k.idx, msg, flush=True)
    out = ref[["det", "sid"]].copy()
    for f in FILTS:
        A = np.vstack(acc[f]); S = np.vstack(accsn[f])
        with np.errstate(all="ignore"):
            out["m_" + f] = (31.4 - 2.5 * np.log10(np.nanmedian(A, axis=0))).astype("f4")
            out["sn_" + f] = np.nanmedian(S, axis=0).astype("f4")
            out["sd_" + f] = (np.nanmax(A, axis=0) / np.nanmin(A, axis=0)).astype("f4")
        out["n_" + f] = np.isfinite(A).sum(0).astype("i1")
    out.to_parquet(os.path.join(V.W, "colors.parquet"))
    pd.DataFrame(logrows).to_csv(os.path.join(V.W, "colors_log.csv"), index=False)
    print(out.describe().T.to_string())
