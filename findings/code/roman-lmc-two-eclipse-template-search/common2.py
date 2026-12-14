import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Shared loaders for muse_lmcebls (read-only sibling caches on kurn)."""
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S1 = os.path.join(ROOT, "work", "lmcvar", "s1")
LC = os.path.join(ROOT, "work", "lmc", "lc")
W = os.path.join(ROOT, "work", "muse_lmcebls")
DETS = [f"wfi{i:02d}" for i in range(1, 19)]

def load_stars(det, date=1):
    return pd.read_parquet(os.path.join(S1, f"{det}_d{date}_stars.parquet"))

def load_meta(det, date=1):
    z = np.load(os.path.join(S1, f"{det}_d{date}_meta.npz"))
    return z["mjd"], z["good"]

def load_r(det, date=1):
    return np.load(os.path.join(S1, f"{det}_d{date}_r.npy"), mmap_mode="r")

def to_mag(r):
    ratio = 1.0 + np.asarray(r, dtype=np.float64)
    y = np.where(np.isfinite(ratio) & (ratio > 0), -2.5 * np.log10(np.maximum(ratio, 1e-12)), np.nan)
    return y

def sigma_y(sig):
    s = np.where(np.isfinite(sig) & (sig > 0), sig, np.nan)
    return np.sqrt((1.0857 * s) ** 2 + 0.01 ** 2)

def ap_common_mode(det):
    """Per-exposure median fractional aperture residual (ap02/med-1) over
    searched date-B stars; cached npz. Returns cm_frac (648,)."""
    cache = os.path.join(W, f"apcm_{det}.npz")
    if os.path.exists(cache):
        return np.load(cache)["cm"]
    st = load_stars(det, 1)
    idx = np.where(st.searched.values)[0]
    ap = np.load(os.path.join(LC, f"{det}_d1_ap02.npy"), mmap_mode="r")
    fr = np.empty((len(idx), ap.shape[1]), dtype=np.float32)
    for a in range(0, len(idx), 8000):
        blk = np.asarray(ap[idx[a:a + 8000]], dtype=np.float64)
        med = np.nanmedian(np.where(blk > 0, blk, np.nan), axis=1, keepdims=True)
        fr[a:a + len(blk)] = np.where(np.isfinite(blk) & (blk > 0) & np.isfinite(med) & (med > 0), blk / np.where(med > 0, med, 1.0) - 1.0, np.nan)
    cm = np.nanmedian(fr, axis=0)
    np.savez(cache, cm=cm.astype(np.float64))
    return cm

def ap_row_mag(det, sid):
    """Aperture mag series y_a for one star (row index = sid in lc ref)."""
    ap = np.load(os.path.join(LC, f"{det}_d1_ap02.npy"), mmap_mode="r")
    row = np.asarray(ap[int(sid)], dtype=np.float64)
    med = np.nanmedian(np.where(row > 0, row, np.nan))
    if not np.isfinite(med) or med <= 0:
        return np.full(len(row), np.nan), np.full(len(row), np.nan)
    cm = ap_common_mode(det)
    ratio = np.where(np.isfinite(row) & (row > 0), row / med, np.nan)
    ya = -2.5 * np.log10(np.maximum(ratio, 1e-12)) - (-2.5 * np.log10(1.0 + np.minimum(cm, 0.99)))
    ya = np.where(np.isfinite(ratio) & (ratio > 0), ya, np.nan)
    mad = 1.4826 * np.nanmedian(np.abs(ya - np.nanmedian(ya)))
    sig = max(float(mad) if np.isfinite(mad) else np.nan, 0.01)
    mjd, good = load_meta(det, 1)
    ya = np.where(good, ya, np.nan)
    return ya, np.full(len(row), 1.0 / sig ** 2)
