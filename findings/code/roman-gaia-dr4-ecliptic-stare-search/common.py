import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

def tan_xy(ra, dec, ra0, dec0):
    """Tangent-plane offsets in arcsec (small-field approx, ra wraps handled)."""
    dra = (np.asarray(ra, float) - ra0 + 180.0) % 360.0 - 180.0
    xi = dra * np.cos(np.radians(dec0)) * 3600.0
    eta = (np.asarray(dec, float) - dec0) * 3600.0
    return xi, eta

def propagate(df, epoch_year, ref_col="ref_epoch"):
    """Propagate gaia ra/dec (deg) to epoch_year using pmra/pmdec (mas/yr). Returns ra2, dec2 arrays."""
    ra = df["ra"].values.astype(float); dec = df["dec"].values.astype(float)
    ref = df[ref_col].values.astype(float) if ref_col in df else np.full(len(df), np.nan)
    dt = epoch_year - ref
    pmra = df["pmra"].values.astype(float) if "pmra" in df else np.zeros(len(df))
    pmdec = df["pmdec"].values.astype(float) if "pmdec" in df else np.zeros(len(df))
    pmra = np.where(np.isfinite(pmra), pmra, 0.0); pmdec = np.where(np.isfinite(pmdec), pmdec, 0.0)
    dt = np.where(np.isfinite(dt), dt, 0.0)
    ra2 = ra + (pmra * dt / 3.6e6) / np.cos(np.radians(dec))
    dec2 = dec + pmdec * dt / 3.6e6
    return ra2, dec2

def match_nearest(gra, gdec, rra, rdec, ra0, dec0, radius_arcsec):
    """Nearest-neighbour match in tangent plane. Returns (gidx_matches, ridx_matches, sep_arcsec)."""
    gx, gy = tan_xy(gra, gdec, ra0, dec0)
    rx, ry = tan_xy(rra, rdec, ra0, dec0)
    tree = cKDTree(np.c_[rx, ry])
    dist, idx = tree.query(np.c_[gx, gy], k=1, workers=1)
    m = np.isfinite(dist) & (dist <= radius_arcsec)
    return np.where(m)[0], idx[m].astype(int), dist[m]

def pmtot_sn(df):
    pmra = df["pmra"].values.astype(float); pmdec = df["pmdec"].values.astype(float)
    era = df["pmra_error"].values.astype(float); edec = df["pmdec_error"].values.astype(float)
    tot = np.sqrt(np.nansum(np.c_[pmra, pmdec] ** 2, axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        sig = np.sqrt((pmra * era) ** 2 + (pmdec * edec) ** 2) / tot
        sn = tot / sig
    sn = np.where(tot > 0, sn, 0.0)
    return tot, sn
