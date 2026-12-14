"""Carry-over evaluation of odd-harmonic flux templates across datasets."""

from __future__ import annotations

import numpy as np

_EVEN_HARMONICS = (2, 4, 6)
_ODD_HARMONICS = (1, 3, 5)
_MAX_CONDITION = 1e6
_MIN_NORM = 1e-10
_MIN_RESIDUAL_DOF = 2


def _as_float_array(value: object, name: str, ndim: int) -> np.ndarray:
    try:
        arr = np.asarray(value)
    except Exception as exc:
        raise ValueError(f"{name} could not be converted to an array") from exc
    if arr.dtype == np.bool_ or not (
        np.issubdtype(arr.dtype, np.floating) or np.issubdtype(arr.dtype, np.integer)
    ):
        raise ValueError(f"{name} must be a real numeric array")
    arr = arr.astype(np.float64, copy=False)
    if arr.ndim != ndim:
        raise ValueError(f"{name} must be {ndim}D, got {arr.ndim}D")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite values")
    return arr


def _as_int_blocks(value: object, n: int, label: str) -> np.ndarray:
    try:
        arr = np.asarray(value)
    except Exception as exc:
        raise ValueError(f"{label} blocks could not be converted to an array") from exc
    if arr.dtype == np.bool_ or not np.issubdtype(arr.dtype, np.integer):
        raise ValueError(f"{label} blocks must be an integer array")
    if arr.ndim != 1:
        raise ValueError(f"{label} blocks must be 1D, got {arr.ndim}D")
    if arr.shape[0] != n:
        raise ValueError(f"{label} blocks length must match y")
    return arr


