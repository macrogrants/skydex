import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import numpy as np

EDGES = np.array([0, 1.5, 2.5, 3.5, 5, 7, 10, 14, 20], dtype=float)
NB = len(EDGES) - 1
HALF = 20

def grids():
    yy, xx = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]
    r = np.hypot(xx.astype(float), yy.astype(float))
    b = np.searchsorted(EDGES, r, side="right") - 1
    b = np.where(r < EDGES[-1], b, NB).astype(int)
    quad = ((yy >= 0).astype(int) * 2 + (xx >= 0).astype(int))
    npix = np.bincount(b.ravel(), minlength=NB + 1)[:NB].astype(float)
    r2 = np.zeros(NB)
    for i in range(NB):
        m = b == i
        r2[i] = float(np.mean(r[m] ** 2)) if m.any() else np.nan
    return dict(r=r, bin=b, quad=quad, npix=npix, mean_r2=r2, xx=xx, yy=yy)

G = grids()

def profile_stamp(vals, valid, theta_rot=None):
    """vals: background-subtracted 41x41 stamp; valid: good-pixel mask.
    Returns per-bin masked mean SB, good counts, masked fraction, and
    per-bin quadrant means (aligned and optionally rotated-quadrant)."""
    b = G["bin"].ravel(); q = G["quad"].ravel()
    vf = vals.ravel(); vm = valid.ravel() & (b < NB)
    idx = b[vm]
    sums = np.bincount(idx, weights=vf[vm].astype(float), minlength=NB)
    cnts = np.bincount(idx, minlength=NB).astype(float)
    mean = np.where(cnts > 0, sums / np.maximum(cnts, 1), np.nan)
    tot_pix = np.bincount(b.ravel(), minlength=NB + 1)[:NB].astype(float)
    masked_frac = 1.0 - cnts / np.maximum(tot_pix, 1)
    comb = idx * 4 + q[vm]
    qs = np.bincount(comb, weights=vf[vm].astype(float), minlength=NB * 4)
    qc = np.bincount(comb, minlength=NB * 4).astype(float)
    quad = np.where(qc > 0, qs / np.maximum(qc, 1), np.nan).reshape(NB, 4)
    out = dict(mean=mean, n_good=cnts, masked_frac=masked_frac, quad=quad)
    if theta_rot is not None:
        ct, st = float(np.cos(theta_rot)), float(np.sin(theta_rot))
        dxr = G["xx"].astype(float) * ct - G["yy"].astype(float) * st
        dyr = G["xx"].astype(float) * st + G["yy"].astype(float) * ct
        qr = ((dyr >= 0).astype(int) * 2 + (dxr >= 0).astype(int)).ravel()
        comb2 = idx * 4 + qr[vm]
        qs2 = np.bincount(comb2, weights=vf[vm].astype(float), minlength=NB * 4)
        qc2 = np.bincount(comb2, minlength=NB * 4).astype(float)
        out["quad_rot"] = np.where(qc2 > 0, qs2 / np.maximum(qc2, 1), np.nan).reshape(NB, 4)
    return out

def width_from_stack(norm_sb):
    """norm_sb: normalised stacked bin SB (NB,). Width from bins with outer
    edge <= 10 pix (first 6 bins). Returns W, growth fractions at edges."""
    F = np.nan_to_num(norm_sb, nan=0.0) * G["npix"]
    sel = slice(0, 6)
    denom = float(np.sum(F[sel]))
    if denom <= 0:
        return np.nan, np.full(6, np.nan)
    r2m = float(np.sum(F[sel] * G["mean_r2"][sel]) / denom)
    W = float(np.sqrt(max(r2m, 0.0)))
    tot14 = float(np.sum(F[:7]))
    growth = np.cumsum(F[:6]) / tot14 if tot14 > 0 else np.full(6, np.nan)
    return W, growth
