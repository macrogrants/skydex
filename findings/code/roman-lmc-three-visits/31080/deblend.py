"""Simultaneous fixed-position PSF deblending on 21x21 stamps."""

from __future__ import annotations

import numpy as np
from scipy.special import ndtr

STAMP_SIZE = 21
CENTER = 10.0
APERTURE_RADIUS = 6.0
MIN_WIDTH = 0.45
MAX_WIDTH = 1.25
MIN_DOF = 10
MAX_COND = 1e5

# Pixel centers are integers 0..20 inclusive; axis 0 is y (row), axis 1 is x (col).
_Y_GRID, _X_GRID = np.mgrid[0:STAMP_SIZE, 0:STAMP_SIZE]
_APERTURE_MASK = (
    (_X_GRID - CENTER) ** 2 + (_Y_GRID - CENTER) ** 2
) <= APERTURE_RADIUS**2
_AP_Y = _Y_GRID[_APERTURE_MASK].astype(np.float64)
_AP_X = _X_GRID[_APERTURE_MASK].astype(np.float64)
_AP_BG = np.column_stack(
    (
        np.ones_like(_AP_X),
        (_AP_X - CENTER) / APERTURE_RADIUS,
        (_AP_Y - CENTER) / APERTURE_RADIUS,
    )
)


def _pixel_integrated_gaussian_1d(
    coords: np.ndarray, centers: np.ndarray, sigma: float
) -> np.ndarray:
    """Integrate 1D unit-area Gaussian over unit pixels centered at coords.

    Uses symmetry (-|coords - centers|) so both ndtr arguments stay away from
    the positive tail where ndtr(b) - ndtr(a) would suffer cancellation near 1.
    """
    neg_dist = -np.abs(coords - centers)
    return ndtr((neg_dist + 0.5) / sigma) - ndtr((neg_dist - 0.5) / sigma)


def pixel_integrated_psf(
    x: np.ndarray, y: np.ndarray, xy: np.ndarray, width: float
) -> np.ndarray:
    """Evaluate pixel-integrated unit-area 2D circular Gaussians.

    Parameters
    ----------
    x, y : 1D ndarray of shape (k,)
        Pixel center coordinates (x=column, y=row).
    xy : 2D ndarray of shape (m, 2)
        Star centroids (x=column, y=row).
    width : float
        PSF Gaussian sigma in pixels.

    Returns
    -------
    psf : 2D ndarray of shape (k, m)
        Pixel-integrated PSF column for each star.
    """
    ix = _pixel_integrated_gaussian_1d(x[:, None], xy[None, :, 0], width)
    iy = _pixel_integrated_gaussian_1d(y[:, None], xy[None, :, 1], width)
    return ix * iy


def _validate_inputs(
    data: np.ndarray,
    error: np.ndarray,
    good: np.ndarray,
    xy: np.ndarray,
    width: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float]:
    """Validate input types, shapes, dtypes, and PSF width."""
    if isinstance(width, (bool, np.bool_)) or np.ndim(width) != 0:
        raise ValueError("width must be a real scalar")
    try:
        sigma = float(width)
    except (TypeError, ValueError) as exc:
        raise ValueError("width must be a real scalar") from exc
    if not np.isfinite(sigma) or sigma < MIN_WIDTH or sigma > MAX_WIDTH:
        raise ValueError(
            f"width must be finite and in [{MIN_WIDTH}, {MAX_WIDTH}] inclusive"
        )

    data_raw = np.asarray(data)
    error_raw = np.asarray(error)
    good_raw = np.asarray(good)
    xy_raw = np.asarray(xy)

    if data_raw.dtype == np.bool_ or np.iscomplexobj(data_raw):
        raise ValueError("data must be a real numeric array")
    if error_raw.dtype == np.bool_ or np.iscomplexobj(error_raw):
        raise ValueError("error must be a real numeric array")
    if xy_raw.dtype == np.bool_ or np.iscomplexobj(xy_raw):
        raise ValueError("xy must be a real numeric array")
    if good_raw.dtype != np.bool_:
        raise ValueError("good must be a boolean array")

    if data_raw.ndim != 3 or data_raw.shape[1:] != (STAMP_SIZE, STAMP_SIZE):
        raise ValueError(
            f"data must have shape (n, {STAMP_SIZE}, {STAMP_SIZE}), got {data_raw.shape}"
        )
    if error_raw.shape != data_raw.shape:
        raise ValueError(
            f"error must match data shape {data_raw.shape}, got {error_raw.shape}"
        )
    if good_raw.shape != data_raw.shape:
        raise ValueError(
            f"good must match data shape {data_raw.shape}, got {good_raw.shape}"
        )

    n_frames = data_raw.shape[0]
    if xy_raw.ndim != 3 or xy_raw.shape[0] != n_frames or xy_raw.shape[2] != 2:
        raise ValueError(
            f"xy must have shape ({n_frames}, m, 2), got {xy_raw.shape}"
        )
    if xy_raw.shape[1] < 1:
        raise ValueError("xy must specify at least one star (m >= 1)")

    data_arr = np.asarray(data_raw, dtype=np.float64)
    error_arr = np.asarray(error_raw, dtype=np.float64)
    xy_arr = np.asarray(xy_raw, dtype=np.float64)
    return data_arr, error_arr, good_raw, xy_arr, sigma


