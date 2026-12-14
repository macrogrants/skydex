"""Compact numpy utilities for sparse single-filter relative photometry and phase fits."""

from __future__ import annotations

import math
import numpy as np

_N_COLS = 65
_MIN_STAR_CHIP_VALID = 3
_MIN_COMP_VALID = 30
_MAX_COND = 1e6


def _as_float_array(values: object, name: str, ndim: int) -> np.ndarray:
    arr = np.asarray(values)
    if arr.dtype == np.bool_:
        raise ValueError(f"{name} must be numeric, not boolean")
    try:
        out = np.array(arr, dtype=np.float64, copy=True)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be convertible to float64") from exc
    if out.ndim != ndim:
        raise ValueError(f"{name} must be {ndim}D")
    return out


def _as_chip_array(chip: object, n: int) -> np.ndarray:
    arr = np.asarray(chip)
    if arr.ndim != 1 or arr.shape[0] != n:
        raise ValueError("chip must be a 1D sequence of length n")
    if n == 0:
        return np.empty(0, dtype=object)
    if arr.dtype.kind == "U":
        return arr.copy()
    if arr.dtype.kind == "O" and all(isinstance(x, (str, np.str_)) for x in arr):
        return np.array([str(x) for x in arr], dtype=object)
    raise ValueError("chip must contain string labels")


def _as_usable_array(usable: object, n: int) -> np.ndarray:
    arr = np.asarray(usable)
    if arr.ndim != 1 or arr.shape[0] != n:
        raise ValueError("usable must be a 1D boolean sequence of length n")
    if n == 0:
        if isinstance(usable, np.ndarray) and arr.dtype != np.bool_:
            raise ValueError("usable must have boolean dtype")
        return np.empty(0, dtype=np.bool_)
    if arr.dtype == np.bool_:
        return arr.copy()
    if arr.dtype.kind == "O" and all(isinstance(x, (bool, np.bool_)) for x in arr):
        return np.array([bool(x) for x in arr], dtype=np.bool_)
    raise ValueError("usable must contain booleans")


def _as_group_array(group: object, n: int) -> np.ndarray:
    arr = np.asarray(group)
    if arr.ndim != 1 or arr.shape[0] != n:
        raise ValueError("group must be a 1D integer sequence of length n")
    if n == 0:
        if isinstance(group, np.ndarray) and (
            arr.dtype == np.bool_ or arr.dtype.kind not in ("i", "u")
        ):
            raise ValueError("group must have integer dtype")
        return np.empty(0, dtype=np.int64)
    if arr.dtype == np.bool_:
        raise ValueError("group must contain integers, not booleans")
    if arr.dtype.kind in ("i", "u"):
        return arr.copy()
    if arr.dtype.kind == "O" and all(
        isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_))
        for x in arr
    ):
        return np.array([int(x) for x in arr], dtype=np.int64)
    raise ValueError("group must contain integer labels")


def _as_scalar_float(value: object, name: str, positive: bool = False) -> float:
    if isinstance(value, (bool, np.bool_)) or np.ndim(value) != 0:
        raise ValueError(f"{name} must be a finite scalar float")
    try:
        out = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite scalar float") from exc
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be strictly positive")
    return out


