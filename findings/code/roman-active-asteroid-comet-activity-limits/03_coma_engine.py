#!/usr/bin/env python3
"""Motion-Convolved PSF & Cometary Activity Measurement Engine (`comets_new`).

Core methodology (pre-registered in work/RULES.md):
  1. For each Roman L2 `_cal.asdf` detector-exposure containing target(s):
     - Download `_cal.asdf` temporarily, extract stamps & measurements, and DELETE immediately.
     - Build empirical local field-star PSF P_0 from 15-35 isolated unsaturated same-detector stars.
     - Compute exact intra-exposure sky-plane motion vector (dx, dy) via local WCS Jacobian.
     - Construct 10x-oversampled motion-blur kernel K_v and convolve BOTH P_0 and EVERY
       individual control star S_i with K_v -> P_mot, S_{i,mot}.
     - Measure on target & all S_{i,mot}:
         * Motion-convolved growth-curve excess dG_mot, Z_G (and standard G_16_4)
         * Perpendicular-to-trail width excess dsig_perp, Z_perp
         * PSF-subtracted residual tail-wedge surface brightness in:
             anti-solar (+-30 deg), neg-velocity (+-30 deg),
             90-deg-rotated control (perp_ctrl), and sunward opposite control (sunward_ctrl)
         * Coma flux & A'Hearn Af*rho (cm) measurement and 5-sigma upper limit
  2. Supports:
     - Blind positive-control mode (--posctrl): C/2024 R4 (PANSTARRS) in prog 1087
     - Synthetic 1/r coma injection mode (--inject): Af*rho = 1..100 cm, AB = 17..23, v = 0..40"/h
     - Science target batch mode (--targets CSV --out CSV)
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import argparse
import json
import math
import pathlib
import sys
import time
import warnings

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
from scipy.ndimage import shift as nd_shift
from scipy.optimize import minimize
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comet_utils as cu

WORK = cu.WORK_DIR
TMP_CAL = WORK / "tmp_cal"
CAT_CACHE = WORK / "cat_cache"
STAMP_DIR = WORK / "stamps_npz"
for d in (TMP_CAL, CAT_CACHE, STAMP_DIR):
    d.mkdir(parents=True, exist_ok=True)

HALF = 30  # 61x61 cutouts (center at index 30, 30)
STAMP_SZ = 2 * HALF + 1
YY, XX = np.mgrid[0:STAMP_SZ, 0:STAMP_SZ]
DX_GRID = XX - HALF
DY_GRID = YY - HALF
R_GRID = np.hypot(DX_GRID, DY_GRID)


def robust_sigma(arr: np.ndarray) -> float:
    v = np.asarray(arr, float)
    v = v[np.isfinite(v)]
    if len(v) < 3:
        return np.nan
    med = float(np.median(v))
    mad = float(np.median(np.abs(v - med)))
    return 1.4826 * mad


def clipped_sky(stamp: np.ndarray, r1: float = 21.0, r2: float = 29.0) -> tuple[float, float]:
    """3-sigma-clipped median sky & pixel-to-pixel RMS in annulus [r1, r2]."""
    m = (R_GRID >= r1) & (R_GRID <= r2) & np.isfinite(stamp)
    vals = stamp[m]
    if len(vals) < 30:
        return 0.0, np.nan
    for _ in range(3):
        med = float(np.median(vals))
        sig = 1.4826 * float(np.median(np.abs(vals - med)))
        if sig <= 0:
            break
        keep = np.abs(vals - med) <= 3.0 * sig
        if np.sum(keep) < 20:
            break
        vals = vals[keep]
    med = float(np.median(vals))
    sig = max(1.4826 * float(np.median(np.abs(vals - med))), float(np.std(vals)) * 0.5)
    return med, sig


def extract_stamp(img: np.ndarray, x: float, y: float) -> tuple[np.ndarray, float, float] | None:
    """Extract 61x61 integer-centered cutout around (x, y) and return (stamp, ix0, iy0)."""
    ix, iy = int(round(x)), int(round(y))
    if ix - HALF < 0 or iy - HALF < 0 or ix + HALF + 1 > img.shape[1] or iy + HALF + 1 > img.shape[0]:
        return None
    sub = img[iy - HALF : iy + HALF + 1, ix - HALF : ix + HALF + 1].astype(float)
    return sub, float(ix), float(iy)


def recenter_stamp(stamp: np.ndarray, init_dx: float = 0.0, init_dy: float = 0.0, r_cen: float = 4.0) -> tuple[np.ndarray, float, float]:
    """Shift-align a sky-subtracted 61x61 stamp to exact center (HALF, HALF) via flux-weighted centroid."""
    s = np.where(np.isfinite(stamp), stamp, 0.0)
    cx, cy = init_dx, init_dy
    for _ in range(3):
        rr = np.hypot(DX_GRID - cx, DY_GRID - cy)
        m = (rr <= r_cen) & (s > 0)
        w = np.where(m, s, 0.0)
        sw = float(w.sum())
        if sw <= 0:
            break
        nx = float((w * DX_GRID).sum() / sw)
        ny = float((w * DY_GRID).sum() / sw)
        if math.hypot(nx - init_dx, ny - init_dy) > 4.0:
            break
        cx, cy = nx, ny
    shifted = nd_shift(s, shift=(-cy, -cx), order=3, mode="nearest")
    return shifted, cx, cy


def build_motion_kernel(dx_px: float, dy_px: float) -> np.ndarray:
    """10x-oversampled unit-normalized line-segment kernel for intra-exposure displacement (dx_px, dy_px)."""
    L = math.hypot(dx_px, dy_px)
    if L < 0.08:
        return np.array([[1.0]], dtype=float)
    half_k = int(math.ceil(0.5 * max(abs(dx_px), abs(dy_px)))) + 2
    sz = 2 * half_k + 1
    kern = np.zeros((sz, sz), dtype=float)
    n_pts = max(41, int(math.ceil(L * 20.0)) + 1)
    ts = np.linspace(-0.5, 0.5, n_pts)
    xs = half_k + ts * dx_px
    ys = half_k + ts * dy_px
    # Bilinear splat onto pixel grid
    for x, y in zip(xs, ys):
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        if 0 <= x0 < sz - 1 and 0 <= y0 < sz - 1:
            kern[y0, x0] += (1.0 - fx) * (1.0 - fy)
            kern[y0, x0 + 1] += fx * (1.0 - fy)
            kern[y0 + 1, x0] += (1.0 - fx) * fy
            kern[y0 + 1, x0 + 1] += fx * fy
    s = kern.sum()
    return kern / s if s > 0 else np.array([[1.0]], dtype=float)


def circ_flux(stamp: np.ndarray, r: float, err_stamp: np.ndarray | None = None, sky_sig: float = 0.0) -> tuple[float, float]:
    """Exact circular aperture flux on centered 61x61 sky-subtracted stamp."""
    # Subpixel mask (3x3 oversampling)
    m = R_GRID <= (r + 1.0)
    # Fast exact fractional weights via 3x3 subgrid only on boundary pixels
    inner = R_GRID <= (r - 0.72)
    outer = R_GRID > (r + 0.72)
    w = np.zeros_like(R_GRID)
    w[inner] = 1.0
    bnd = (~inner) & (~outer)
    if np.any(bnd):
        offs = (-1.0 / 3.0, 0.0, 1.0 / 3.0)
        bx = DX_GRID[bnd]
        by = DY_GRID[bnd]
        acc = np.zeros(bx.shape, dtype=float)
        for ox in offs:
            for oy in offs:
                acc += ((bx + ox) ** 2 + (by + oy) ** 2 <= r * r)
        w[bnd] = acc / 9.0
    val = np.where(np.isfinite(stamp), stamp, 0.0)
    f = float(np.sum(w * val))
    area = float(np.sum(w))
    if err_stamp is not None:
        ev = np.where(np.isfinite(err_stamp), err_stamp, 0.0)
        e_phot = float(np.sqrt(np.sum((w * ev) ** 2)))
    else:
        e_phot = 0.0
    e_sky = sky_sig * math.sqrt(area * (1.0 + area / 400.0)) if np.isfinite(sky_sig) else 0.0
    return f, math.hypot(e_phot, e_sky)


def perp_width(stamp: np.ndarray, ux: float, uy: float, L_px: float) -> float:
    """Flux-weighted second moment perpendicular to motion unit vector (ux, uy)."""
    u_par = DX_GRID * ux + DY_GRID * uy
    u_perp = -DX_GRID * uy + DY_GRID * ux
    m = (np.abs(u_par) <= (0.5 * L_px + 4.0)) & (np.abs(u_perp) <= 9.0) & np.isfinite(stamp) & (stamp > 0)
    # Use Gaussian radial windowing (sigma=4.5 px in perp) to suppress distant noise!
    w = np.where(m, stamp * np.exp(-0.5 * (u_perp / 4.5) ** 2), 0.0)
    sw = float(w.sum())
    if sw <= 0:
        return np.nan
    mean_p = float((w * u_perp).sum() / sw)
    var_p = float((w * (u_perp - mean_p) ** 2).sum() / sw)
    return math.sqrt(max(0.0, var_p))


def fit_and_subtract_psf(stamp: np.ndarray, psf_mot: np.ndarray, r_in: float) -> tuple[np.ndarray, float, float, float]:
    """Subpixel-shift & scale P_mot to match stamp inside r <= r_in; return (residual, alpha, dx, dy)."""
    m_core = (R_GRID <= max(4.0, r_in)) & np.isfinite(stamp)
    s_clean = np.where(np.isfinite(stamp), stamp, 0.0)
    p_clean = np.where(np.isfinite(psf_mot), psf_mot, 0.0)

    def _loss(params):
        dx, dy = params
        if abs(dx) > 1.2 or abs(dy) > 1.2:
            return 1e30
        ps = nd_shift(p_clean, shift=(dy, dx), order=3, mode="constant", cval=0.0)
        denom = float(np.sum(ps[m_core] ** 2))
        if denom <= 0:
            return 1e30
        alpha = float(np.sum(s_clean[m_core] * ps[m_core]) / denom)
        res = s_clean[m_core] - alpha * ps[m_core]
        return float(np.sum(res * res))

    opt = minimize(_loss, x0=[0.0, 0.0], method="Nelder-Mead", options={"xatol": 0.02, "fatol": 1e-4, "maxiter": 60})
    dx_b, dy_b = float(opt.x[0]), float(opt.x[1])
    ps_b = nd_shift(p_clean, shift=(dy_b, dx_b), order=3, mode="constant", cval=0.0)
    denom = float(np.sum(ps_b[m_core] ** 2))
    alpha_b = float(np.sum(s_clean[m_core] * ps_b[m_core]) / denom) if denom > 0 else 0.0
    resid = s_clean - alpha_b * ps_b
    return resid, alpha_b, dx_b, dy_b


def measure_wedges(resid: np.ndarray, r1: float, r2: float, pa_anti_pix: float, pa_negv_pix: float) -> dict[str, float]:
    """Measure mean surface brightness in 60-deg wedges in annulus [r1, r2]:
      anti_solar, neg_vel, perp_ctrl (90-deg rotated), sunward_ctrl (opposite).
    Angles are in pixel radians (atan2(dy, dx)).
    """
    ang = np.arctan2(DY_GRID, DX_GRID)
    ann = (R_GRID >= r1) & (R_GRID <= r2) & np.isfinite(resid)

    def _ang_diff(a, b):
        return np.abs((a - b + math.pi) % (2.0 * math.pi) - math.pi)

    half_w = math.radians(30.0)
    m_anti = ann & (_ang_diff(ang, pa_anti_pix) <= half_w)
    m_negv = ann & (_ang_diff(ang, pa_negv_pix) <= half_w)
    m_sun = ann & (_ang_diff(ang, pa_anti_pix + math.pi) <= half_w)
    m_perp = ann & (
        (_ang_diff(ang, pa_anti_pix + 0.5 * math.pi) <= half_w)
        | (_ang_diff(ang, pa_anti_pix - 0.5 * math.pi) <= half_w)
    )

    def _mean(mask):
        if np.sum(mask) < 5:
            return np.nan, 0
        # 4-sigma-clip single hot pixel / cosmic ray in wedge? No, use 10%-trimmed mean to protect against 1 CR while keeping real tail!
        v = np.sort(resid[mask])
        k = max(0, int(0.05 * len(v)))
        vv = v[k : len(v) - k] if len(v) > 10 else v
        return float(np.mean(vv)), int(len(vv))

    sb_anti, n_anti = _mean(m_anti)
    sb_negv, n_negv = _mean(m_negv)
    sb_perp, n_perp = _mean(m_perp)
    sb_sun, n_sun = _mean(m_sun)
    return {
        "sb_anti": sb_anti, "n_anti": n_anti,
        "sb_negv": sb_negv, "n_negv": n_negv,
        "sb_perp": sb_perp, "n_perp": n_perp,
        "sb_sun": sb_sun, "n_sun": n_sun,
    }


def fetch_l4_cat(prog: int, exp: str, det: str, filt: str, keep_file: bool = False) -> pd.DataFrame | None:
    det_s = det.lower()
    if not det_s.startswith("wfi"):
        det_s = f"wfi{int(det_s):02d}"
    fname = f"{exp}_{det_s}_{filt.lower()}_cat.parquet"
    dest = CAT_CACHE / fname
    downloaded = False
    if not dest.exists():
        key = f"roman/public/{prog:04d}/L4/{fname}"
        try:
            cu.fetch_roman_fast(key, dest, retries=2, timeout=60)
            downloaded = True
        except Exception:
            return None
    try:
        df = pd.read_parquet(dest)
    except Exception:
        df = None
    if downloaded and not keep_file:
        dest.unlink(missing_ok=True)
    return df


def get_wcs_jacobian_and_pix(wcs_obj, cat: pd.DataFrame | None, ra: float, dec: float) -> tuple[float, float, np.ndarray]:
    """Compute exact (x, y) and Jacobian J = d(x,y)/d(xi_arcsec, eta_arcsec) from gwcs or L4 affine fallback."""
    try:
        x0, y0 = wcs_obj.world_to_pixel_values(ra, dec)
        cosd = math.cos(math.radians(dec))
        d_as = 1.0
        xe, ye = wcs_obj.world_to_pixel_values(ra + (d_as / 3600.0) / max(0.05, cosd), dec)
        xn, yn = wcs_obj.world_to_pixel_values(ra, dec + d_as / 3600.0)
        J = np.array([[float(xe - x0) / d_as, float(xn - x0) / d_as], [float(ye - y0) / d_as, float(yn - y0) / d_as]])
        if np.all(np.isfinite(J)) and np.isfinite(x0) and np.isfinite(y0):
            return float(x0), float(y0), J
    except Exception:
        pass
    # Fallback: local affine fit to L4 catalog
    if cat is None or len(cat) < 10:
        raise RuntimeError("Neither gwcs nor L4 catalog available for WCS Jacobian")
    rac = "ra_psf" if "ra_psf" in cat.columns else "ra_centroid"
    decc = "dec_psf" if "dec_psf" in cat.columns else "dec_centroid"
    xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
    yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
    cosd = math.cos(math.radians(dec))
    xi = ((cat[rac].astype(float).values - ra) * cosd) * 3600.0
    eta = (cat[decc].astype(float).values - dec) * 3600.0
    ok = (np.hypot(xi, eta) < 150.0) & np.isfinite(cat[xc].values) & np.isfinite(cat[yc].values)
    A = np.column_stack([np.ones(np.sum(ok)), xi[ok], eta[ok]])
    cx, *_ = np.linalg.lstsq(A, cat[xc].astype(float).values[ok], rcond=None)
    cy, *_ = np.linalg.lstsq(A, cat[yc].astype(float).values[ok], rcond=None)
    J = np.array([[cx[1], cx[2]], [cy[1], cy[2]]])
    return float(cx[0]), float(cy[0]), J


def build_local_psf(img: np.ndarray, dq: np.ndarray | None, cat: pd.DataFrame, target_flux_njy: float | None = None) -> tuple[np.ndarray, list[np.ndarray], float]:
    """Select 15-35 isolated unsaturated field stars on this detector, build empirical median PSF P_0,
    return (P_0, list_of_aligned_sky_sub_star_stamps, pix_to_njy_scale).
    """
    xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
    yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
    fc = "aper04_flux" if "aper04_flux" in cat.columns else "psf_flux"
    fec = "aper04_flux_err" if "aper04_flux_err" in cat.columns else "psf_flux_err"

    x = cat[xc].astype(float).values
    y = cat[yc].astype(float).values
    fl = cat[fc].astype(float).values
    fe = cat[fec].astype(float).values if fec in cat.columns else np.full(len(cat), np.nan)
    snr = np.where((fe > 0) & np.isfinite(fe), fl / fe, 0.0)

    fin = np.isfinite(x) & np.isfinite(y) & np.isfinite(fl) & (fl > 0)
    pts = np.column_stack([x[fin], y[fin]])
    fin_idx = np.where(fin)[0]
    tree = cKDTree(pts)
    dd, _ = tree.query(pts, k=2)
    nn_px = dd[:, 1]

    # Filter isolated, well-interior, bright unsaturated point-source STARS (Amendment 1: avoid AB > 21 galaxy pool!)
    sharp = cat["sharpness"].astype(float).values if "sharpness" in cat.columns else np.zeros(len(cat))
    f16_cat = cat["aper16_flux"].astype(float).values if "aper16_flux" in cat.columns else np.full(len(cat), np.nan)
    cands = []
    for j, idx in enumerate(fin_idx):
        if nn_px[j] < 24.0:
            continue
        if not (55.0 <= x[idx] <= img.shape[1] - 55.0 and 55.0 <= y[idx] <= img.shape[0] - 55.0):
            continue
        if snr[idx] < 45.0:
            continue
        ab_i = cu.abmag_from_njy(fl[idx])
        if not (16.5 <= ab_i <= 22.2):
            continue
        if np.isfinite(sharp[idx]) and not (-0.30 <= sharp[idx] <= 0.30):
            continue
        # Reject obvious extended galaxies at catalog level (aper16/aper04 > 1.45)
        if np.isfinite(f16_cat[idx]) and (f16_cat[idx] / fl[idx] > 1.45):
            continue
        cands.append(idx)

    # Fallback 1: high galactic latitude or crowded fields -> relax AB to 22.5 and nn_px down to 14 px (still strictly clipped by 0.85<=G14<=1.38!)
    if len(cands) < 12:
        for nn_min in (18.0, 14.0, 10.0):
            cands = []
            for j, idx in enumerate(fin_idx):
                if nn_px[j] < nn_min:
                    continue
                if not (55.0 <= x[idx] <= img.shape[1] - 55.0 and 55.0 <= y[idx] <= img.shape[0] - 55.0):
                    continue
                if snr[idx] < 25.0:
                    continue
                ab_i = cu.abmag_from_njy(fl[idx])
                if not (16.0 <= ab_i <= 22.5):
                    continue
                if np.isfinite(f16_cat[idx]) and (f16_cat[idx] / fl[idx] > 1.55):
                    continue
                cands.append(idx)
            if len(cands) >= 15:
                break

    # Sort by closeness to AB = 19.8 (unsaturated even in 300s f146, yet high S/N & star-dominated!)
    # and iterate until we collect 35 clean UNSATURATED stars (never slicing [:50] before checking DQ saturation!)
    ab_all = cu.abmag_from_njy(fl)
    cands = sorted(cands, key=lambda i: abs(ab_all[i] - 19.8))

    raw_stamps = []
    norm_stamps = []
    g_vals = []
    sp_vals = []
    scale_ratios = []
    for idx in cands:
        if len(raw_stamps) >= 40:
            break
        ext = extract_stamp(img, x[idx], y[idx])
        if ext is None:
            continue
        st, ix, iy = ext
        # Check DQ saturation in core r <= 3 px (bit 2 = SATURATED)
        if dq is not None:
            dq_sub = dq[int(iy) - HALF : int(iy) + HALF + 1, int(ix) - HALF : int(ix) + HALF + 1]
            if np.any((dq_sub[R_GRID <= 3.0] & 2) > 0):
                continue
        if not np.all(np.isfinite(st[R_GRID <= 5.0])):
            continue
        sky, ssig = clipped_sky(st)
        st0 = st - sky
        st_al, _, _ = recenter_stamp(st0, x[idx] - ix, y[idx] - iy, r_cen=4.0)
        f4, _ = circ_flux(st_al, 4.0)
        f14, _ = circ_flux(st_al, 14.0)
        if not (np.isfinite(f4) and f4 > 0 and np.isfinite(f14)):
            continue
        g14 = f14 / f4
        # Tight stellar locus filter (Amendment 1: eliminates compact galaxies & blended neighbors!)
        if not (0.85 <= g14 <= 1.38):
            continue
        sp0 = perp_width(st_al, 1.0, 0.0, 0.0)
        if not (np.isfinite(sp0) and 0.4 <= sp0 <= 2.2):
            continue
        raw_stamps.append(st_al)
        norm_stamps.append(st_al / f4)
        g_vals.append(g14)
        sp_vals.append(sp0)
        scale_ratios.append(fl[idx] / f4)

    if len(norm_stamps) < 5:
        raise RuntimeError(f"Only {len(norm_stamps)} clean PSF stars found on detector")

    # Two-pass iterative 2.5-sigma clip on BOTH G_14_4 and sig_perp to isolate pure point sources!
    keep = np.ones(len(g_vals), dtype=bool)
    g_arr = np.array(g_vals)
    sp_arr = np.array(sp_vals)
    for _ in range(2):
        if np.sum(keep) < 6:
            break
        gm, gs = float(np.median(g_arr[keep])), max(robust_sigma(g_arr[keep]), 0.015)
        sm, ss = float(np.median(sp_arr[keep])), max(robust_sigma(sp_arr[keep]), 0.04)
        new_keep = keep & (np.abs(g_arr - gm) <= 2.5 * gs) & (np.abs(sp_arr - sm) <= 2.5 * ss)
        if np.sum(new_keep) >= 5:
            keep = new_keep

    raw_stamps = [raw_stamps[i] for i in range(len(raw_stamps)) if keep[i]][:30]
    norm_stamps = [norm_stamps[i] for i in range(len(norm_stamps)) if keep[i]][:30]
    scale_ratios = [scale_ratios[i] for i in range(len(scale_ratios)) if keep[i]]
    psf0 = np.nanmedian(np.stack(norm_stamps, axis=0), axis=0)
    # Re-normalize PSF0 to unit flux inside r=4
    f4_p0, _ = circ_flux(psf0, 4.0)
    if f4_p0 > 0:
        psf0 /= f4_p0
    pix_to_njy = float(np.median(scale_ratios))
    return psf0, raw_stamps, pix_to_njy


def measure_one_target_on_image(
    img: np.ndarray,
    err: np.ndarray | None,
    dq: np.ndarray | None,
    wcs_obj,
    cat: pd.DataFrame,
    row: dict,
    psf0: np.ndarray,
    ctrl_stars: list[np.ndarray],
    pix_to_njy: float,
    save_stamp_prefix: str | None = None,
) -> dict:
    """Measure one moving target on an already-loaded L2 detector image with exact motion convolution."""
    ra_use = float(row["ra_obs"]) if pd.notna(row.get("ra_obs")) else float(row["ra_pred"])
    dec_use = float(row["dec_obs"]) if pd.notna(row.get("dec_obs")) else float(row["dec_pred"])
    tx, ty, J = get_wcs_jacobian_and_pix(wcs_obj, cat, ra_use, dec_use)

    exptime = float(row["exptime"])
    rate_e = float(row.get("rate_e", 0.0)) if pd.notna(row.get("rate_e")) else 0.0
    rate_n = float(row.get("rate_n", 0.0)) if pd.notna(row.get("rate_n")) else 0.0
    pa_anti_deg = float(row.get("pa_antisolar", row.get("pa_antisolar_approx", 0.0)))
    if not np.isfinite(pa_anti_deg):
        pa_anti_deg = 0.0

    # Exact intra-exposure pixel motion vector (dx, dy)
    dxi = rate_e * exptime / 3600.0
    deta = rate_n * exptime / 3600.0
    dpix = J @ np.array([dxi, deta])
    dx_mot, dy_mot = float(dpix[0]), float(dpix[1])
    L_px = math.hypot(dx_mot, dy_mot)
    if L_px > 1e-4:
        ux_mot, uy_mot = dx_mot / L_px, dy_mot / L_px
    else:
        ux_mot, uy_mot = 1.0, 0.0
    pa_negv_pix = math.atan2(-uy_mot, -ux_mot)

    # Anti-solar pixel angle
    anti_sky = np.array([math.sin(math.radians(pa_anti_deg)), math.cos(math.radians(pa_anti_deg))])
    anti_pix = J @ anti_sky
    pa_anti_pix = math.atan2(float(anti_pix[1]), float(anti_pix[0]))

    # Adaptive apertures per RULES.md
    r_in = max(4.0, 0.5 * L_px + 2.5)
    r_out = min(20.0, max(14.0, 0.5 * L_px + 10.0))
    sky_r1 = min(24.0, r_out + 4.5)
    sky_r2 = min(29.5, sky_r1 + 5.5)

    # Extract target stamp
    ext = extract_stamp(img, tx, ty)
    if ext is None:
        return {"status": "OFF_EDGE", "x_pix": tx, "y_pix": ty}
    st_raw, ix, iy = ext
    err_sub = err[int(iy) - HALF : int(iy) + HALF + 1, int(ix) - HALF : int(ix) + HALF + 1].astype(float) if err is not None else None
    dq_sub = dq[int(iy) - HALF : int(iy) + HALF + 1, int(ix) - HALF : int(ix) + HALF + 1] if dq is not None else None
    sat_core = bool(np.any((dq_sub[R_GRID <= 3.0] & 2) > 0)) if dq_sub is not None else False
    bad_core = bool(np.sum(~np.isfinite(st_raw[R_GRID <= 3.0])) > 2)

    sky_t, sky_sig_t = clipped_sky(st_raw, r1=sky_r1, r2=sky_r2)
    st0 = st_raw - sky_t
    # Recenter target onto its core centroid
    st_al, cen_dx, cen_dy = recenter_stamp(st0, tx - ix, ty - iy, r_cen=max(4.0, r_in))
    err_al = nd_shift(np.where(np.isfinite(err_sub), err_sub, 0.0), shift=(-cen_dy, -cen_dx), order=1, mode="nearest") if err_sub is not None else None
    # Offset between recentered centroid and input (tx, ty) in arcsec
    off_px = math.hypot(cen_dx - (tx - ix), cen_dy - (ty - iy))
    off_arcsec = off_px * cu.PIXEL_SCALE_ARCSEC

    # Build motion kernel & convolve P_0 and ALL control stars!
    kern = build_motion_kernel(dx_mot, dy_mot)
    psf_mot = fftconvolve(psf0, kern, mode="same") if kern.size > 1 else psf0.copy()
    f_in_p, _ = circ_flux(psf_mot, r_in)
    if f_in_p > 0:
        psf_mot /= f_in_p

    # Target aperture fluxes & growth indices
    f_in, e_in = circ_flux(st_al, r_in, err_al, sky_sig_t)
    f_out, e_out = circ_flux(st_al, r_out, err_al, sky_sig_t)
    f_4, e_4 = circ_flux(st_al, 4.0, err_al, sky_sig_t)
    f_8, e_8 = circ_flux(st_al, 8.0, err_al, sky_sig_t)
    f_16, e_16 = circ_flux(st_al, 16.0, err_al, sky_sig_t)

    snr_in = f_in / e_in if (e_in > 0 and np.isfinite(f_in)) else np.nan
    g_obj = f_out / f_in if (f_in > 0 and np.isfinite(f_out)) else np.nan
    g_16_4 = f_16 / f_4 if (f_4 > 0 and np.isfinite(f_16)) else np.nan
    # Propagate photometric uncertainty on G = (F_in + F_ann)/F_in = 1 + F_ann/F_in
    # Approximate independent annulus error: e_ann = sqrt(max(0, e_out^2 - e_in^2))
    e_ann = math.sqrt(max(0.0, e_out ** 2 - e_in ** 2))
    sig_g_phot = math.hypot(e_ann / f_in, (f_out - f_in) * e_in / (f_in ** 2)) if (f_in > 0 and np.isfinite(f_out)) else np.nan

    sp_obj = perp_width(st_al, ux_mot, uy_mot, L_px)
    resid_obj, alpha_obj, sdx, sdy = fit_and_subtract_psf(st_al, psf_mot, r_in)
    w_obj = measure_wedges(resid_obj, r_in + 1.0, min(25.0, r_out + 2.0), pa_anti_pix, pa_negv_pix)

    # Measure EVERY motion-convolved control star identically!
    ctrl_g = []
    ctrl_g16 = []
    ctrl_sp = []
    ctrl_w_anti = []
    ctrl_w_negv = []
    ctrl_w_perp = []
    ctrl_w_sun = []
    for cs in ctrl_stars:
        cs_m = fftconvolve(cs, kern, mode="same") if kern.size > 1 else cs.copy()
        # Scale control star to same core flux as target so PSF-subtraction residual scaling matches!
        fi_c, _ = circ_flux(cs_m, r_in)
        fo_c, _ = circ_flux(cs_m, r_out)
        f4_c, _ = circ_flux(cs_m, 4.0)
        f16_c, _ = circ_flux(cs_m, 16.0)
        if not (fi_c > 0 and np.isfinite(fo_c)):
            continue
        ctrl_g.append(fo_c / fi_c)
        if f4_c > 0 and np.isfinite(f16_c):
            ctrl_g16.append(f16_c / f4_c)
        ctrl_sp.append(perp_width(cs_m, ux_mot, uy_mot, L_px))
        # Normalized residual scaled to target flux for tail-wedge calibration
        cs_scaled = cs_m * (f_in / fi_c) if f_in > 0 else cs_m
        r_c, _, _, _ = fit_and_subtract_psf(cs_scaled, psf_mot, r_in)
        wc = measure_wedges(r_c, r_in + 1.0, min(25.0, r_out + 2.0), pa_anti_pix, pa_negv_pix)
        ctrl_w_anti.append(wc["sb_anti"])
        ctrl_w_negv.append(wc["sb_negv"])
        ctrl_w_perp.append(wc["sb_perp"])
        ctrl_w_sun.append(wc["sb_sun"])

    g_ctrl_med = float(np.nanmedian(ctrl_g)) if ctrl_g else np.nan
    g_ctrl_sig = max(robust_sigma(np.array(ctrl_g)), 0.015) if ctrl_g else np.nan
    dg_mot = g_obj - g_ctrl_med if (np.isfinite(g_obj) and np.isfinite(g_ctrl_med)) else np.nan
    tot_g_err = math.hypot(sig_g_phot, g_ctrl_sig) if (np.isfinite(sig_g_phot) and np.isfinite(g_ctrl_sig)) else np.nan
    z_g = dg_mot / tot_g_err if (np.isfinite(dg_mot) and tot_g_err > 0) else np.nan

    g16_ctrl_med = float(np.nanmedian(ctrl_g16)) if ctrl_g16 else np.nan
    dg_16_4 = g_16_4 - g16_ctrl_med if (np.isfinite(g_16_4) and np.isfinite(g16_ctrl_med)) else np.nan

    sp_ctrl_med = float(np.nanmedian(ctrl_sp)) if ctrl_sp else np.nan
    sp_ctrl_sig = max(robust_sigma(np.array(ctrl_sp)), 0.04) if ctrl_sp else np.nan
    dsp_mot = sp_obj - sp_ctrl_med if (np.isfinite(sp_obj) and np.isfinite(sp_ctrl_med)) else np.nan
    z_perp = dsp_mot / sp_ctrl_sig if (np.isfinite(dsp_mot) and sp_ctrl_sig > 0) else np.nan

    # Wedge Z-scores calibrated against sky noise + control-star residual scatter!
    def _wedge_z(val, n_pix, ctrl_list):
        if not np.isfinite(val) or n_pix < 5:
            return np.nan
        med_c = float(np.nanmedian(ctrl_list)) if ctrl_list else 0.0
        sig_c = robust_sigma(np.array(ctrl_list)) if ctrl_list else 0.0
        if not np.isfinite(sig_c):
            sig_c = 0.0
        sig_sky_w = sky_sig_t / math.sqrt(max(1.0, float(n_pix))) if np.isfinite(sky_sig_t) else 0.0
        denom = math.hypot(sig_sky_w, sig_c)
        return (val - med_c) / denom if denom > 0 else np.nan

    z_anti = _wedge_z(w_obj["sb_anti"], w_obj["n_anti"], ctrl_w_anti)
    z_negv = _wedge_z(w_obj["sb_negv"], w_obj["n_negv"], ctrl_w_negv)
    z_perp_w = _wedge_z(w_obj["sb_perp"], w_obj["n_perp"], ctrl_w_perp)
    z_sun_w = _wedge_z(w_obj["sb_sun"], w_obj["n_sun"], ctrl_w_sun)

    # Also compute control-star false-positive stats for THIS exact motion kernel!
    ctrl_z_g = [(gc - g_ctrl_med) / g_ctrl_sig for gc in ctrl_g]
    n_ctrl_fp_c2a = sum(1 for gc, spc in zip(ctrl_g, ctrl_sp) if (gc - g_ctrl_med) >= 0.15 and ((gc - g_ctrl_med) / g_ctrl_sig) >= 5.0 and (spc - sp_ctrl_med) >= 0.15)

    # Flux in nJy & Af*rho (cm)
    f_in_njy = f_in * pix_to_njy
    f_out_njy = f_out * pix_to_njy
    f_8_njy = f_8 * pix_to_njy
    ab_in = cu.abmag_from_njy(f_in_njy) if f_in_njy > 0 else np.nan
    ab_out = cu.abmag_from_njy(f_out_njy) if f_out_njy > 0 else np.nan

    # Excess coma flux in annulus (f_out - f_in * g_ctrl_med)
    # Note: for a 1/r coma, the integrated flux inside r_out is proportional to r_out, so
    # F_ann(r_in..r_out) = F_coma(r_out) * (1 - r_in/r_out) => F_coma(r_out) = F_ann / (1 - r_in/r_out)
    frac_ann = max(0.2, 1.0 - r_in / r_out)
    f_ann_excess_njy = (f_out - f_in * g_ctrl_med) * pix_to_njy if np.isfinite(g_ctrl_med) else np.nan
    e_ann_excess_njy = (f_in * tot_g_err) * pix_to_njy if (f_in > 0 and np.isfinite(tot_g_err)) else np.nan
    f_coma_tot_njy = f_ann_excess_njy / frac_ann if np.isfinite(f_ann_excess_njy) else np.nan
    e_coma_tot_njy = e_ann_excess_njy / frac_ann if np.isfinite(e_ann_excess_njy) else np.nan

    r_h = float(row.get("r_h_au", np.nan))
    delta = float(row.get("delta_au", np.nan))
    rho_as = r_out * cu.PIXEL_SCALE_ARCSEC
    filt = str(row["filt"]).lower()
    afrho_meas = cu.afrho_cm(f_coma_tot_njy, filt, r_h, delta, rho_as) if (np.isfinite(f_coma_tot_njy) and f_coma_tot_njy > 0 and np.isfinite(r_h) and np.isfinite(delta)) else 0.0
    afrho_ul5 = cu.afrho_cm(5.0 * e_coma_tot_njy, filt, r_h, delta, rho_as) if (np.isfinite(e_coma_tot_njy) and e_coma_tot_njy > 0 and np.isfinite(r_h) and np.isfinite(delta)) else np.nan

    # Evaluate frozen C2 cut
    pass_c2a = bool(np.isfinite(dg_mot) and dg_mot >= 0.15 and np.isfinite(z_g) and z_g >= 5.0 and np.isfinite(dsp_mot) and dsp_mot >= 0.15 and np.isfinite(z_perp) and z_perp >= 3.0)
    max_tail_z = np.nanmax([z_anti, z_negv]) if (np.isfinite(z_anti) or np.isfinite(z_negv)) else np.nan
    max_ctrl_w_z = np.nanmax([z_perp_w, z_sun_w]) if (np.isfinite(z_perp_w) or np.isfinite(z_sun_w)) else 0.0
    pass_c2b = bool(np.isfinite(max_tail_z) and max_tail_z >= 5.0 and (max_tail_z - max_ctrl_w_z) >= 3.0)

    if save_stamp_prefix:
        np.savez_compressed(
            STAMP_DIR / f"{save_stamp_prefix}.npz",
            stamp=st_al.astype(np.float32),
            psf_mot=(alpha_obj * psf_mot).astype(np.float32),
            resid=resid_obj.astype(np.float32),
            meta=json.dumps({
                "r_in": r_in, "r_out": r_out, "L_px": L_px,
                "dx_mot": dx_mot, "dy_mot": dy_mot,
                "pa_anti_pix": pa_anti_pix, "pa_negv_pix": pa_negv_pix,
                "sky_sig": sky_sig_t, "pix_to_njy": pix_to_njy,
                "dG_mot": dg_mot, "Z_G": z_g, "Z_perp": z_perp,
                "Z_anti": z_anti, "Z_negv": z_negv, "Z_perp_w": z_perp_w, "Z_sun_w": z_sun_w,
            }),
        )

    return {
        "status": "OK",
        "x_pix": round(tx, 2),
        "y_pix": round(ty, 2),
        "cen_off_arcsec": round(off_arcsec, 3),
        "sat_core": sat_core,
        "bad_core": bad_core,
        "L_trail_px": round(L_px, 2),
        "r_in_px": round(r_in, 2),
        "r_out_px": round(r_out, 2),
        "n_ctrl_stars": len(ctrl_g),
        "n_ctrl_fp_c2a": int(n_ctrl_fp_c2a),
        "pix_to_njy": round(pix_to_njy, 3),
        "snr_in": round(snr_in, 1) if np.isfinite(snr_in) else np.nan,
        "ab_in": round(ab_in, 3) if np.isfinite(ab_in) else np.nan,
        "ab_out": round(ab_out, 3) if np.isfinite(ab_out) else np.nan,
        "G_obj": round(g_obj, 4) if np.isfinite(g_obj) else np.nan,
        "G_ctrl_med": round(g_ctrl_med, 4) if np.isfinite(g_ctrl_med) else np.nan,
        "G_ctrl_sig": round(g_ctrl_sig, 4) if np.isfinite(g_ctrl_sig) else np.nan,
        "dG_mot": round(dg_mot, 4) if np.isfinite(dg_mot) else np.nan,
        "Z_G": round(z_g, 2) if np.isfinite(z_g) else np.nan,
        "G_16_4": round(g_16_4, 4) if np.isfinite(g_16_4) else np.nan,
        "dG_16_4": round(dg_16_4, 4) if np.isfinite(dg_16_4) else np.nan,
        "sig_perp_obj": round(sp_obj, 3) if np.isfinite(sp_obj) else np.nan,
        "sig_perp_ctrl": round(sp_ctrl_med, 3) if np.isfinite(sp_ctrl_med) else np.nan,
        "dsig_perp": round(dsp_mot, 3) if np.isfinite(dsp_mot) else np.nan,
        "Z_perp": round(z_perp, 2) if np.isfinite(z_perp) else np.nan,
        "Z_anti": round(z_anti, 2) if np.isfinite(z_anti) else np.nan,
        "Z_negv": round(z_negv, 2) if np.isfinite(z_negv) else np.nan,
        "Z_perp_w": round(z_perp_w, 2) if np.isfinite(z_perp_w) else np.nan,
        "Z_sun_w": round(z_sun_w, 2) if np.isfinite(z_sun_w) else np.nan,
        "afrho_meas_cm": round(afrho_meas, 2) if np.isfinite(afrho_meas) else np.nan,
        "afrho_ul5_cm": round(afrho_ul5, 2) if np.isfinite(afrho_ul5) else np.nan,
        "pass_C2a": pass_c2a,
        "pass_C2b": pass_c2b,
        "pass_C2": bool(pass_c2a or pass_c2b),
    }


def run_synthetic_injections(img: np.ndarray, err: np.ndarray | None, dq: np.ndarray | None, cat: pd.DataFrame, psf0: np.ndarray, ctrl_stars: list[np.ndarray], pix_to_njy: float, filt: str, exptime: float, n_trials_per_cell: int = 8) -> pd.DataFrame:
    """Inject synthetic point nucleus + 1/r steady-state coma (convolved with P_0 * K_v)
    directly into real empty-sky regions of this Roman detector frame!
    Grid: Af*rho in {0, 1, 3, 10, 30, 100} cm, nucleus AB in {17, 19, 21, 23},
          sky rate v in {0, 20, 40} arcsec/hr, reference geometry r_h=2.5 au, delta=2.0 au.
    """
    print(f"[inject] Running synthetic 1/r coma injections into real {filt} Roman detector background...", flush=True)
    # Find 100 clean empty-sky coordinates (>= 35 px from any catalog source & >= 60 px from edges)
    xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
    yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
    pts = np.column_stack([cat[xc].astype(float).values, cat[yc].astype(float).values])
    pts = pts[np.all(np.isfinite(pts), axis=1)]
    tree = cKDTree(pts)
    rng = np.random.default_rng(20261212)
    empty_stamps = []
    for _ in range(3000):
        rx = float(rng.uniform(80, img.shape[1] - 80))
        ry = float(rng.uniform(80, img.shape[0] - 80))
        dd, _ = tree.query([rx, ry], k=1)
        if dd < 35.0:
            continue
        ext = extract_stamp(img, rx, ry)
        if ext is None:
            continue
        st, ix, iy = ext
        if dq is not None:
            dqs = dq[int(iy) - HALF : int(iy) + HALF + 1, int(ix) - HALF : int(ix) + HALF + 1]
            if np.any((dqs[R_GRID <= 16.0] & 3) > 0):
                continue
        if not np.all(np.isfinite(st)):
            continue
        sky, ssig = clipped_sky(st)
        # Ensure genuinely empty sky (no uncatalogued bright source inside r<=16)
        if np.nanmax(st[R_GRID <= 16.0] - sky) > 6.0 * ssig:
            continue
        es = err[int(iy) - HALF : int(iy) + HALF + 1, int(ix) - HALF : int(ix) + HALF + 1].astype(float) if err is not None else None
        empty_stamps.append((st - sky, es, ssig))
        if len(empty_stamps) >= 80:
            break
    print(f"  found {len(empty_stamps)} clean empty-sky Roman detector stamps", flush=True)

    # Precompute 1/r coma template (smoothed at r=0.5 px core, truncated at r=28 px), convolved with PSF0
    r_eff = np.hypot(DX_GRID, DY_GRID)
    coma_raw = np.where(r_eff <= 28.0, 1.0 / np.maximum(0.5, r_eff), 0.0)
    coma_psf0 = fftconvolve(coma_raw, psf0, mode="same")
    # Normalize coma_psf0 so total flux inside r_ref = 14 px equals 1.0 (corresponding to rho = 14*0.11 = 1.54 arcsec)
    f14_c0, _ = circ_flux(coma_psf0, 14.0)
    coma_psf0 /= f14_c0

    r_h_ref, delta_ref = 2.5, 2.0
    rho_ref_as = 14.0 * cu.PIXEL_SCALE_ARCSEC

    rows = []
    for rate_as_hr in (0.0, 20.0, 40.0):
        L_px = rate_as_hr * exptime / 3600.0 / cu.PIXEL_SCALE_ARCSEC
        kern = build_motion_kernel(L_px, 0.0)
        psf_mot = fftconvolve(psf0, kern, mode="same") if kern.size > 1 else psf0.copy()
        coma_mot = fftconvolve(coma_psf0, kern, mode="same") if kern.size > 1 else coma_psf0.copy()
        r_in = max(4.0, 0.5 * L_px + 2.5)
        r_out = min(20.0, max(14.0, 0.5 * L_px + 10.0))
        f_in_pm, _ = circ_flux(psf_mot, r_in)
        psf_mot_norm = psf_mot / f_in_pm
        # Control star stats for this velocity
        ctrl_g, ctrl_sp = [], []
        for cs in ctrl_stars:
            csm = fftconvolve(cs, kern, mode="same") if kern.size > 1 else cs.copy()
            fi, _ = circ_flux(csm, r_in)
            fo, _ = circ_flux(csm, r_out)
            if fi > 0 and np.isfinite(fo):
                ctrl_g.append(fo / fi)
                ctrl_sp.append(perp_width(csm, 1.0, 0.0, L_px))
        g_ctrl_med = float(np.median(ctrl_g))
        g_ctrl_sig = max(robust_sigma(np.array(ctrl_g)), 0.015)
        sp_ctrl_med = float(np.median(ctrl_sp))
        sp_ctrl_sig = max(robust_sigma(np.array(ctrl_sp)), 0.04)

        for ab_nuc in (17.0, 19.0, 21.0, 23.0):
            f_nuc_pix = cu.njy_from_abmag(ab_nuc) / pix_to_njy
            # Note: psf0 has unit flux in r=4, so scale psf_mot by f_nuc_pix * (f4_psf0 / sum_psf0)?
            # Wait: f_nuc_pix is total r=4 nucleus flux, which is preserved under convolution at r_in!
            for afrho in (0.0, 1.0, 3.0, 10.0, 30.0, 100.0):
                f_coma14_njy = cu.coma_flux_njy_from_afrho(afrho, filt, r_h_ref, delta_ref, rho_ref_as)
                f_coma14_pix = f_coma14_njy / pix_to_njy

                n_det = 0
                n_pass = 0
                dgs, zgs, zps = [], [], []
                for tr in range(n_trials_per_cell):
                    bg, es, ssig = empty_stamps[(tr * 7 + int(afrho) + int(ab_nuc)) % len(empty_stamps)]
                    syn = bg + f_nuc_pix * psf_mot_norm + f_coma14_pix * coma_mot
                    # Add Poisson photon noise approximation from injected signal? Already dominated by Roman read/sky noise at AB>=19;
                    # add approximate sqrt(signal) variance via effective gain ~1.5 e-/pix-unit -> conservative
                    sky_s, ssig_s = clipped_sky(syn, r1=min(24.0, r_out + 4.5), r2=min(29.5, r_out + 9.5))
                    syn0 = syn - sky_s
                    fi, ei = circ_flux(syn0, r_in, es, ssig_s)
                    fo, eo = circ_flux(syn0, r_out, es, ssig_s)
                    snr = fi / ei if ei > 0 else 0.0
                    if snr >= 15.0:
                        n_det += 1
                    g = fo / fi if fi > 0 else np.nan
                    dg = g - g_ctrl_med
                    ea = math.sqrt(max(0.0, eo ** 2 - ei ** 2))
                    sgp = math.hypot(ea / fi, (fo - fi) * ei / (fi ** 2)) if fi > 0 else np.nan
                    zg = dg / math.hypot(sgp, g_ctrl_sig) if np.isfinite(sgp) else np.nan
                    sp = perp_width(syn0, 1.0, 0.0, L_px)
                    dsp = sp - sp_ctrl_med
                    zp = dsp / sp_ctrl_sig
                    if snr >= 15.0 and dg >= 0.15 and zg >= 5.0 and dsp >= 0.15 and zp >= 3.0:
                        n_pass += 1
                    dgs.append(dg)
                    zgs.append(zg)
                    zps.append(zp)
                rows.append({
                    "filt": filt,
                    "exptime_s": round(exptime, 1),
                    "rate_as_hr": rate_as_hr,
                    "L_trail_px": round(L_px, 2),
                    "r_h_au": r_h_ref,
                    "delta_au": delta_ref,
                    "ab_nuc": ab_nuc,
                    "afrho_cm": afrho,
                    "n_trials": n_trials_per_cell,
                    "n_snr15": n_det,
                    "n_pass_C2a": n_pass,
                    "rec_frac": round(n_pass / n_trials_per_cell, 3),
                    "dG_med": round(float(np.nanmedian(dgs)), 4),
                    "Z_G_med": round(float(np.nanmedian(zgs)), 2),
                    "Z_perp_med": round(float(np.nanmedian(zps)), 2),
                })
    return pd.DataFrame(rows)


def process_target_table(df: pd.DataFrame, out_csv: pathlib.Path, save_stamps: bool = True, run_inject_on_first: bool = False) -> pd.DataFrame:
    """Group targets by (prog, exp, det, filt), download each L2 `_cal.asdf` once, measure, delete immediately."""
    results = []
    inj_done = False

    grouped = df.groupby(["prog", "exp", "det", "filt"], sort=False)
    n_groups = len(grouped)
    print(f"[engine] Processing {len(df)} target-exposures across {n_groups} unique L2 _cal.asdf frames...", flush=True)

    for g_i, ((prog, exp, det, filt), grp) in enumerate(grouped, 1):
        cu.wait_for_load_gate(25.5, label=f"coma_{g_i}/{n_groups}")
        det_s = str(det).lower()
        if not det_s.startswith("wfi"):
            det_s = f"wfi{int(det_s):02d}"
        filt_l = str(filt).lower()
        stem = f"{exp}_{det_s}_{filt_l}"
        cal_key = f"roman/public/{int(prog):04d}/L2/{stem}_cal.asdf"
        cal_path = TMP_CAL / f"{stem}_cal.asdf"

        cat = fetch_l4_cat(int(prog), str(exp), det_s, filt_l)
        if cat is None or len(cat) < 10:
            print(f"  [{g_i}/{n_groups}] {stem}: missing L4 catalog, skipping {len(grp)} targets", flush=True)
            continue

        print(f"  [{g_i}/{n_groups}] {stem}: downloading L2 cal for {len(grp)} target(s)...", flush=True)
        try:
            cu.fetch_roman_fast(cal_key, cal_path, retries=3, timeout=300)
            with asdf.open(str(cal_path)) as af:
                ro = af["roman"]
                img = np.asarray(ro["data"], dtype=np.float32)
                err = np.asarray(ro["err"], dtype=np.float32) if "err" in ro else None
                dq = np.asarray(ro["dq"], dtype=np.uint32) if "dq" in ro else None
                wcs_obj = ro["meta"].get("wcs", None)
        except Exception as exc:
            print(f"  [ERROR] {stem}: {exc}", flush=True)
            if cal_path.exists():
                cal_path.unlink(missing_ok=True)
            continue
        finally:
            # ALWAYS delete the 207 MB L2 _cal.asdf immediately after loading into RAM!
            if cal_path.exists():
                cal_path.unlink(missing_ok=True)

        # Build empirical local field-star PSF once per detector-exposure!
        med_flux = float(grp["flux_ap04_njy"].median()) if "flux_ap04_njy" in grp.columns and grp["flux_ap04_njy"].notna().any() else None
        try:
            psf0, ctrl_stars, pix_to_njy = build_local_psf(img, dq, cat, target_flux_njy=med_flux)
        except Exception as exc:
            print(f"  [WARN] {stem}: PSF build failed: {exc}", flush=True)
            continue

        if run_inject_on_first and not inj_done:
            expt = float(grp["exptime"].iloc[0])
            inj_df = run_synthetic_injections(img, err, dq, cat, psf0, ctrl_stars, pix_to_njy, filt_l, expt, n_trials_per_cell=10)
            inj_df.to_csv(WORK / f"synthetic_injections_{filt_l}.csv", index=False)
            inj_done = True

        for _, row_s in grp.iterrows():
            rd = row_s.to_dict()
            t_label = str(rd.get("target_id", rd.get("name", "obj"))).replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
            spref = f"{t_label}_{stem}" if save_stamps else None
            try:
                meas = measure_one_target_on_image(img, err, dq, wcs_obj, cat, rd, psf0, ctrl_stars, pix_to_njy, save_stamp_prefix=spref)
            except Exception as exc:
                meas = {"status": f"ERR:{str(exc)[:60]}"}
            out_row = dict(rd)
            out_row.update(meas)
            results.append(out_row)
            if meas.get("status") == "OK":
                flag = " *** PASS_C2 ***" if meas.get("pass_C2") else ""
                print(
                    f"    -> {rd.get('name', t_label)}: S/N={meas['snr_in']} L={meas['L_trail_px']}px "
                    f"dG={meas['dG_mot']:+.3f} (Z_G={meas['Z_G']:+.1f}) Z_perp={meas['Z_perp']:+.1f} "
                    f"Z_anti={meas['Z_anti']:+.1f} Z_negv={meas['Z_negv']:+.1f} "
                    f"Z_perpW={meas['Z_perp_w']:+.1f} Z_sunW={meas['Z_sun_w']:+.1f} "
                    f"Afrho_UL5={meas['afrho_ul5_cm']}cm{flag}",
                    flush=True,
                )

        # Free memory explicitly before next L2 frame
        del img, err, dq
        # Save incremental progress every 5 frames
        if g_i % 5 == 0 or g_i == n_groups:
            pd.DataFrame(results).to_csv(out_csv, index=False)

    res_df = pd.DataFrame(results)
    res_df.to_csv(out_csv, index=False)
    return res_df


def run_positive_control_r4() -> pd.DataFrame:
    """Blind positive-control test on known active comet C/2024 R4 (PANSTARRS)
    (Prog 1087, r0108702036001001016_0001 wfi18 f146 & r0108702036001001017_0002 wfi16 f146).
    Excluded from new claims; validates our motion-convolved coma & tail-wedge pipeline!
    """
    print("\n=== BLIND POSITIVE CONTROL: C/2024 R4 (PANSTARRS) ===", flush=True)
    cases = [
        (1087, "r0108702036001001016_0001", "wfi18", "f146"),
        (1087, "r0108702036001001017_0002", "wfi16", "f146"),
    ]
    rows = []
    for prog, exp, det, filt in cases:
        wcs_key = f"roman/public/{prog:04d}/L2/{exp}_{det}_{filt}_wcs.asdf"
        wcs_loc = WORK / "wcs_cache" / f"{exp}_{det}_{filt}_wcs.asdf"
        cu.fetch_roman_file(wcs_key, wcs_loc)
        meta = cu.roman_helio_from_wcs(wcs_loc)
        hz = cu.horizons_sun_state("C/2024 R4", meta["mjd_tdb"])
        if hz is None:
            raise RuntimeError("Failed Horizons query for positive control C/2024 R4")
        ap = cu.apparent_from_state(hz[0], hz[1], meta["mjd_tdb"], meta["mjd_tdb"], meta["R_au"], meta["V_aud"])
        rows.append({
            "target_id": "POSCTRL_C2024R4",
            "name": "C/2024 R4 (PANSTARRS) [POSITIVE CONTROL]",
            "channel": "POSITIVE_CONTROL",
            "prog": prog, "exp": exp, "det": det, "filt": filt,
            "exptime": meta["exptime"], "mjd_mid": meta["mjd_mid"],
            "ra_pred": ap["ra"], "dec_pred": ap["dec"],
            "ra_obs": ap["ra"], "dec_obs": ap["dec"],
            "rate_e": ap["rate_e"], "rate_n": ap["rate_n"], "rate_tot": ap["rate_tot"],
            "pa_motion": ap["pa_motion"], "pa_antisolar": ap["pa_antisolar"],
            "r_h_au": ap["r_h_au"], "delta_au": ap["delta_au"],
        })
    df_r4 = pd.DataFrame(rows)
    return process_target_table(df_r4, WORK / "posctrl_C2024R4_measurements.csv", save_stamps=True, run_inject_on_first=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--posctrl", action="store_true", help="Run C/2024 R4 blind positive control")
    ap.add_argument("--targets", type=str, help="CSV of targets to measure")
    ap.add_argument("--out", type=str, default=str(WORK / "coma_measurements.csv"))
    ap.add_argument("--inject-first", action="store_true", help="Run synthetic 1/r coma injections on the first L2 frame")
    ap.add_argument("--no-stamps", action="store_true")
    a = ap.parse_args()

    if a.posctrl:
        run_positive_control_r4()
    if a.targets:
        df = pd.read_csv(a.targets)
        process_target_table(df, pathlib.Path(a.out), save_stamps=not a.no_stamps, run_inject_on_first=a.inject_first)


if __name__ == "__main__":
    main()
