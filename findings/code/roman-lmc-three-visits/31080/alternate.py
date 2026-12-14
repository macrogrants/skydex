"""Standalone diagnostic for stellar light alternation (1x vs 2x apparent cycle)."""

import numpy as np

_FULL_HARMONICS = (1, 2, 3, 4, 5, 6)
_NULL_HARMONICS = (2, 4, 6)
_EPS = float(np.finfo(np.float64).eps)


def _as_real_array(value, name, ndim):
    arr = np.asarray(value)
    if arr.dtype == np.bool_ or not np.issubdtype(arr.dtype, np.number):
        raise ValueError(f"{name} must be a real numeric array")
    if np.issubdtype(arr.dtype, np.complexfloating):
        raise ValueError(f"{name} must be real-valued, not complex")
    arr = arr.astype(np.float64, copy=False)
    if arr.ndim != ndim:
        raise ValueError(f"{name} must be {ndim}D, got {arr.ndim}D")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite values")
    return arr


def _as_real_scalar(value, name):
    arr = np.asarray(value)
    if arr.ndim != 0:
        raise ValueError(f"{name} must be a scalar")
    if arr.dtype == np.bool_ or not np.issubdtype(arr.dtype, np.number):
        raise ValueError(f"{name} must be a real scalar")
    if np.issubdtype(arr.dtype, np.complexfloating):
        raise ValueError(f"{name} must be real-valued, not complex")
    out = float(arr.item())
    if not np.isfinite(out):
        raise ValueError(f"{name} must be finite")
    return out


def _as_int_scalar(value, name):
    arr = np.asarray(value)
    if arr.ndim != 0:
        raise ValueError(f"{name} must be an integer scalar")
    if arr.dtype == np.bool_ or not np.issubdtype(arr.dtype, np.integer):
        raise ValueError(f"{name} must be an integer scalar")
    return int(arr.item())


def _as_group_array(value, n):
    arr = np.asarray(value)
    if arr.dtype == np.bool_ or not np.issubdtype(arr.dtype, np.integer):
        raise ValueError("group must be a 1D nonnegative integer array")
    if arr.ndim != 1:
        raise ValueError(f"group must be 1D, got {arr.ndim}D")
    if arr.shape[0] != n:
        raise ValueError(f"group length ({arr.shape[0]}) must match t length ({n})")
    if np.any(arr < 0):
        raise ValueError("group labels must be nonnegative integers")
    return arr


def _harmonic_basis(a, harmonics):
    cols = []
    for h in harmonics:
        ha = h * a
        cols.append(np.cos(ha))
        cols.append(np.sin(ha))
    return np.column_stack(cols)


def _solve_ols_svd(design, target, n_effective=None):
    n_rows, n_cols = design.shape
    m_for_tol = n_rows if n_effective is None else n_effective
    u, s, vt = np.linalg.svd(design, full_matrices=False)
    if s.size == 0 or s[0] == 0.0:
        return None, 0, float("inf")
    tol = max(m_for_tol, n_cols) * _EPS * s[0]
    rank = int(np.sum(s > tol))
    if rank < n_cols:
        return None, rank, float("inf")
    cond = float(s[0] / s[-1])
    if not np.isfinite(cond):
        return None, rank, float("inf")
    beta = vt.T @ ((u.T @ target) / s)
    if not np.all(np.isfinite(beta)):
        return None, rank, float("inf")
    return beta, rank, cond


def _contrast_from_beta(beta_full, n_nuisance):
    s1 = beta_full[n_nuisance + 1]
    s3 = beta_full[n_nuisance + 5]
    s5 = beta_full[n_nuisance + 9]
    return float(2.0 * (s1 - s3 + s5))


