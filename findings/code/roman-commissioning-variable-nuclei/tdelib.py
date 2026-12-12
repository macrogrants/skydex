"""Shared library of the nuclear-transient (tidal disruption event) search, code/tde.
Run everything from the project root.  Thread limits are set here, before numpy is imported.

Geometry: every field has one tangent plane (RA0, DEC0); xi east, eta north, arcsec.
Per detector-exposure the sky -> pixel mapping is a 4th-order polynomial fitted to that detector-exposure's own L4 catalogue rows
(ra_psf, dec_psf -> x_psf, y_psf; i.e. a smooth copy of the pipeline WCS), followed by a 6-parameter linear correction that maps the
field-mean positions of compact sources (reference filter, all dates) onto this detector-exposure (removes exposure-to-exposure
pointing errors of the pipeline WCS).
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code/transients2")
import t2lib as T
_catdir_shared = T.catdir
def _catdir(prog):      # own copies first (work/tde/cat/<prog>, made by 00b_fetch_cat.py or copied from the shared cache), then the shared cache
    a = "work/tde/cat/%s" % prog
    return a if os.path.exists(a + "/footprints.csv") else _catdir_shared(prog)
T.catdir = _catdir
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ARC = 3600.0; PIX = 0.11; HALF = 13; NS = 2 * HALF + 1
WORK = "work/tde"
# field definitions: programs, optional box on exposure centres, reference filter (sample + astrometric frame), search filters,
# sample limit (median 0.4-arcsec-aperture AB in the reference filter)
FIELDS = {
    "cosmos1049": dict(progs=["1049"], box=None, ref="f158", filts=["f062", "f158"], maglim=24.0),
    "hltds1062": dict(progs=["1062"], box=None, ref="f129", filts=["f062", "f129"], maglim=24.5),
    "c1020": dict(progs=["1020"], box=None, ref="f129", filts=["f062", "f129"], maglim=24.5),
    "pfac1084": dict(progs=["1084", "1088", "1033"], box=(258.0, 271.0, 72.0, 74.3), ref="f129", filts=["f087", "f129"], maglim=24.5),
    "gap1089": dict(progs=["1089"], box=(45.0, 65.0, -55.0, -40.0), ref="f129", filts=["f062", "f129"], maglim=23.5),
    "std1009": dict(progs=["1009", "1093"], box=(250.0, 260.0, 31.0, 38.0), ref="f158", filts=["f087", "f158"], maglim=22.5),
    "nep1042": dict(progs=["1042", "1096", "1012", "1015", "1033", "1034"], box=(262.0, 272.5, 63.5, 66.8), ref="f146", filts=["f062", "f146"], maglim=23.5),
}
# dq bit -> uint8 summary
FLAGBITS = {1: 1, 2: 2, 11: 4, 12: 8, 30: 16, 4: 32, 13: 64, 0: 128, 10: 128}
F_SAT, F_JUMP, F_HOT, F_WARM, F_OBP, F_GW, F_LOWQE, F_DNU = 1, 2, 4, 8, 16, 32, 64, 128
BAD = F_SAT | F_HOT | F_DNU                    # pixels never used
SUSPECT = F_WARM | F_OBP | F_LOWQE             # pixels that make a measurement "not clean"

def abmag(f):
    with np.errstate(invalid="ignore", divide="ignore"): return 31.4 - 2.5 * np.log10(f)

def field_dir(field):
    d = "%s/%s" % (WORK, field); os.makedirs(d, exist_ok=True); return d

def exposures(field):
    F = FIELDS[field]; E, FP = T.load_exposures(F["progs"], F.get("box"))
    return E, FP

def field_centre(E):
    return float(np.degrees(np.arctan2(np.sin(np.radians(E.cra)).mean(), np.cos(np.radians(E.cra)).mean())) % 360), float(E.cdec.mean())

# minimum column set present in every local catalogue copy (some copies made by other searches keep fewer columns)
CATCOLS = ["x_psf", "y_psf", "ra", "dec", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux",
           "aper04_flux_err", "aper08_flux", "kron_flux", "is_extended", "fwhm", "sharpness", "image_flags", "psf_flags", "nn_distance", "segment_area", "det"]
def read_cat(prog, exp, filt, cols=CATCOLS):
    f = "%s/%s_%s.parquet" % (T.catdir(prog), exp, filt)
    if not os.path.exists(f): return None
    return pd.read_parquet(f, columns=cols)

def associate(xi, eta, link):
    """friends-of-friends labels for points within `link` arcsec"""
    pr = cKDTree(np.c_[xi, eta]).query_pairs(link, output_type="ndarray")
    n = len(xi)
    return connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(n, n)), directed=False)[1]

# ---------------- polynomial sky -> pixel
ORDER = 4
POW = [(i, j) for i in range(ORDER + 1) for j in range(ORDER + 1 - i)]
def _basis(u, v): return np.stack([u ** i * v ** j for i, j in POW], axis=-1)
def fit_poly(xi, eta, x, y):
    c = np.array([np.median(xi), np.median(eta)]); A = _basis((xi - c[0]) / 250.0, (eta - c[1]) / 250.0)
    keep = np.ones(len(xi), bool)
    for _ in range(3):
        cx = np.linalg.lstsq(A[keep], x[keep], rcond=None)[0]; cy = np.linalg.lstsq(A[keep], y[keep], rcond=None)[0]
        r = np.hypot(A @ cx - x, A @ cy - y); s = 1.4826 * np.median(r[keep]) + 1e-6; keep = r < max(5 * s, 0.05)
    return np.r_[c, cx, cy], float(np.sqrt(np.mean(r[keep] ** 2))), int(keep.sum())
def poly_eval(co, xi, eta):
    A = _basis((np.asarray(xi, float) - co[0]) / 250.0, (np.asarray(eta, float) - co[1]) / 250.0); n = len(POW)
    return A @ co[2:2 + n], A @ co[2 + n:2 + 2 * n]
def fit_linear(x0, y0, x1, y1):
    """robust 6-parameter map (x0,y0) -> (x1,y1) about the detector centre; returns coefficients, rms (px), n"""
    A = np.c_[np.ones(len(x0)), (x0 - 2044) / 2044.0, (y0 - 2044) / 2044.0]; keep = np.ones(len(x0), bool)
    for _ in range(4):
        if keep.sum() < 6: return None, np.nan, int(keep.sum())
        cx = np.linalg.lstsq(A[keep], (x1 - x0)[keep], rcond=None)[0]; cy = np.linalg.lstsq(A[keep], (y1 - y0)[keep], rcond=None)[0]
        r = np.hypot(A @ cx - (x1 - x0), A @ cy - (y1 - y0)); s = 1.4826 * np.median(r[keep]) + 1e-6; keep = r < max(3.5 * s, 0.02)
    return np.r_[cx, cy], float(np.sqrt(np.mean(r[keep] ** 2))), int(keep.sum())
def linear_apply(co, x0, y0):
    if co is None: return x0, y0
    A = np.c_[np.ones(len(x0)), (x0 - 2044) / 2044.0, (y0 - 2044) / 2044.0]
    return x0 + A @ co[:3], y0 + A @ co[3:]

# ---------------- apertures on stamps
_SUB = (np.arange(5) + 0.5) / 5 - 0.5
_YY, _XX = np.mgrid[0:NS, 0:NS]
def ap_weights(x, y, r):
    """fractional-pixel weights (5x5 sub-sampling) of a circular aperture of radius r px centred at stamp coords (x, y)"""
    w = np.zeros((NS, NS))
    for dy in _SUB:
        for dx in _SUB: w += ((_XX + dx - x) ** 2 + (_YY + dy - y) ** 2) <= r * r
    return w / 25.0
RING_IN, RING_OUT = 1.0 / PIX, 1.4 / PIX
def ring_mask(x, y):
    r = np.hypot(_XX - x, _YY - y); return (r >= RING_IN) & (r <= RING_OUT)
def clipped(v, nit=3, k=3.0):
    v = v[np.isfinite(v)]
    for _ in range(nit):
        if len(v) < 8: break
        m = np.median(v); s = 1.4826 * np.median(np.abs(v - m)); v = v[np.abs(v - m) <= k * s + 1e-12]
    if len(v) == 0: return np.nan, np.nan
    return float(np.median(v)), float(1.4826 * np.median(np.abs(v - np.median(v))))
def mad(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) else np.nan

# ---- position-dependent zero points (04_diff.py, version 3): quadratic surface per detector-exposure
ZPN = 6
def zp_basis(x, y):
    u = np.asarray(x, float) / 2044.0 - 1.0; v = np.asarray(y, float) / 2044.0 - 1.0
    return np.c_[np.ones_like(u), u, v, u * u, u * v, v * v]
def zp_eval(P, Z, rad="03"):
    """zero point of every row of P (columns de, filt, x, y) from the coefficient table Z (columns de, filt, zp<rad>_c0..c5)"""
    cols = ["zp%s_c%d" % (rad, k) for k in range(ZPN)]; m = P[["de", "filt"]].merge(Z[["de", "filt"] + cols], on=["de", "filt"], how="left")
    c = m[cols].values; c[~np.isfinite(c[:, 0])] = [1, 0, 0, 0, 0, 0]
    return (zp_basis(P.x.values, P.y.values) * c).sum(axis=1)
