#!/usr/bin/env python
"""Step 2b: multi-band photometry of the M13 field from the per-visit sky-cell coadd catalogues (L4)
of program 1055: date 0 (2026-10-02) F213, F087, F146, F158; date 1 (2026-11-04/05) F213, F062, F106,
F129, F184, F146, F087 (no F158 coadd exists for date 1).  Each visit is a 4-point BOXGAP mosaic of
12-16 exposures of 66 s.

For every visit all sky-cell catalogues are downloaded (deleted after reading), reduced to a few
columns, de-duplicated across overlapping cells (0.08 arcsec) and written to
work/m13/colors/{visit}_{filt}.parquet.   02b_coadd_colors.py [--threads 6]
"""
import os, sys, io, argparse
import numpy as np, pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from scipy.spatial import cKDTree

VISITS = {"v01001001001001": "f213", "v01001001002001": "f087", "v01001001003001": "f146", "v01001001014001": "f158",
          "v02001001001001": "f213", "v02001001002001": "f062", "v02001001003001": "f106", "v02001001004001": "f129",
          "v02001001006001": "f184", "v02001001007001": "f146", "v02001001016001": "f087"}
COLS = ["ra", "dec", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux", "kron_flux", "is_extended", "sharpness",
        "fwhm", "image_flags", "psf_flags", "nn_distance"]
OUT = os.path.join(WORK, "colors")


def one(key):
    for a in range(5):
        try:
            r = session().get(BUCKET + key, timeout=120); r.raise_for_status()
            t = pq.read_table(io.BytesIO(r.content), columns=COLS).to_pandas()
            t["cell"] = key.split("_")[-3]
            return t
        except Exception as e:      # noqa
            last = e
    print("FAILED", key, last, flush=True); return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--threads", type=int, default=6); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    keys = {v: [] for v in VISITS}
    for line in open(os.path.join(INDEX, "keys.tsv")):
        if line.startswith(PROG + "L4/r01055_p_v") and "_cat.parquet" in line:
            k = line.split("\t")[0]; v = k.split("_p_")[1].split("_")[0]
            if v in keys and k.endswith(f"_{VISITS[v]}_cat.parquet"): keys[v].append(k)
    for v, filt in VISITS.items():
        out = os.path.join(OUT, f"{v}_{filt}.parquet")
        if os.path.exists(out): continue
        with ThreadPoolExecutor(a.threads) as ex: parts = [p for p in ex.map(one, keys[v]) if p is not None]
        t = pd.concat(parts, ignore_index=True)
        t = t[np.isfinite(t.ra) & np.isfinite(t.dec) & np.isfinite(t.psf_flux)].reset_index(drop=True)
        # de-duplicate across overlapping cells: keep the first of any pair closer than 0.08 arcsec
        c = np.cos(np.radians(M13_DEC))
        xy = np.c_[(t.ra.values - M13_RA) * c * 3600, (t.dec.values - M13_DEC) * 3600]
        pairs = cKDTree(xy).query_pairs(0.08, output_type="ndarray")
        drop = np.zeros(len(t), bool)
        if len(pairs): drop[pairs[:, 1][t.cell.values[pairs[:, 0]] != t.cell.values[pairs[:, 1]]]] = True
        t = t[~drop].reset_index(drop=True)
        t.to_parquet(out)
        print(f"{v} {filt}: {len(keys[v])} cells ({len(parts)} read), {len(t)} sources after removing {int(drop.sum())} duplicates", flush=True)
