"""Fixed-angle harmonic fitting and differential flux correction."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np

MIN_GROUP_VALID = 3
MIN_OTHER_STARS = 20
MAX_COND = 1e7


@dataclass(frozen=True)
class _SvdFit:
    U_r: np.ndarray
    sv_r: np.ndarray
    Vt_r: np.ndarray
    rank: int
    cond: float
    degenerate: bool
    beta: np.ndarray
    rss: float
    df: int


def _validate_group(group, n: int) -> np.ndarray:
    group_arr = np.asarray(group)
    if group_arr.ndim != 1 or group_arr.shape[0] != n:
        raise ValueError(f"group must be 1D of length {n}, got shape {group_arr.shape}")
    if not np.issubdtype(group_arr.dtype, np.integer):
        raise ValueError(f"group must have integer dtype, got {group_arr.dtype}")
    return group_arr


def _svd_rank(X: np.ndarray) -> int:
    m_rows, m_cols = X.shape
    if m_rows == 0 or m_cols == 0:
        return 0
    sv = np.linalg.svd(X, compute_uv=False)
    if sv.size == 0 or sv[0] == 0.0 or not np.isfinite(sv[0]):
        return 0
    tol = max(m_rows, m_cols) * np.finfo(float).eps * sv[0]
    return int(np.sum(sv > tol))


def _svd_fit(X: np.ndarray, y: np.ndarray) -> _SvdFit:
    m_rows, m_cols = X.shape
    if m_rows == 0 or m_cols == 0:
        return _SvdFit(
            U_r=np.empty((m_rows, 0), dtype=float),
            sv_r=np.empty(0, dtype=float),
            Vt_r=np.empty((0, m_cols), dtype=float),
            rank=0,
            cond=np.inf,
            degenerate=True,
            beta=np.full(m_cols, np.nan, dtype=float),
            rss=float(np.dot(y, y)),
            df=m_rows,
        )

    U, sv, Vt = np.linalg.svd(X, full_matrices=False)
    if sv.size == 0 or sv[0] == 0.0 or not np.isfinite(sv[0]):
        return _SvdFit(
            U_r=np.empty((m_rows, 0), dtype=float),
            sv_r=np.empty(0, dtype=float),
            Vt_r=np.empty((0, m_cols), dtype=float),
            rank=0,
            cond=np.inf,
            degenerate=True,
            beta=np.full(m_cols, np.nan, dtype=float),
            rss=float(np.dot(y, y)),
            df=m_rows,
        )

    tol = max(m_rows, m_cols) * np.finfo(float).eps * sv[0]
    rank = int(np.sum(sv > tol))
    if rank == 0:
        return _SvdFit(
            U_r=np.empty((m_rows, 0), dtype=float),
            sv_r=np.empty(0, dtype=float),
            Vt_r=np.empty((0, m_cols), dtype=float),
            rank=0,
            cond=np.inf,
            degenerate=True,
            beta=np.full(m_cols, np.nan, dtype=float),
            rss=float(np.dot(y, y)),
            df=m_rows,
        )

    cond = float(sv[0] / sv[rank - 1])
    degenerate = (not np.isfinite(cond)) or (cond > MAX_COND)
    U_r = U[:, :rank]
    sv_r = sv[:rank]
    Vt_r = Vt[:rank, :]
    alpha = U_r.T @ y
    resid = y - U_r @ alpha
    rss = float(np.dot(resid, resid))
    beta = Vt_r.T @ (alpha / sv_r)
    return _SvdFit(
        U_r=U_r,
        sv_r=sv_r,
        Vt_r=Vt_r,
        rank=rank,
        cond=cond,
        degenerate=degenerate,
        beta=beta,
        rss=rss,
        df=m_rows - rank,
    )


def correct(flux, group) -> np.ndarray:
    """Normalize per-group fractional flux and subtract leave-one-out peer median.

    Parameters
    ----------
    flux : array_like, shape (n, m)
        Positive raw flux values; non-finite or non-positive values are invalid.
    group : array_like, shape (n,)
        1D integer codes identifying filter/detector groups.

    Returns
    -------
    np.ndarray, shape (n, m)
        Differential fractional flux with invalid entries set to NaN.
    """
    flux_arr = np.asarray(flux, dtype=float)
    if flux_arr.ndim != 2:
        raise ValueError(f"flux must be 2D (n, m), got shape {flux_arr.shape}")
    n, m = flux_arr.shape
    group_arr = _validate_group(group, n)

    if n == 0 or m == 0:
        return np.full((n, m), np.nan, dtype=float)

    valid = np.isfinite(flux_arr) & (flux_arr > 0.0)
    frac = np.full((n, m), np.nan, dtype=float)

    for g in np.unique(group_arr):
        rows = np.flatnonzero(group_arr == g)
        sub_valid = valid[rows]
        counts = np.sum(sub_valid, axis=0)
        keep_cols = counts >= MIN_GROUP_VALID
        if not np.any(keep_cols):
            continue
        sub = np.where(sub_valid[:, keep_cols], flux_arr[np.ix_(rows, keep_cols)], np.nan)
        med = np.nanmedian(sub, axis=0)
        frac[np.ix_(rows, keep_cols)] = sub / med - 1.0

    out = np.full((n, m), np.nan, dtype=float)
    min_finite_row = MIN_OTHER_STARS + 1

    for i in range(n):
        row = frac[i]
        fin_idx = np.flatnonzero(np.isfinite(row))
        k = fin_idx.size
        if k < min_finite_row:
            continue
        vals = row[fin_idx]
        order = np.argsort(vals, kind="mergesort")
        s = vals[order]
        rem = k - 1
        h = rem // 2
        loo = np.empty(k, dtype=float)
        if rem % 2 == 1:
            loo[: h + 1] = s[h + 1]
            loo[h + 1 :] = s[h]
        else:
            loo[:h] = 0.5 * (s[h] + s[h + 1])
            loo[h] = 0.5 * (s[h - 1] + s[h + 1])
            loo[h + 1 :] = 0.5 * (s[h - 1] + s[h])
        out[i, fin_idx[order]] = s - loo

    return out


def _nan_result(n_used: int) -> dict[str, int | float]:
    return {
        "n": int(n_used),
        "signed": np.nan,
        "se": np.nan,
        "phase": np.nan,
        "F": np.nan,
        "energy": np.nan,
    }


def fixed(y, group, angle, extra=None) -> dict[str, int | float]:
    """Fit fixed-angle cosine and joint cosine/sine models over group/extra nuisance.

    Parameters
    ----------
    y : array_like, shape (n,)
        Corrected single-star fractional brightness series.
    group : array_like, shape (n,)
        1D integer codes identifying filter/detector groups.
    angle : array_like, shape (n,)
        Phase angles in radians centered on the predicted cosine peak.
    extra : array_like, shape (n, k), optional
        Additional nuisance regressors.

    Returns
    -------
    dict
        Keys ``n``, ``signed``, ``se``, ``phase``, ``F``, ``energy``.
    """
    y_arr = np.asarray(y, dtype=float)
    if y_arr.ndim != 1:
        raise ValueError(f"y must be 1D, got shape {y_arr.shape}")
    n_total = y_arr.shape[0]
    group_arr = _validate_group(group, n_total)

    angle_arr = np.asarray(angle, dtype=float)
    if angle_arr.ndim != 1 or angle_arr.shape[0] != n_total:
        raise ValueError(f"angle must be 1D of length {n_total}, got shape {angle_arr.shape}")

    extra_arr = None
    if extra is not None:
        extra_arr = np.asarray(extra, dtype=float)
        if extra_arr.ndim != 2 or extra_arr.shape[0] != n_total:
            raise ValueError(
                f"extra must be 2D with {n_total} rows, got shape {extra_arr.shape}"
            )

    valid = np.isfinite(y_arr) & np.isfinite(angle_arr)
    if extra_arr is not None and extra_arr.shape[1] > 0:
        valid &= np.all(np.isfinite(extra_arr), axis=1)

    if not np.any(valid):
        return _nan_result(0)

    valid_groups = group_arr[valid]
    uniq_g, counts = np.unique(valid_groups, return_counts=True)
    kept_groups = uniq_g[counts >= MIN_GROUP_VALID]
    if kept_groups.size == 0:
        return _nan_result(0)

    keep = valid & np.isin(group_arr, kept_groups)
    n_used = int(np.sum(keep))
    if n_used == 0:
        return _nan_result(0)

    yk = y_arr[keep]
    gk = group_arr[keep]
    ak = angle_arr[keep]
    c = np.cos(ak)
    s = np.sin(ak)

    _, inv = np.unique(gk, return_inverse=True)
    n_groups = int(inv.max()) + 1
    nuisance = np.zeros((n_used, n_groups), dtype=float)
    nuisance[np.arange(n_used), inv] = 1.0
    if extra_arr is not None and extra_arr.shape[1] > 0:
        nuisance = np.hstack([nuisance, extra_arr[keep]])

    m0 = _svd_fit(nuisance, yk)
    if m0.degenerate or m0.rank == 0:
        return _nan_result(n_used)

    c_perp = c - m0.U_r @ (m0.U_r.T @ c)
    energy = float(np.dot(c_perp, c_perp))

    X1 = np.column_stack([nuisance, c])
    m1 = _svd_fit(X1, yk)
    cos_ident_m1 = m1.rank == m0.rank + 1
    if not cos_ident_m1:
        energy = 0.0

    signed = np.nan
    se = np.nan
    if (not m1.degenerate) and cos_ident_m1:
        signed = float(m1.beta[-1])
        if m1.df > 0:
            s2 = m1.rss / m1.df
            var_factor = float(np.sum((m1.Vt_r[:, -1] / m1.sv_r) ** 2))
            se = float(np.sqrt(max(0.0, s2 * var_factor)))

    X2 = np.column_stack([nuisance, c, s])
    m2 = _svd_fit(X2, yk)

    phase = np.nan
    f_stat = np.nan
    if not m2.degenerate and not m1.degenerate:
        sin_ident_m2 = m2.rank == m1.rank + 1
        rank_ns = _svd_rank(np.column_stack([nuisance, s]))
        cos_ident_m2 = m2.rank == rank_ns + 1
        if cos_ident_m2 and sin_ident_m2:
            coscoef = float(m2.beta[-2])
            sincoef = float(m2.beta[-1])
            phase = float(np.arctan2(sincoef, coscoef) / (2.0 * np.pi))

        df_num = m2.rank - m0.rank
        df_den = m2.df
        if df_num > 0 and df_den > 0:
            ss_exp = max(0.0, m0.rss - m2.rss)
            if m2.rss == 0.0:
                f_stat = np.inf if ss_exp > 0.0 else np.nan
            else:
                f_stat = float((ss_exp / df_num) / (m2.rss / df_den))

    return {
        "n": n_used,
        "signed": signed,
        "se": se,
        "phase": phase,
        "F": f_stat,
        "energy": energy,
    }
