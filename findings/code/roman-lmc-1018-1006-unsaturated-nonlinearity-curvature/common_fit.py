import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Shared clipped-OLS slope + bin helpers (frozen RULES 2026-12-14)."""
import numpy as np

def clipped_slope(x, y, iters=3):
    """Fit y = alpha - k*x by iterative 3-sigma-clipped OLS. Returns k, se_k, n_used, alpha."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    keep = np.isfinite(x) & np.isfinite(y)
    coef = np.array([np.median(y[keep]), 0.0])
    for _ in range(iters):
        X = np.column_stack([np.ones(keep.sum()), -x[keep]])
        coef, *_ = np.linalg.lstsq(X, y[keep], rcond=None)
        r = y - (coef[0] - coef[1] * x)
        med = np.median(r[keep]); mad = np.median(np.abs(r[keep] - med))
        sig = 1.4826 * mad if mad > 0 else np.std(r[keep])
        new = np.isfinite(y) & (np.abs(r - med) <= 3 * sig)
        if new.sum() < 10: break
        keep = new
    X = np.column_stack([np.ones(keep.sum()), -x[keep]])
    coef, *_ = np.linalg.lstsq(X, y[keep], rcond=None)
    resid = y[keep] - X @ coef
    dof = max(int(keep.sum()) - 2, 1)
    s2 = float(resid @ resid) / dof
    try:
        cov = s2 * np.linalg.inv(X.T @ X); se = float(np.sqrt(max(cov[1, 1], 0.0)))
    except np.linalg.LinAlgError:
        se = float("nan")
    return float(coef[1]), se, int(keep.sum()), float(coef[0])

def clipped_slope_strata(x, y, strata):
    """y = alpha_stratum - k*x, clipped OLS with stratum dummies. Returns k, se, n_used."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    cats = pd_unique(strata)
    S = np.column_stack([(strata == c).astype(float) for c in cats] + [-x])
    keep = np.isfinite(x) & np.isfinite(y)
    coef = None
    for _ in range(3):
        coef, *_ = np.linalg.lstsq(S[keep], y[keep], rcond=None)
        r = y - S @ coef
        med = np.median(r[keep]); mad = np.median(np.abs(r[keep] - med))
        sig = 1.4826 * mad if mad > 0 else np.std(r[keep])
        new = np.isfinite(y) & (np.abs(r - med) <= 3 * sig)
        if new.sum() < 10: break
        keep = new
    coef, *_ = np.linalg.lstsq(S[keep], y[keep], rcond=None)
    resid = y[keep] - S[keep] @ coef
    dof = max(int(keep.sum()) - S.shape[1], 1)
    s2 = float(resid @ resid) / dof
    try:
        cov = s2 * np.linalg.inv(S[keep].T @ S[keep]); se = float(np.sqrt(max(cov[-1, -1], 0.0)))
    except np.linalg.LinAlgError:
        se = float("nan")
    return float(coef[-1]), se, int(keep.sum())

def pd_unique(a):
    a = np.asarray(a)
    return list(dict.fromkeys(a.tolist()))

def bin_medians(df, group_cols, edges=(15, 16, 17, 18, 19, 20, 21, 22), ref=(19, 20)):
    """dlogR per group x predicted-mag bin, differential to ref bin within group."""
    out = []
    for keys, g in df.groupby(group_cols, sort=True):
        if not isinstance(keys, tuple): keys = (keys,)
        refm = g["mag_pred"].between(ref[0], ref[1])
        refmed = float(g.loc[refm, "logR"].median()) if refm.sum() else np.nan
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = g["mag_pred"].between(lo, hi, inclusive="left")
            vals = g.loc[m, "logR"].to_numpy(float)
            n = int(len(vals))
            if n:
                med = float(np.median(vals))
                mad = float(np.median(np.abs(vals - med)))
                sig = float(1.4826 * mad / np.sqrt(n))
            else:
                med = sig = np.nan
            row = {c: k for c, k in zip(group_cols, keys)}
            row.update({"bin_lo": lo, "bin_hi": hi, "bin_ctr": 0.5 * (lo + hi), "n": n,
                        "median_logR": med, "sigma_median": sig,
                        "dlogR": (med - refmed) if (n and np.isfinite(refmed)) else np.nan,
                        "ref_n": int(refm.sum())})
            out.append(row)
    return out