def estimate(t, y, x, group, freq, phase, draws=2000, seed=2026121456):
    """Estimate subharmonic alternation contrast and block-bootstrap interval.

    Parameters
    ----------
    t : 1D array-like of finite floats
        Observation timestamps in days.
    y : 1D array-like of finite floats
        Fractional brightness measurements.
    x : 2D array-like of finite floats
        Nuisance design matrix including intercept column(s).
    group : 1D array-like of nonnegative integers
        Chronological block labels (gaps in label values are allowed).
    freq : float
        Apparent single-wave frequency in cycles/day (> 0).
    phase : float
        Peak phase of apparent single wave in [0, 1).
    draws : int, default 2000
        Number of group-resampling bootstrap draws (>= 1).
    seed : int, default 2026121456
        Nonnegative integer seed for numpy.random.default_rng.

    Returns
    -------
    dict
        Plain scalar dictionary with keys:
        contrast, bootstrap_low, bootstrap_high, n_ok, peak_frac, amp1,
        rms_null, rms_full, n, rank, condition, n_groups.
    """
    t_arr = _as_real_array(t, "t", ndim=1)
    y_arr = _as_real_array(y, "y", ndim=1)
    x_arr = _as_real_array(x, "x", ndim=2)

    n = int(t_arr.shape[0])
    if n == 0:
        raise ValueError("input arrays must be non-empty")
    if y_arr.shape[0] != n:
        raise ValueError(f"y length ({y_arr.shape[0]}) must match t length ({n})")
    if x_arr.shape[0] != n:
        raise ValueError(f"x rows ({x_arr.shape[0]}) must match t length ({n})")

    n_nuisance = int(x_arr.shape[1])
    if n_nuisance < 1:
        raise ValueError("x must have at least one column")

    g_arr = _as_group_array(group, n)

    freq_val = _as_real_scalar(freq, "freq")
    if freq_val <= 0.0:
        raise ValueError("freq must be strictly positive")

    phase_val = _as_real_scalar(phase, "phase")
    if phase_val < 0.0 or phase_val >= 1.0:
        raise ValueError("phase must lie in [0, 1)")

    draws_val = _as_int_scalar(draws, "draws")
    if draws_val < 1:
        raise ValueError("draws must be at least 1")

    seed_val = _as_int_scalar(seed, "seed")
    if seed_val < 0:
        raise ValueError("seed must be nonnegative")

    unique_groups, inverse = np.unique(g_arr, return_inverse=True)
    n_groups = int(unique_groups.size)
    if n_groups < 2:
        raise ValueError("at least 2 distinct groups are required")

    p_full = n_nuisance + 2 * len(_FULL_HARMONICS)
    p_null = n_nuisance + 2 * len(_NULL_HARMONICS)
    if n <= p_full:
        raise ValueError(f"n ({n}) must be strictly greater than full design columns ({p_full})")

    a = np.pi * (freq_val * t_arr - phase_val)
    d_full = np.hstack((x_arr, _harmonic_basis(a, _FULL_HARMONICS)))
    d_null = np.hstack((x_arr, _harmonic_basis(a, _NULL_HARMONICS)))

    beta_full, rank_full, condition = _solve_ols_svd(d_full, y_arr)
    if beta_full is None or rank_full < p_full:
        raise ValueError(f"full design matrix is rank-deficient (rank {rank_full} < {p_full})")

    beta_null, rank_null, _ = _solve_ols_svd(d_null, y_arr)
    if beta_null is None or rank_null < p_null:
        raise ValueError(f"null design matrix is rank-deficient (rank {rank_null} < {p_null})")

    resid_full = y_arr - d_full @ beta_full
    resid_null = y_arr - d_null @ beta_null
    rms_full = float(np.sqrt(np.mean(resid_full * resid_full)))
    rms_null = float(np.sqrt(np.mean(resid_null * resid_null)))

    c1 = float(beta_full[n_nuisance])
    s1 = float(beta_full[n_nuisance + 1])
    amp1 = float(np.hypot(c1, s1))
    peak_frac = float((np.arctan2(s1, c1) / (2.0 * np.pi)) % 1.0)
    if peak_frac == 1.0:
        peak_frac = 0.0

    contrast = _contrast_from_beta(beta_full, n_nuisance)

    # Pre-compress each group with QR on [D_g, y_g] to preserve exact singular values
    # and OLS solution under integer group multiplicities without squaring condition.
    group_rd = []
    group_ry = []
    group_sizes = np.empty(n_groups, dtype=np.int64)
    for g_idx in range(n_groups):
        mask = inverse == g_idx
        dg = d_full[mask]
        yg = y_arr[mask]
        ng = int(dg.shape[0])
        group_sizes[g_idx] = ng
        if ng > p_full + 1:
            aug = np.column_stack((dg, yg))
            r_mat = np.linalg.qr(aug, mode="r")
            group_rd.append(r_mat[:, :p_full])
            group_ry.append(r_mat[:, p_full])
        else:
            group_rd.append(dg)
            group_ry.append(yg)

    rng = np.random.default_rng(seed_val)
    sampled = rng.integers(0, n_groups, size=(draws_val, n_groups))

    valid_contrasts = []
    cache = {}
    for d_idx in range(draws_val):
        counts = np.bincount(sampled[d_idx], minlength=n_groups)
        key = counts.tobytes()
        if key in cache:
            val = cache[key]
        else:
            active = np.flatnonzero(counts)
            n_star = int(np.dot(counts, group_sizes))
            if n_star < p_full:
                val = None
            else:
                weights_sqrt = np.sqrt(counts[active].astype(np.float64))
                a_blocks = [w * group_rd[g] for w, g in zip(weights_sqrt, active)]
                b_blocks = [w * group_ry[g] for w, g in zip(weights_sqrt, active)]
                a_mat = np.vstack(a_blocks)
                if a_mat.shape[0] < p_full:
                    val = None
                else:
                    b_vec = np.concatenate(b_blocks)
                    beta_draw, rank_draw, _ = _solve_ols_svd(a_mat, b_vec, n_effective=n_star)
                    if beta_draw is None or rank_draw < p_full:
                        val = None
                    else:
                        c_draw = _contrast_from_beta(beta_draw, n_nuisance)
                        val = c_draw if np.isfinite(c_draw) else None
            cache[key] = val
        if val is not None:
            valid_contrasts.append(val)

    n_ok = int(len(valid_contrasts))
    if 5 * n_ok < 4 * draws_val:
        bootstrap_low = float("nan")
        bootstrap_high = float("nan")
    else:
        low, high = np.percentile(valid_contrasts, [2.5, 97.5])
        bootstrap_low = float(low)
        bootstrap_high = float(high)

    return {
        "contrast": float(contrast),
        "bootstrap_low": float(bootstrap_low),
        "bootstrap_high": float(bootstrap_high),
        "n_ok": int(n_ok),
        "peak_frac": float(peak_frac),
        "amp1": float(amp1),
        "rms_null": float(rms_null),
        "rms_full": float(rms_full),
        "n": int(n),
        "rank": int(rank_full),
        "condition": float(condition),
        "n_groups": int(n_groups),
    }