def correct(s: object, chip: object, usable: object) -> np.ndarray:
    """Normalize and detrend an n x 65 flux matrix (col 0 target, cols 1:65 comparators).

    Sets nonpositive, nonfinite, or unusable entries to NaN; divides each star by
    its within-chip median (requiring >= 3 valid values) and subtracts 1; then
    subtracts the frame median of normalized comparators (>= 30 valid for target,
    leave-one-out median with >= 30 other valid for each comparator).
    """
    work = _as_float_array(s, "s", ndim=2)
    n, ncols = work.shape
    if ncols != _N_COLS:
        raise ValueError(f"s must have {_N_COLS} columns, got {ncols}")

    chip_arr = _as_chip_array(chip, n)
    usable_arr = _as_usable_array(usable, n)

    if n == 0:
        return np.empty((0, _N_COLS), dtype=np.float64)

    work[~usable_arr, :] = np.nan
    work[(~np.isfinite(work)) | (work <= 0.0)] = np.nan

    norm = np.full((n, _N_COLS), np.nan, dtype=np.float64)
    _, chip_inv = np.unique(chip_arr, return_inverse=True)
    n_chips = int(chip_inv.max()) + 1
    for c_idx in range(n_chips):
        rows = np.flatnonzero(chip_inv == c_idx)
        sub = work[rows, :]
        valid_counts = np.sum(np.isfinite(sub), axis=0)
        good_cols = valid_counts >= _MIN_STAR_CHIP_VALID
        if np.any(good_cols):
            med = np.nanmedian(sub[:, good_cols], axis=0)
            norm[rows[:, None], good_cols] = sub[:, good_cols] / med - 1.0

    out = np.full((n, _N_COLS), np.nan, dtype=np.float64)
    for i in range(n):
        comp = norm[i, 1:]
        fin = np.isfinite(comp)
        k = int(np.sum(fin))
        if k < _MIN_COMP_VALID:
            continue

        vals = comp[fin]
        order = np.argsort(vals)
        svals = vals[order]

        if np.isfinite(norm[i, 0]):
            if k % 2 == 1:
                med_all = svals[k // 2]
            else:
                med_all = 0.5 * (svals[k // 2 - 1] + svals[k // 2])
            out[i, 0] = norm[i, 0] - med_all

        if k >= _MIN_COMP_VALID + 1:
            m = k - 1
            ranks = np.empty(k, dtype=np.intp)
            ranks[order] = np.arange(k)
            if m % 2 == 1:
                mid = m // 2
                loo_med = np.where(ranks > mid, svals[mid], svals[mid + 1])
            else:
                lo = m // 2 - 1
                hi = m // 2
                old_lo = np.where(ranks > lo, lo, lo + 1)
                old_hi = np.where(ranks > hi, hi, hi + 1)
                loo_med = 0.5 * (svals[old_lo] + svals[old_hi])
            fin_cols = np.flatnonzero(fin) + 1
            out[i, fin_cols] = vals - loo_med

    return out


def _chip_design(chip_sub: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    m = chip_sub.shape[0]
    _, inv = np.unique(chip_sub, return_inverse=True)
    k_chips = int(inv.max()) + 1
    mat = np.zeros((m, k_chips), dtype=np.float64)
    mat[np.arange(m), inv] = 1.0
    return mat, inv, k_chips


def _ols_last(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    n, p = x.shape
    if n <= p or p == 0:
        return math.nan, math.nan
    u, svals, vt = np.linalg.svd(x, full_matrices=False)
    if svals.size != p or not np.all(np.isfinite(svals)) or svals[-1] <= 0.0:
        return math.nan, math.nan
    if (svals[0] / svals[-1]) > _MAX_COND:
        return math.nan, math.nan
    beta = vt.T @ ((u.T @ y) / svals)
    resid = y - x @ beta
    sigma2 = float(np.dot(resid, resid)) / (n - p)
    inv_diag_last = float(np.sum((vt[:, -1] / svals) ** 2))
    coef = float(beta[-1])
    se = math.sqrt(max(0.0, sigma2 * inv_diag_last))
    if not (math.isfinite(coef) and math.isfinite(se)):
        return math.nan, math.nan
    return coef, se


def fit(
    t: object,
    y: object,
    chip: object,
    group: object,
    freq: float,
    phase: float,
) -> dict[str, int | float]:
    """Fit phase-locked cosine and subharmonic alternative models with chip intercepts."""
    t_arr = _as_float_array(t, "t", ndim=1)
    y_arr = _as_float_array(y, "y", ndim=1)
    n_in = t_arr.shape[0]
    if y_arr.shape[0] != n_in:
        raise ValueError("t and y must have the same length")

    chip_arr = _as_chip_array(chip, n_in)
    group_arr = _as_group_array(group, n_in)
    freq_f = _as_scalar_float(freq, "freq", positive=True)
    phase_f = _as_scalar_float(phase, "phase", positive=False)

    if not np.all(np.isfinite(t_arr)):
        raise ValueError("t must contain only finite values")
    if np.any(np.isinf(y_arr)):
        raise ValueError("y must not contain infinities")

    keep = ~np.isnan(y_arr)
    t_v = t_arr[keep]
    y_v = y_arr[keep]
    chip_v = chip_arr[keep]
    group_v = group_arr[keep]

    n = int(t_v.size)
    if n == 0:
        return {
            "n": 0,
            "n_groups": 0,
            "amp": math.nan,
            "se": math.nan,
            "energy": 0.0,
            "omin": math.nan,
            "omax": math.nan,
            "n_valid_omit": 0,
            "alt": math.nan,
            "se_alt": math.nan,
        }

    unique_groups = np.unique(group_v)
    n_groups = int(unique_groups.size)

    a = 2.0 * np.pi * (freq_f * t_v - phase_f)
    cos_a = np.cos(a)
    sin_a = np.sin(a)
    neg_sin_half = -np.sin(0.5 * a)

    chips_mat, inv, k_chips = _chip_design(chip_v)

    counts = np.bincount(inv, minlength=k_chips).astype(np.float64)
    means = np.bincount(inv, weights=cos_a, minlength=k_chips) / counts
    cos_perp = cos_a - means[inv]
    energy = float(np.dot(cos_perp, cos_perp))

    x1 = np.column_stack((chips_mat, cos_a))
    amp, se = _ols_last(x1, y_v)

    x2 = np.column_stack((chips_mat, cos_a, sin_a, neg_sin_half))
    alt, se_alt = _ols_last(x2, y_v)

    omit_amps: list[float] = []
    for g in unique_groups:
        sub = group_v != g
        if not np.any(sub):
            continue
        sub_chips, _, _ = _chip_design(chip_v[sub])
        sub_x1 = np.column_stack((sub_chips, cos_a[sub]))
        sub_amp, _ = _ols_last(sub_x1, y_v[sub])
        if math.isfinite(sub_amp):
            omit_amps.append(sub_amp)

    n_valid_omit = len(omit_amps)
    if n_valid_omit > 0:
        omin = float(min(omit_amps))
        omax = float(max(omit_amps))
    else:
        omin = math.nan
        omax = math.nan

    return {
        "n": n,
        "n_groups": n_groups,
        "amp": amp,
        "se": se,
        "energy": energy,
        "omin": omin,
        "omax": omax,
        "n_valid_omit": n_valid_omit,
        "alt": alt,
        "se_alt": se_alt,
    }
