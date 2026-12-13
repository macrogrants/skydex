import glob
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

COLS = ["ra", "dec", "semimajor", "semiminor", "fwhm", "ellipticity", "nn_distance",
        "sharpness", "fluxfrac_radius_50", "is_extended", "filt"]

def morph_files(prog):
    f1 = sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    if f1:
        return f1
    return sorted(glob.glob(f"work/muse_clusters/catraw/{prog}/*.parquet"))

def load_morph_dedup(prog):
    parts = []
    for f in morph_files(prog):
        try:
            d = pd.read_parquet(f, columns=COLS)
        except Exception:
            continue
        d["filt"] = d["filt"].astype(str).str.lower()
        d = d[d.filt == "f158"]
        if len(d):
            parts.append(d)
    M = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLS)
    if not len(M):
        return M
    key = (np.round(M.ra.values * 7200).astype(np.int64) * 1000003 +
           np.round(M.dec.values * 7200).astype(np.int64))
    return M.assign(k=key).drop_duplicates("k").reset_index(drop=True)

def primary_tier(C1, prog):
    C1 = np.asarray(C1, float)
    if prog == "1084":
        lo, hi = 0.25, 0.60
    else:
        lo, hi = 0.7, 1.8
    t = np.where(C1 < lo, "blue", np.where(C1 <= hi, "mid", "red"))
    return t

def xy_deg(ra, dec, dec0_rad):
    return np.column_stack([np.asarray(ra) * np.cos(dec0_rad), np.asarray(dec)])

def tangent_arcsec(ra, dec, ra0, dec0):
    return ((np.asarray(ra) - ra0) * np.cos(np.radians(dec0)) * 3600.0,
            (np.asarray(dec) - dec0) * 3600.0)