def extract(
    data: np.ndarray,
    error: np.ndarray,
    good: np.ndarray,
    xy: np.ndarray,
    width: float,
) -> dict[str, np.ndarray]:
    """Simultaneously fit fixed-position point-source fluxes and planar background.

    At each exposure independently, solves weighted least squares (weights 1/error^2)
    on valid pixels within radius 6 of pixel center (10, 10) for m pixel-integrated
    unit-area 2D circular Gaussian stars plus background columns [1, (x-10)/6, (y-10)/6].

    Parameters
    ----------
    data : ndarray, shape (n, 21, 21)
        Image stamps (axis 1 = y/row, axis 2 = x/column).
    error : ndarray, shape (n, 21, 21)
        Per-pixel 1-sigma uncertainties.
    good : ndarray of bool, shape (n, 21, 21)
        Pixel validity flags.
    xy : ndarray, shape (n, m, 2)
        Fixed star centroids (x=column, y=row) per frame in stamp coordinates.
    width : float
        Scalar PSF Gaussian sigma in pixels, in [0.45, 1.25] inclusive.

    Returns
    -------
    result : dict of ndarray
        - 'flux': float64 (n, m), best-fit point-source fluxes (no positivity prior).
        - 'se': float64 (n, m), standard errors from inverse Fisher (no chi2 rescaling).
        - 'chi2': float64 (n,), weighted sum of squared residuals.
        - 'dof': int64 (n,), degrees of freedom (valid_pixels - (m + 3)).
        - 'cond': float64 (n,), 2-norm condition number of the weighted design matrix.
    """
    data_arr, error_arr, good_arr, xy_arr, sigma = _validate_inputs(
        data, error, good, xy, width
    )

    n_frames = data_arr.shape[0]
    n_stars = xy_arr.shape[1]
    n_params = n_stars + 3

    flux = np.full((n_frames, n_stars), np.nan, dtype=np.float64)
    se = np.full((n_frames, n_stars), np.nan, dtype=np.float64)
    chi2 = np.full((n_frames,), np.nan, dtype=np.float64)
    dof = np.empty((n_frames,), dtype=np.int64)
    cond = np.full((n_frames,), np.nan, dtype=np.float64)

    # Extract aperture pixels once across all frames: shape (n_frames, n_ap).
    ap_data = data_arr[:, _APERTURE_MASK]
    ap_error = error_arr[:, _APERTURE_MASK]
    ap_good = good_arr[:, _APERTURE_MASK]

    for i in range(n_frames):
        d_i = ap_data[i]
        e_i = ap_error[i]
        g_i = ap_good[i]

        valid = g_i & np.isfinite(d_i) & np.isfinite(e_i) & (e_i > 0.0)
        n_valid = int(np.count_nonzero(valid))
        dof_i = n_valid - n_params
        dof[i] = dof_i

        xy_i = xy_arr[i]
        bad_xy = (
            not np.all(np.isfinite(xy_i))
            or np.any(xy_i < -0.5)
            or np.any(xy_i > STAMP_SIZE - 0.5)
        )
        if bad_xy or dof_i < MIN_DOF:
            continue

        xv = _AP_X[valid]
        yv = _AP_Y[valid]
        dv = d_i[valid]
        inv_err = 1.0 / e_i[valid]

        psf_cols = pixel_integrated_psf(xv, yv, xy_i, sigma)
        design = np.empty((n_valid, n_params), dtype=np.float64)
        design[:, :n_stars] = psf_cols
        design[:, n_stars:] = _AP_BG[valid]

        # Weighted design matrix A = W^{1/2} X and weighted data b = W^{1/2} y.
        a_w = design * inv_err[:, None]
        b_w = dv * inv_err

        if not np.all(np.isfinite(a_w)) or not np.all(np.isfinite(b_w)):
            continue

        try:
            u, s, vt = np.linalg.svd(a_w, full_matrices=False)
        except np.linalg.LinAlgError:
            continue

        if s.size < n_params or s[0] <= 0.0 or s[-1] <= 0.0:
            cond[i] = np.inf
            continue

        cond_i = float(s[0] / s[-1])
        cond[i] = cond_i
        if not np.isfinite(cond_i) or cond_i > MAX_COND:
            continue

        # Solve A_w theta = b_w via SVD and compute inverse Fisher SEs.
        theta = vt.T @ ((u.T @ b_w) / s)
        resid = b_w - a_w @ theta

        # Cov(theta) = (A_w^T A_w)^{-1} = V S^{-2} V^T;
        # diag(Cov)[:m] = sum_r (V^T[r, :m] / s[r])^2.
        se_i = np.linalg.norm(vt[:, :n_stars] / s[:, None], axis=0)

        flux[i] = theta[:n_stars]
        se[i] = se_i
        chi2[i] = float(np.dot(resid, resid))

    return {
        "flux": flux,
        "se": se,
        "chi2": chi2,
        "dof": dof,
        "cond": cond,
    }
