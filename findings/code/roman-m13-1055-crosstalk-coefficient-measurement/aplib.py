"""Aperture photometry copied (estimator identical) from the frozen program-1055
persistence measurement (code/muse_m13persistence/03_measure.py, read-only):
r=1.818 px primary aperture, clipped-mean 10-16 px annulus sky excluding
catalogue-source pixels, MAD error. Local offset grids are cached for speed;
the arithmetic is unchanged."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import numpy as np

_YY, _XX = np.mgrid[-16:17, -16:17]
_RR_INT = np.hypot(_XX, _YY)
_ANN = (_RR_INT >= 10) & (_RR_INT < 16)

def measure(data, dq, x, y, njy, cat_tree):
    H, Wd = data.shape
    if not (16 < x < Wd - 17 and 16 < y < H - 17):
        return dict(flux02=np.nan, err02=np.nan, flux04=np.nan, err04=np.nan, ndq=-1, edge=1, sky=np.nan, nsig_pix=np.nan, npix02=0, npix04=0)
    ix, iy = int(round(x)), int(round(y))
    sub = data[iy - 16:iy + 17, ix - 16:ix + 17]
    ann = _ANN.copy()
    excl = np.zeros(ann.shape, bool)
    if cat_tree is not None and len(cat_tree.data):
        near = cat_tree.query_ball_point([x, y], 19.0)
        xs = _XX + ix; ys = _YY + iy
        for j in near:
            cx, cy = cat_tree.data[j]
            excl |= np.hypot(xs - cx, ys - cy) < 3.0
    vals = sub[ann & ~excl].astype(float); vals = vals[np.isfinite(vals)]
    if len(vals) < 50:
        return dict(flux02=np.nan, err02=np.nan, flux04=np.nan, err04=np.nan, ndq=-1, edge=0, sky=np.nan, nsig_pix=np.nan, npix02=0, npix04=0)
    med = np.median(vals)
    for _ in range(2):
        mad = np.median(np.abs(vals - med)); keep = np.abs(vals - med) < 3 * max(1.4826 * mad, 1e-9); vals = vals[keep]; med = np.median(vals)
    sig = 1.4826 * np.median(np.abs(vals - med))
    sky = float(np.mean(vals)); nann = len(vals)
    xs = _XX + ix; ys = _YY + iy
    out = {}
    for lab, r in (("02", 1.818), ("04", 3.636)):
        m = np.hypot(xs - x, ys - y) <= r
        s = np.nansum((sub[m] - sky))
        npix = int(m.sum()); err = sig * np.sqrt(npix + npix * npix / max(nann, 1))
        out["flux" + lab] = float(s * njy); out["err" + lab] = float(err * njy); out["npix" + lab] = npix
    m2 = np.hypot(xs - x, ys - y) <= 1.818
    out["ndq"] = int((dq[iy - 16:iy + 17, ix - 16:ix + 17][m2] != 0).sum())
    out["edge"] = 0; out["sky"] = sky * njy; out["nsig_pix"] = float(sig * njy)
    return out