def _unpack_dataset(
    dataset: object, label: str
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    if not isinstance(dataset, (tuple, list)) or len(dataset) != 4:
        raise ValueError(f"{label} must be a 4-tuple (y, angle, base, blocks)")
    raw_y, raw_angle, raw_base, raw_blocks = dataset
    y = _as_float_array(raw_y, f"{label} y", ndim=1)
    n = y.shape[0]
    if n == 0:
        raise ValueError(f"{label} dataset must not be empty")
    angle = _as_float_array(raw_angle, f"{label} angle", ndim=1)
    if angle.shape[0] != n:
        raise ValueError(f"{label} angle length must match y")
    base = _as_float_array(raw_base, f"{label} base", ndim=2)
    if base.shape[0] != n:
        raise ValueError(f"{label} base row count must match y")
    if base.shape[1] < 1:
        raise ValueError(f"{label} base must have at least one column")
    blocks = _as_int_blocks(raw_blocks, n, label)
    return y, angle, base, blocks


def _harmonic_columns(angle: np.ndarray, harmonics: tuple[int, ...]) -> np.ndarray:
    cols = []
    for h in harmonics:
        phase = h * angle
        cols.append(np.cos(phase))
        cols.append(np.sin(phase))
    mat = np.column_stack(cols)
    if not np.all(np.isfinite(mat)):
        raise ValueError("harmonic design columns contain nonfinite values")
    return mat


def _validate_and_svd(
    design: np.ndarray, label: str
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n, k = design.shape
    if n - k < _MIN_RESIDUAL_DOF:
        raise ValueError(
            f"{label} design has fewer than {_MIN_RESIDUAL_DOF} residual degrees of freedom"
        )
    if not np.all(np.isfinite(design)):
        raise ValueError(f"{label} design contains nonfinite values")
    u, s, vt = np.linalg.svd(design, full_matrices=False)
    if s.size < k or not np.all(np.isfinite(s)) or s[0] <= 0.0:
        raise ValueError(f"{label} design is rank deficient")
    rank_tol = max(n, k) * np.finfo(np.float64).eps * s[0]
    if s[-1] <= rank_tol:
        raise ValueError(f"{label} design is rank deficient")
    if s[0] / s[-1] > _MAX_CONDITION:
        raise ValueError(
            f"{label} design condition number exceeds {_MAX_CONDITION:g}"
        )
    return u, s, vt


def _residualize(u: np.ndarray, vec: np.ndarray) -> np.ndarray:
    resid = vec - u @ (u.T @ vec)
    resid = resid - u @ (u.T @ resid)
    return resid


def _score_test(
    y: np.ndarray, z: np.ndarray, nuisance: np.ndarray, label: str
) -> tuple[float, float]:
    u, _, _ = _validate_and_svd(nuisance, label)
    a = _residualize(u, z)
    b = _residualize(u, y)
    norm_a = float(np.linalg.norm(a))
    norm_b = float(np.linalg.norm(b))
    if not np.isfinite(norm_a) or norm_a < _MIN_NORM:
        raise ValueError(f"{label} projected template norm below {_MIN_NORM:g}")
    if not np.isfinite(norm_b) or norm_b < _MIN_NORM:
        raise ValueError(f"{label} residual y norm below {_MIN_NORM:g}")
    cos_ab = float(np.dot(a / norm_a, b / norm_b))
    scale = norm_a / norm_b
    ratio = (norm_b / norm_a) * cos_ab
    gain = scale * (2.0 * cos_ab - scale)
    if not (np.isfinite(ratio) and np.isfinite(gain)):
        raise ValueError(f"{label} metrics are nonfinite")
    return float(ratio), float(gain)


def carry(
    train: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
    test: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
) -> dict[str, object]:
    """Fit odd harmonics on train and evaluate fixed-shape carry-over on test.

    Each input is a 4-tuple ``(y, angle, base, blocks)`` with finite real
    ``y`` (1D), ``angle`` (1D, radians at half the dominant rate), ``base``
    (2D, including intercept), and integer 1D ``blocks``.

    Returns a dictionary containing ``ratio``, ``gain``, leave-one-block-out
    extrema ``ratio_min``, ``ratio_max``, ``gain_min``, ``gain_max`` (NaN if
    no omission is valid), ``n_omit``, ``n_blocks``, and length-6 ``odd``.
    """
    tr_y, tr_angle, tr_base, _ = _unpack_dataset(train, "train")
    te_y, te_angle, te_base, te_blocks = _unpack_dataset(test, "test")

    tr_even = _harmonic_columns(tr_angle, _EVEN_HARMONICS)
    tr_odd = _harmonic_columns(tr_angle, _ODD_HARMONICS)
    tr_design = np.hstack((tr_base, tr_even, tr_odd))

    u_tr, s_tr, vt_tr = _validate_and_svd(tr_design, "train")
    coef = vt_tr.T @ ((u_tr.T @ tr_y) / s_tr)
    odd = np.asarray(coef[-6:], dtype=np.float64).copy()
    if not np.all(np.isfinite(odd)):
        raise ValueError("train odd coefficients are nonfinite")

    te_even = _harmonic_columns(te_angle, _EVEN_HARMONICS)
    te_odd = _harmonic_columns(te_angle, _ODD_HARMONICS)
    z = te_odd @ odd
    if not np.all(np.isfinite(z)):
        raise ValueError("predicted test template contains nonfinite values")

    te_nuisance = np.hstack((te_base, te_even))
    ratio, gain = _score_test(te_y, z, te_nuisance, "test")

    unique_blocks = np.unique(te_blocks)
    n_blocks = int(unique_blocks.size)
    omit_ratios: list[float] = []
    omit_gains: list[float] = []

    for blk in unique_blocks:
        keep = te_blocks != blk
        try:
            r_sub, g_sub = _score_test(
                te_y[keep], z[keep], te_nuisance[keep], "test omission"
            )
        except ValueError:
            continue
        omit_ratios.append(r_sub)
        omit_gains.append(g_sub)

    n_omit = len(omit_ratios)
    if n_omit > 0:
        ratio_min = float(min(omit_ratios))
        ratio_max = float(max(omit_ratios))
        gain_min = float(min(omit_gains))
        gain_max = float(max(omit_gains))
    else:
        ratio_min = float("nan")
        ratio_max = float("nan")
        gain_min = float("nan")
        gain_max = float("nan")

    return {
        "ratio": ratio,
        "gain": gain,
        "ratio_min": ratio_min,
        "ratio_max": ratio_max,
        "gain_min": gain_min,
        "gain_max": gain_max,
        "n_omit": n_omit,
        "n_blocks": n_blocks,
        "odd": odd,
    }
