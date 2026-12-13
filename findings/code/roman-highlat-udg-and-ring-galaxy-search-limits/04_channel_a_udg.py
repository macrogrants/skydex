#!/usr/bin/env python3
"""Step 04: Channel A — Uncatalogued Ultra-Diffuse Galaxies (UDGs) & LSB Dwarf Galaxies Search.

Implements all frozen pre-registered rules A1–A6 (`agy/gal_lsb_ring/work/RULES.md`, frozen 2026-12-12T12:20:00Z)
identically across:
  1. `real`  : compact-source-masked `0.44"/px` L3 projection mosaics (`b8_det`, `b8_c1`, `b8_c2`)
  2. `neg`   : sign-flipped background-subtracted L3 mosaics `-(b8 - bg)` across all 3 bands (empirical artefact control)
  3. `inj`   : 2D synthetic Sérsic UDG pixel injections (`inj8_det`, `inj8_c1`, `inj8_c2`) added at full `0.055"/px`
               resolution BEFORE compact-source masking and background subtraction!

Also evaluates blind positive-control recovery of known catalogued SMUDGes UDGs, DES Y3 LSBGs, Fornax FDS dwarfs,
UNGC, HyperLEDA, and 2MASS XSC galaxies inside the searched sky-cell mosaics.

Usage:
  .venv/bin/python agy/gal_lsb_ring/code/04_channel_a_udg.py <field_tag> [<field_tag> ...]
  .venv/bin/python agy/gal_lsb_ring/code/04_channel_a_udg.py --all
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import glob
import json
import math
import pathlib
import sys
import time
import warnings

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage as ndi
from scipy import optimize, special

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(HERE))

from agy_lib import ang_sep_arcsec, VISIT_INDEX_CSV, wait_for_load_gate
import l3_stream as l3s
import importlib
s03 = importlib.import_module("03_stream_cells")

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"
MASK_DIR = WORK_DIR / "masks"
OUT_BASE = WORK_DIR / "channel_a"
OUT_BASE.mkdir(parents=True, exist_ok=True)

NB8 = 600
PIX8 = 0.44  # arcsec per 8x8 binned pixel
KERN_AS = [1.0, 2.2, 4.5]  # Frozen RULES.md Rule A1 matched-filter scales (arcsec)

SB24_MJYSR = float(l3s.ab_sb_to_mjysr(24.0))
SB205_MJYSR = float(l3s.ab_sb_to_mjysr(20.5))


def proj_wcs8(prow: dict, ixmin: int, iymin: int) -> WCS:
    """Exact TAN WCS of 0.44"/px projection mosaic whose (0,0) is first core block of cell (ixmin, iymin)."""
    x0 = (50 - ixmin) * 4800 + 2499.5 - 96.0
    y0 = (50 - iymin) * 4800 + 2499.5 - 96.0
    w = WCS(naxis=2)
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    w.wcs.crval = [float(prow["ra_proj"]), float(prow["dec_proj"])]
    w.wcs.crpix = [(x0 + 0.5) / 8.0 + 0.5, (y0 + 0.5) / 8.0 + 0.5]
    s = float(prow["pixel_scale"]) * 8.0
    w.wcs.cd = [[-s, 0.0], [0.0, s]]
    return w


def fill_nearest(a: np.ndarray) -> np.ndarray:
    bad = ~np.isfinite(a)
    if not bad.any():
        return a
    if bad.all():
        return np.zeros_like(a)
    idx = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True)
    return a[tuple(idx)]


def large_scale_bg(img: np.ndarray) -> np.ndarray:
    """Frozen RULES.md Section 2.3: 77.4" background (16x16 blocks of 0.44" = 7.04", 11x11 median filter)."""
    ny, nx = img.shape
    n16y, n16x = -(-ny // 16), -(-nx // 16)
    if (n16y * 16, n16x * 16) != (ny, nx):
        pad = np.full((n16y * 16, n16x * 16), np.nan, dtype=np.float32)
        pad[:ny, :nx] = img
        work = pad
    else:
        work = img
    reshaped = work.reshape(n16y, 16, n16x, 16).transpose(0, 2, 1, 3).reshape(n16y, n16x, 256)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b = np.nanmedian(reshaped, axis=2)
    nfin = np.isfinite(reshaped).sum(axis=2)
    b[nfin < 32] = np.nan
    bf = ndi.median_filter(fill_nearest(b), size=11, mode="nearest")
    return ndi.zoom(bf, 16.0, order=1, mode="nearest", grid_mode=True)[:ny, :nx].astype(np.float32)


def build_snr_cube(res: np.ndarray, wgt: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """Compute 3-scale matched-filter S/N cube on 0.44"/px residual mosaic (local 3' tile MAD noise)."""
    w_eff = np.where(np.isfinite(res), wgt.astype(np.float32), 0.0)
    v = np.where(np.isfinite(res), res, 0.0) * w_eff
    out_snr = []
    out_cov = []

    # 1-sigma surface-brightness depth per 0.44" block
    fin_r = res[w_eff >= 0.5]
    sig_blk = float(1.4826 * np.median(np.abs(fin_r[::5] - np.median(fin_r[::5])))) if fin_r.size > 1000 else np.nan
    sb_1sig_044 = float(l3s.mjysr_to_ab_sb(sig_blk)) if np.isfinite(sig_blk) and sig_blk > 0 else np.nan

    for ks in KERN_AS:
        s_px = ks / PIX8
        num = ndi.gaussian_filter(v, s_px, mode="constant", truncate=3.0)
        den = ndi.gaussian_filter(w_eff, s_px, mode="constant", truncate=3.0)
        # Exact matched-filter variance normalization (Amendment A-A1): Var(num/den) ~ 1/den -> S/N ~ (num/den)*sqrt(den) = num/sqrt(den)
        sm = np.where(den > 0.30, num / np.sqrt(np.maximum(den, 1e-6)), np.nan)

        # Local scatter in ~3 arcmin tiles (410 x 0.44" = 180.4")
        T = 410
        ny, nx = sm.shape
        ty, tx = max(1, ny // T), max(1, nx // T)
        sig_grid = np.full((ty, tx), np.nan, dtype=np.float32)
        for i in range(ty):
            for j in range(tx):
                tile = sm[i * ny // ty : (i + 1) * ny // ty, j * nx // tx : (j + 1) * nx // tx]
                tile = tile[np.isfinite(tile)]
                if tile.size > 2500:
                    m = float(np.median(tile))
                    sig_grid[i, j] = float(1.4826 * np.median(np.abs(tile - m)))
        if not np.isfinite(sig_grid).any():
            out_snr.append(np.full(sm.shape, np.nan, dtype=np.float32))
            out_cov.append(den.astype(np.float32))
            continue
        sig_filled = fill_nearest(sig_grid)
        if ty > 1 or tx > 1:
            sig_full = ndi.zoom(sig_filled, (ny / ty, nx / tx), order=1, mode="nearest", grid_mode=True)[:ny, :nx]
        else:
            sig_full = np.full(sm.shape, sig_filled[0, 0], dtype=np.float32)
        out_snr.append((sm / np.maximum(sig_full, 1e-9)).astype(np.float32))
        out_cov.append(den.astype(np.float32))
    return np.stack(out_snr, axis=0), np.stack(out_cov, axis=0), sb_1sig_044


def detect_peaks_snr(snr_cube: np.ndarray, thr_trig: float = 6.0) -> pd.DataFrame:
    best = np.nanmax(np.where(np.isfinite(snr_cube), snr_cube, -99.0), axis=0)
    lab6, n6 = ndi.label(best >= thr_trig)
    if n6 == 0:
        return pd.DataFrame(columns=["x", "y", "snr", "kbest", "snr0", "snr1", "snr2", "npix6", "npix3"])
    # Also measure connected area above 3 sigma containing each peak
    lab3, _ = ndi.label(best >= 3.0)
    sizes3 = np.bincount(lab3.ravel())
    pos = ndi.maximum_position(best, lab6, np.arange(1, n6 + 1))
    npx6 = ndi.sum(np.ones_like(best), lab6, np.arange(1, n6 + 1))
    rows = []
    for (y, x), a6 in zip(pos, npx6):
        yi, xi = int(y), int(x)
        s = snr_cube[:, yi, xi]
        l3_id = int(lab3[yi, xi])
        a3 = int(sizes3[l3_id]) if l3_id > 0 else int(a6)
        rows.append({
            "x": xi,
            "y": yi,
            "snr": float(np.nanmax(s)),
            "kbest": int(np.nanargmax(s)),
            "snr0": float(s[0]),
            "snr1": float(s[1]),
            "snr2": float(s[2]),
            "npix6": int(a6),
            "npix3": a3,
        })
    df = pd.DataFrame(rows).sort_values("snr", ascending=False).reset_index(drop=True)
    # De-blend within 8.0 arcsec (18.2 blocks)
    keep = np.ones(len(df), dtype=bool)
    xs = df["x"].values.astype(float)
    ys = df["y"].values.astype(float)
    rad_px = 8.0 / PIX8
    for i in range(len(df)):
        if not keep[i]:
            continue
        close = (np.hypot(xs - xs[i], ys - ys[i]) < rad_px) & (np.arange(len(df)) > i)
        keep[close] = False
    return df[keep].reset_index(drop=True)


def sample_conf_snr(snr_conf: np.ndarray, ks: np.ndarray, xs: np.ndarray, ys: np.ndarray, rad_blk: int = 5) -> np.ndarray:
    """Max S/N within 2.2" (5 blocks) at matched kernel in confirmation filter."""
    ny, nx = snr_conf.shape[1:]
    out = np.full(len(xs), np.nan, dtype=np.float32)
    for i, (k, x, y) in enumerate(zip(ks, xs, ys)):
        xi, yi, ki = int(round(x)), int(round(y)), int(k)
        if xi < 0 or yi < 0 or xi >= nx or yi >= ny:
            continue
        sub = snr_conf[ki, max(0, yi - rad_blk) : yi + rad_blk + 1, max(0, xi - rad_blk) : xi + rad_blk + 1]
        if np.isfinite(sub).any():
            out[i] = float(np.nanmax(sub))
    return out


def star_exclusion_radius(g_mag: np.ndarray) -> np.ndarray:
    """Frozen RULES.md Rule A4 Gaia bright-star radial halo mask."""
    return np.select(
        [g_mag < 8.0, g_mag < 10.0, g_mag < 12.0, g_mag < 14.0, g_mag < 16.5],
        [180.0, 100.0, 50.0, 25.0, 12.0],
        0.0,
    )


def bn_sersic(n: float | np.ndarray):
    return 2.0 * n - 1.0 / 3.0 + 4.0 / (405.0 * n) + 46.0 / (25515.0 * n * n)


def sersic_2d_subpix(p, yy: np.ndarray, xx: np.ndarray) -> np.ndarray:
    """Fast 2D Sérsic evaluator on 0.44"/px grid (2x2 sub-pixel inside r < 2.5 px core, 1x1 outside)."""
    x0, y0, lie, lre, n, q, pa, bk = p
    c, s = math.cos(pa), math.sin(pa)
    b = bn_sersic(n)
    re = 10.0 ** lre
    inv_n = 1.0 / n
    dx0 = xx - x0
    dy0 = yy - y0
    u = dx0 * c + dy0 * s
    v = (-dx0 * s + dy0 * c) / q
    r0 = np.hypot(u, v)
    out = np.exp(-b * ((np.maximum(r0, 1e-3) / re) ** inv_n - 1.0))
    core = (np.abs(dx0) < 2.5) & (np.abs(dy0) < 2.5)
    if core.any():
        dxc = dx0[core]
        dyc = dy0[core]
        acc = 0.0
        for sx in (-0.25, 0.25):
            for sy in (-0.25, 0.25):
                uc = (dxc + sx) * c + (dyc + sy) * s
                vc = (-(dxc + sx) * s + (dyc + sy) * c) / q
                acc = acc + np.exp(-b * ((np.maximum(np.hypot(uc, vc), 1e-3) / re) ** inv_n - 1.0))
        out[core] = acc * 0.25
    return (10.0 ** lie) * out + bk


def fit_sersic_2d(img: np.ndarray, wgt: np.ndarray, x0: float, y0: float, kern_as: float) -> dict | None:
    """Weighted 2D Sérsic fit on masked background-subtracted 0.44"/px mosaic (Frozen Rule A5)."""
    hw = int(np.clip(7.0 * max(kern_as, 1.8) / PIX8, 24, 62))
    ny, nx = img.shape
    xi, yi = int(round(x0)), int(round(y0))
    y1, y2 = max(0, yi - hw), min(ny, yi + hw + 1)
    x1, x2 = max(0, xi - hw), min(nx, xi + hw + 1)
    sub = img[y1:y2, x1:x2]
    w = np.where(np.isfinite(sub), wgt[y1:y2, x1:x2].astype(np.float64), 0.0)
    good = w > 0.1
    if int(good.sum()) < 80:
        return None
    yy, xx = np.mgrid[y1:y2, x1:x2].astype(np.float64)
    vals_g = sub[good]
    sig = float(1.4826 * np.median(np.abs(vals_g - np.median(vals_g)))) + 1e-9
    sm_loc = ndi.gaussian_filter(np.where(good, sub, 0.0), 2.0)
    cy, cx = yi - y1, xi - x1
    win_pk = sm_loc[max(0, cy - 5) : cy + 6, max(0, cx - 5) : cx + 6]
    pk = float(np.nanmax(win_pk)) if win_pk.size else sig

    p0 = [
        float(x0), float(y0),
        math.log10(max(pk, sig) * 0.5),
        math.log10(max(kern_as, 1.8) / PIX8),
        1.0, 0.75, 0.5, 0.0,
    ]
    lo = [float(x0) - 6.0, float(y0) - 6.0, math.log10(sig / 100.0), math.log10(0.40 / PIX8), 0.25, 0.25, -math.pi, -8.0 * sig]
    hi = [float(x0) + 6.0, float(y0) + 6.0, math.log10(max(pk, sig) * 100.0), math.log10(45.0 / PIX8), 4.00, 1.00, math.pi, 8.0 * sig]

    sub_z = np.where(good, sub, 0.0)
    sw = np.sqrt(w) / sig

    def _resid(p):
        return ((sersic_2d_subpix(p, yy, xx) - sub_z) * sw)[good]

    try:
        res = optimize.least_squares(
            _resid, p0, bounds=(lo, hi),
            x_scale=[1.0, 1.0, 0.3, 0.2, 0.4, 0.2, 0.5, sig],
            max_nfev=140,
        )
    except Exception:
        return None

    fx, fy, lie, lre, n, q, pa, bk = [float(v) for v in res.x]
    ie = 10.0 ** lie
    re_as = (10.0 ** lre) * PIX8
    b = float(bn_sersic(n))
    f_fac = float(n * math.exp(b) * special.gamma(2.0 * n) / (b ** (2.0 * n)))
    i_mean = ie * f_fac
    mu_mean = float(l3s.mjysr_to_ab_sb(i_mean))
    mtot = mu_mean - 2.5 * math.log10(max(2.0 * math.pi * (re_as ** 2) * q, 1e-6))
    chi2r = float(np.mean(res.fun ** 2))
    at_bound = bool(
        abs(lre - lo[3]) < 2e-3 or abs(lre - hi[3]) < 2e-3
        or abs(n - lo[4]) < 5e-3 or abs(n - hi[4]) < 5e-3
        or abs(q - lo[5]) < 5e-3
    )
    return {
        "fx": round(fx, 2),
        "fy": round(fy, 2),
        "re_as": round(re_as, 3),
        "n_sersic": round(n, 3),
        "q": round(q, 3),
        "pa_deg": round(math.degrees(pa) % 180.0, 1),
        "mu_eff_mean": round(mu_mean, 3),
        "i_eff_mjysr": i_mean,
        "mtot_sersic": round(mtot, 3),
        "chi2r": round(chi2r, 3),
        "at_bound": at_bound,
    }


def ellip_aper_phot(
    res_map: np.ndarray, w_map: np.ndarray, x0: float, y0: float, re_as: float, q: float, pa_deg: float
) -> dict:
    """Measure flux within 2*r_eff ellipse and local sky/cirrus excess in [3*r_eff, 5*r_eff] (Rule A6)."""
    r_max_px = int(min(max(5.5 * re_as / PIX8 + 6, 25), 140))
    xi, yi = int(round(x0)), int(round(y0))
    y1, y2 = max(0, yi - r_max_px), min(res_map.shape[0], yi + r_max_px + 1)
    x1, x2 = max(0, xi - r_max_px), min(res_map.shape[1], xi + r_max_px + 1)
    sub = res_map[y1:y2, x1:x2]
    w = np.where(np.isfinite(sub), w_map[y1:y2, x1:x2].astype(np.float64), 0.0)
    yy, xx = np.mgrid[y1:y2, x1:x2].astype(np.float64)
    pa = math.radians(pa_deg)
    c, s = math.cos(pa), math.sin(pa)
    dx = (xx - x0) * PIX8
    dy = (yy - y0) * PIX8
    rell = np.hypot(dx * c + dy * s, (-dx * s + dy * c) / max(q, 0.2))

    ap = (rell <= 2.0 * re_as) & (w >= 0.3)
    sky = (rell >= 3.0 * re_as) & (rell <= 5.0 * re_as) & (w >= 0.3)
    if ap.sum() < 6 or sky.sum() < 15:
        return {"flux_uJy": np.nan, "err_uJy": np.nan, "snr_2re": np.nan, "ab_2re": np.nan, "sky_mjysr": np.nan}

    sky_med = float(np.median(sub[sky]))
    sky_sig = float(1.4826 * np.median(np.abs(sub[sky] - sky_med)))
    # Mean intensity inside 2*r_eff minus local sky annulus, times full elliptical area (accounting for masked blocks!)
    mean_ap = float(np.sum((sub[ap] - sky_med) * w[ap]) / np.maximum(np.sum(w[ap]), 1e-6))
    area_as2 = math.pi * ((2.0 * re_as) ** 2) * q
    # 1 MJy/sr * 1 arcsec^2 = 1e12 uJy / 4.25451703e10 = 23.50443 uJy
    MJYSR_AS2_TO_UJY = 1e12 / 4.25451703e10
    flux_ujy = mean_ap * area_as2 * MJYSR_AS2_TO_UJY

    # Empirical aperture uncertainty from correlated sky-box scatter + photon/block scatter
    n_eff = float(ap.sum())
    # Correlated sky floor (~4-block correlation area) divided by n_eff blocks + sky-median uncertainty
    err_mean_mjysr = sky_sig * math.sqrt((4.0 / max(n_eff, 4.0)) + (1.0 / max(sky.sum() / 16.0, 2.0)))
    err_ujy = max(err_mean_mjysr * area_as2 * MJYSR_AS2_TO_UJY, 0.05 * abs(flux_ujy) if flux_ujy > 0 else 1e-4)
    snr = flux_ujy / max(err_ujy, 1e-6)
    ab = 23.90 - 2.5 * math.log10(flux_ujy) if flux_ujy > 0 else np.nan
    return {
        "flux_uJy": round(flux_ujy, 4),
        "err_uJy": round(err_ujy, 4),
        "snr_2re": round(snr, 2),
        "ab_2re": round(ab, 3) if np.isfinite(ab) else np.nan,
        "sky_mjysr": sky_med,
    }


def run_field_channel_a(field_tag: str, roll_angles_by_prog: dict[int, list[float]]) -> dict | None:
    wait_for_load_gate(25.5, label=f"04_{field_tag}")
    t0 = time.time()
    cell_dir = WORK_DIR / "cells" / field_tag
    cell_files = sorted(cell_dir.glob("*.npz"))
    if not cell_files:
        print(f"[04_udg] {field_tag}: no processed cells found, skipping", flush=True)
        return None

    out_dir = OUT_BASE / field_tag
    out_dir.mkdir(parents=True, exist_ok=True)

    # Load Gaia bright stars and known galaxies for this field
    gaia_p = MASK_DIR / f"gaia_{field_tag}.csv"
    gaia_df = pd.read_csv(gaia_p) if gaia_p.exists() else pd.DataFrame(columns=["ra", "dec", "G"])
    lg_p = MASK_DIR / f"large_galaxies_{field_tag}.csv"
    lg_df = pd.read_csv(lg_p) if lg_p.exists() else pd.DataFrame(columns=["obj_name", "ra", "dec", "d25_arcmin"])
    known_p = MASK_DIR / f"known_{field_tag}.csv"
    known_df = pd.read_csv(known_p) if known_p.exists() else pd.DataFrame()

    # Group cells by projection region
    metas = {}
    for fp in cell_files:
        z = np.load(fp, allow_pickle=True)
        m = json.loads(str(z["meta"][0]))
        metas[m["cell"]] = (fp, m)

    projs = sorted({m["proj"] for _, m in metas.values()})
    prog = next(iter(metas.values()))[1]["prog"]
    det_filt = next(iter(metas.values()))[1]["filts"][0]
    mu_cut = 24.05 if det_filt == "f146" else 24.00
    rolls = roll_angles_by_prog.get(prog, [0.0])

    # Roman WFI 6 diffraction spike position angles on sky (every 60 deg from roll_ref + 30 deg)
    spike_angles = sorted({(r + 30.0 + 60.0 * k) % 180.0 for r in rolls[:3] for k in range(3)})

    proj_data = {}
    total_area_deg2 = 0.0
    sb_depths = []

    for pr in projs:
        p_cells = [c for c, (_, m) in metas.items() if m["proj"] == pr]
        ixmin = min(metas[c][1]["ix"] for c in p_cells)
        ixmax = max(metas[c][1]["ix"] for c in p_cells)
        iymin = min(metas[c][1]["iy"] for c in p_cells)
        iymax = max(metas[c][1]["iy"] for c in p_cells)
        ny, nx = (iymax - iymin + 1) * NB8, (ixmax - ixmin + 1) * NB8
        w8 = proj_wcs8(metas[p_cells[0]][1], ixmin, iymin)

        # WCS assertion check against cell centres (AGENTS_COMMON unit safety lesson!)
        max_werr = 0.0
        for c in p_cells:
            m = metas[c][1]
            cx = (m["ix"] - ixmin) * NB8 + (2499.5 - 96.0 + 0.5) / 8.0 - 0.5
            cy = (m["iy"] - iymin) * NB8 + (2499.5 - 96.0 + 0.5) / 8.0 - 0.5
            rr, dd = w8.all_pix2world([[cx, cy]], 0)[0]
            max_werr = max(max_werr, ang_sep_arcsec(rr, dd, m["ra_center"], m["dec_center"]))
        assert max_werr < 0.5, f"WCS error {max_werr:.3f} arcsec in {field_tag} {pr}!"

        mos = {
            t: np.full((ny, nx), np.nan, dtype=np.float32)
            for t in ("b8_det", "b8_c1", "b8_c2", "inj8_det", "inj8_c1", "inj8_c2", "u8_det")
        }
        wgt = {
            t: np.zeros((ny, nx), dtype=np.float16)
            for t in ("g8_det", "g8_c1", "g8_c2", "gin8_det", "gin8_c1", "gin8_c2")
        }
        filts_seen = ["", "", ""]
        for c in p_cells:
            fp, m = metas[c]
            for bi in range(3):
                if m["filts"][bi] and not filts_seen[bi]:
                    filts_seen[bi] = m["filts"][bi]
            z = np.load(fp, allow_pickle=True)
            sl = (
                slice((m["iy"] - iymin) * NB8, (m["iy"] - iymin + 1) * NB8),
                slice((m["ix"] - ixmin) * NB8, (m["ix"] - ixmin + 1) * NB8),
            )
            for k in mos:
                mos[k][sl] = z[k].astype(np.float32)
            for k in wgt:
                arr_w = z[k]
                wgt[k][sl] = (arr_w.astype(np.float16) / 100.0) if arr_w.dtype == np.uint8 else arr_w.astype(np.float16)

        total_area_deg2 += float(np.isfinite(mos["u8_det"]).sum()) * (PIX8 / 3600.0) ** 2
        edge_as = (ndi.distance_transform_edt(np.isfinite(mos["u8_det"])) * PIX8).astype(np.float32)

        # Background subtraction for all 3 bands (real & inj)
        bg_real = {bi: large_scale_bg(mos[f"b8_{bi}"]) if np.isfinite(mos[f"b8_{bi}"]).any() else None for bi in ("det", "c1", "c2")}
        bg_inj = {bi: large_scale_bg(mos[f"inj8_{bi}"]) if np.isfinite(mos[f"inj8_{bi}"]).any() else None for bi in ("det", "c1", "c2")}

        # Rule A4 bright compact wing mask (u8_det - bg_det > SB24 connected to peak > SB205, dilated by 6.0" = 14 blocks)
        ures = mos["u8_det"] - bg_real["det"]
        lab_u, nu = ndi.label(np.nan_to_num(ures, nan=0.0) > SB24_MJYSR)
        if nu > 0:
            mx_u = ndi.maximum(np.nan_to_num(ures, nan=0.0), lab_u, np.arange(1, nu + 1))
            good_u = np.concatenate([[False], mx_u > SB205_MJYSR])
            wing_mask = ndi.binary_dilation(good_u[lab_u], iterations=14)
        else:
            wing_mask = np.zeros(ures.shape, dtype=bool)

        proj_data[pr] = {
            "wcs": w8,
            "ixmin": ixmin,
            "iymin": iymin,
            "filts": filts_seen,
            "mos": mos,
            "wgt": wgt,
            "bg_real": bg_real,
            "bg_inj": bg_inj,
            "edge_as": edge_as,
            "wing_mask": wing_mask,
        }

    # Process all 3 versions identically: real, neg (sign-flipped across all 3 bands!), inj
    cutflow_rows = []
    version_tables = {}

    # Pre-filter Gaia stars for Rule A4
    if len(gaia_df):
        g_rad = star_exclusion_radius(gaia_df["G"].values.astype(float))
        gs_df = gaia_df[g_rad > 0].copy()
        gs_df["r_excl"] = g_rad[g_rad > 0]
    else:
        gs_df = pd.DataFrame(columns=["ra", "dec", "G", "r_excl"])

    for ver in ("real", "neg", "inj"):
        det_parts = []
        snr_cubes_by_proj = {}
        res_maps_by_proj = {}
        w_maps_by_proj = {}

        for pr, pd_p in proj_data.items():
            res_b = {}
            w_b = {}
            snr_b = {}
            cov_b = {}
            for bi in ("det", "c1", "c2"):
                if ver == "real":
                    rm = (pd_p["mos"][f"b8_{bi}"] - pd_p["bg_real"][bi]) if pd_p["bg_real"][bi] is not None else None
                    wm = pd_p["wgt"][f"g8_{bi}"]
                elif ver == "neg":
                    rm = -(pd_p["mos"][f"b8_{bi}"] - pd_p["bg_real"][bi]) if pd_p["bg_real"][bi] is not None else None
                    wm = pd_p["wgt"][f"g8_{bi}"]
                else:
                    rm = (pd_p["mos"][f"inj8_{bi}"] - pd_p["bg_inj"][bi]) if pd_p["bg_inj"][bi] is not None else None
                    wm = pd_p["wgt"][f"gin8_{bi}"]
                res_b[bi] = rm
                w_b[bi] = wm
                if rm is not None and np.isfinite(rm).any():
                    sc, cc, sb1 = build_snr_cube(rm, wm)
                    snr_b[bi] = sc
                    cov_b[bi] = cc
                    if ver == "real" and bi == "det" and np.isfinite(sb1):
                        sb_depths.append(sb1)
                else:
                    snr_b[bi] = None
                    cov_b[bi] = None

            res_maps_by_proj[pr] = res_b
            w_maps_by_proj[pr] = w_b
            snr_cubes_by_proj[pr] = snr_b

            if snr_b["det"] is None:
                continue
            d = detect_peaks_snr(snr_b["det"], thr_trig=6.0)
            if len(d) == 0:
                continue
            ra, dec = pd_p["wcs"].all_pix2world(np.c_[d["x"].values, d["y"].values], 0).T
            d["proj"] = pr
            d["ra"] = ra
            d["dec"] = dec
            d["xabs"] = d["x"] + pd_p["ixmin"] * NB8
            d["yabs"] = d["y"] + pd_p["iymin"] * NB8
            d["cov"] = [float(cov_b["det"][int(k), int(y), int(x)]) for k, y, x in zip(d["kbest"], d["y"], d["x"])]
            d["edge_arcsec"] = [float(pd_p["edge_as"][int(y), int(x)]) for y, x in zip(d["y"], d["x"])]
            d["snr_c1"] = sample_conf_snr(snr_b["c1"], d["kbest"].values, d["x"].values, d["y"].values) if snr_b["c1"] is not None else np.nan
            d["snr_c2"] = sample_conf_snr(snr_b["c2"], d["kbest"].values, d["x"].values, d["y"].values) if snr_b["c2"] is not None else np.nan
            d["in_wing"] = [bool(pd_p["wing_mask"][int(y), int(x)]) for y, x in zip(d["y"], d["x"])]
            det_parts.append(d)

        if not det_parts:
            D = pd.DataFrame()
            version_tables[ver] = D
            cutflow_rows.append({
                "field_tag": field_tag, "version": ver, "n_trig_6": 0,
                "A1_snr7p5": 0, "A2_multifilt": 0, "A3_edge_cov": 0,
                "A4_star_wing": 0, "A5_sersic_udg": 0, "A6_cirrus_col": 0,
            })
            continue

        D = pd.concat(det_parts, ignore_index=True).sort_values("snr", ascending=False).reset_index(drop=True)
        # De-duplicate across overlapping projection regions within 5.0 arcsec
        keep = np.ones(len(D), dtype=bool)
        for i in range(len(D)):
            if not keep[i]:
                continue
            m = (D["proj"].values != D["proj"].values[i]) & (np.arange(len(D)) > i) & (np.abs(D["dec"].values - D["dec"].values[i]) < 0.003)
            if m.any():
                idx_m = np.where(m)[0]
                seps = [ang_sep_arcsec(D["ra"].iat[i], D["dec"].iat[i], D["ra"].iat[j], D["dec"].iat[j]) for j in idx_m]
                for j, sp in zip(idx_m, seps):
                    if sp < 5.0:
                        keep[j] = False
        D = D[keep].reset_index(drop=True)
        D.insert(0, "id", [f"{field_tag}_{ver[0]}_{i:04d}" for i in range(len(D))])

        # Rule A1: S/N >= 7.5 and npix3 >= 6
        D["A1"] = (D["snr"] >= 7.5) & (D["npix3"] >= 6)

        # Rule A2: Multi-filter confirmation (>=2 confirmation bands at S/N>=3.0 when 2 bands cover, else 1 band at S/N>=3.5)
        n_cov = D[["snr_c1", "snr_c2"]].notna().sum(axis=1)
        n_pass3 = (D[["snr_c1", "snr_c2"]] >= 3.0).sum(axis=1)
        max_conf = D[["snr_c1", "snr_c2"]].max(axis=1)
        D["A2"] = np.where(n_cov >= 2, n_pass3 >= 2, (n_cov == 1) & (max_conf >= 3.5))

        # Rule A3: Coverage >= 0.50 and mosaic edge >= 15.0"
        D["A3"] = (D["cov"] >= 0.50) & (D["edge_arcsec"] >= 15.0)

        # Rule A4: Gaia bright-star halo + 6-vane diffraction spike corridors + large D25 galaxies + bright compact wings
        near_star = np.zeros(len(D), dtype=bool)
        star_info = [""] * len(D)
        if len(gs_df):
            s_ra = gs_df["ra"].values.astype(float)
            s_dec = gs_df["dec"].values.astype(float)
            s_g = gs_df["G"].values.astype(float)
            s_r = gs_df["r_excl"].values.astype(float)
            for i, row in enumerate(D.itertuples()):
                m = np.abs(s_dec - row.dec) < 0.12
                if not m.any():
                    continue
                dra_as = (row.ra - s_ra[m]) * math.cos(math.radians(row.dec)) * 3600.0
                ddec_as = (row.dec - s_dec[m]) * 3600.0
                sep = np.hypot(dra_as, ddec_as)
                in_halo = sep < s_r[m]
                # 6-vane spike check out to 2.0 * r_excl for G < 13.0 stars
                in_spike = np.zeros_like(in_halo)
                br = (s_g[m] < 13.0) & (sep < 2.0 * s_r[m]) & (sep >= s_r[m])
                if br.any():
                    pa_sky = (np.degrees(np.arctan2(dra_as[br], ddec_as[br])) % 180.0)
                    for sa in spike_angles:
                        dpa = np.minimum(np.abs(pa_sky - sa), 180.0 - np.abs(pa_sky - sa))
                        in_spike[br] |= (dpa <= 4.5)
                hit = in_halo | in_spike
                if hit.any():
                    near_star[i] = True
                    j0 = int(np.argmin(np.where(hit, sep, 1e9)))
                    star_info[i] = f"G={s_g[m][j0]:.1f}@{sep[j0]:.1f}as"

        in_biggal = np.zeros(len(D), dtype=bool)
        if len(lg_df):
            for g in lg_df.itertuples():
                rad_as = 0.60 * float(g.d25_arcmin) * 60.0
                for i, row in enumerate(D.itertuples()):
                    if abs(row.dec - float(g.dec)) < (rad_as / 3600.0 + 0.02):
                        if ang_sep_arcsec(row.ra, row.dec, float(g.ra), float(g.dec)) < rad_as:
                            in_biggal[i] = True

        D["star_flag"] = star_info
        D["A4"] = (~near_star) & (~in_biggal) & (~D["in_wing"].values)
        D["pass_A1_A4"] = D["A1"] & D["A2"] & D["A3"] & D["A4"]

        # Rule A5 (2D Sersic UDG fit) & Rule A6 (Galactic cirrus + multi-band 2*r_eff colour check)
        # Evaluated on all candidates passing A1..A4!
        a5_flags = np.zeros(len(D), dtype=bool)
        a6_flags = np.zeros(len(D), dtype=bool)
        fit_cols = [
            "fit_ra", "fit_dec", "re_as", "n_sersic", "q", "pa_deg", "mu_eff_mean", "mtot_sersic", "chi2r", "at_bound",
            "ab_det_2re", "snr_det_2re", "ab_c1_2re", "snr_c1_2re", "ab_c2_2re", "snr_c2_2re", "cirrus_ratio", "col_opt_det",
        ]
        for c in fit_cols:
            D[c] = np.nan
        D["at_bound"] = False

        cand_idx = np.where(D["pass_A1_A4"].values)[0]
        for idx in cand_idx:
            row = D.iloc[idx]
            pr = str(row["proj"])
            pd_p = proj_data[pr]
            res_b = res_maps_by_proj[pr]
            w_b = w_maps_by_proj[pr]
            kern = KERN_AS[int(row["kbest"])]
            ft = fit_sersic_2d(res_b["det"], w_b["det"], float(row["x"]), float(row["y"]), kern)
            if ft is None:
                continue
            fra, fdec = pd_p["wcs"].all_pix2world([[ft["fx"], ft["fy"]]], 0)[0]
            D.at[idx, "fit_ra"] = round(float(fra), 6)
            D.at[idx, "fit_dec"] = round(float(fdec), 6)
            for k_f in ("re_as", "n_sersic", "q", "pa_deg", "mu_eff_mean", "mtot_sersic", "chi2r", "at_bound"):
                D.at[idx, k_f] = ft[k_f]

            # Rule A5 + edge >= 2.5 * re_as
            pass_a5 = (
                (not ft["at_bound"])
                and (1.50 <= ft["re_as"] <= 25.0)
                and (ft["mu_eff_mean"] >= mu_cut)
                and (ft["q"] > 0.35)
                and (0.30 <= ft["n_sersic"] <= 2.20)
                and (ft["chi2r"] <= 3.0)
                and (float(row["edge_arcsec"]) >= max(15.0, 2.5 * ft["re_as"]))
            )
            a5_flags[idx] = pass_a5
            if not pass_a5:
                continue

            # Rule A6: Multi-band 2*r_eff aperture photometry & Galactic cirrus excess check
            ph_det = ellip_aper_phot(res_b["det"], w_b["det"], ft["fx"], ft["fy"], ft["re_as"], ft["q"], ft["pa_deg"])
            ph_c1 = ellip_aper_phot(res_b["c1"], w_b["c1"], ft["fx"], ft["fy"], ft["re_as"], ft["q"], ft["pa_deg"]) if res_b["c1"] is not None else {"ab_2re": np.nan, "snr_2re": np.nan}
            ph_c2 = ellip_aper_phot(res_b["c2"], w_b["c2"], ft["fx"], ft["fy"], ft["re_as"], ft["q"], ft["pa_deg"]) if res_b["c2"] is not None else {"ab_2re": np.nan, "snr_2re": np.nan}

            cirrus_rat = abs(ph_det["sky_mjysr"]) / max(ft["i_eff_mjysr"], 1e-9) if np.isfinite(ph_det["sky_mjysr"]) else 9.9
            D.at[idx, "ab_det_2re"] = ph_det["ab_2re"]
            D.at[idx, "snr_det_2re"] = ph_det["snr_2re"]
            D.at[idx, "ab_c1_2re"] = ph_c1["ab_2re"]
            D.at[idx, "snr_c1_2re"] = ph_c1["snr_2re"]
            D.at[idx, "ab_c2_2re"] = ph_c2["ab_2re"]
            D.at[idx, "snr_c2_2re"] = ph_c2["snr_2re"]
            D.at[idx, "cirrus_ratio"] = round(cirrus_rat, 3)

            # Optical/blue minus NIR colour
            ab_blue = ph_c2["ab_2re"] if np.isfinite(ph_c2.get("ab_2re", np.nan)) else ph_c1["ab_2re"]
            col_od = (ab_blue - ph_det["ab_2re"]) if (np.isfinite(ab_blue) and np.isfinite(ph_det["ab_2re"])) else np.nan
            D.at[idx, "col_opt_det"] = round(col_od, 3) if np.isfinite(col_od) else np.nan

            f_blue = pd_p["filts"][2] if np.isfinite(ph_c2.get("ab_2re", np.nan)) else pd_p["filts"][1]
            col_hi = 1.80 if f_blue == "f062" else 1.45
            col_ok = np.isfinite(col_od) and (-0.25 <= col_od <= col_hi)
            n_ap_conf = int(ph_c1.get("snr_2re", 0) >= 2.8) + int(ph_c2.get("snr_2re", 0) >= 2.8)
            need_ap_conf = 2 if (res_b["c1"] is not None and res_b["c2"] is not None) else 1

            a6_flags[idx] = (
                (cirrus_rat <= 0.30)
                and np.isfinite(ph_det["snr_2re"]) and (ph_det["snr_2re"] >= 5.0)
                and (n_ap_conf >= need_ap_conf)
                and col_ok
            )

        D["A5"] = a5_flags
        D["A6"] = a6_flags
        D["pass_A1_A6"] = D["pass_A1_A4"] & D["A5"] & D["A6"]
        D.to_csv(out_dir / f"detections_{ver}.csv", index=False)
        version_tables[ver] = D

        cf = {
            "field_tag": field_tag,
            "version": ver,
            "n_trig_6": int(len(D)),
            "A1_snr7p5": int(D["A1"].sum()),
            "A2_multifilt": int((D["A1"] & D["A2"]).sum()),
            "A3_edge_cov": int((D["A1"] & D["A2"] & D["A3"]).sum()),
            "A4_star_wing": int(D["pass_A1_A4"].sum()),
            "A5_sersic_udg": int((D["pass_A1_A4"] & D["A5"]).sum()),
            "A6_cirrus_col": int(D["pass_A1_A6"].sum()),
        }
        cutflow_rows.append(cf)
        print(f"  [{field_tag} {ver:4s}] cutflow: {cf}", flush=True)

    pd.DataFrame(cutflow_rows).to_csv(out_dir / "cutflow.csv", index=False)

    # ---- 2D SYNTHETIC PIXEL INJECTION COMPLETENESS TABLE ----
    D_inj = version_tables["inj"]
    D_real = version_tables["real"]
    inj_rows = []
    for c, (_, m) in metas.items():
        pr = m["proj"]
        pd_p = proj_data[pr]
        ix, iy = m["ix"], m["iy"]
        for mdl in s03.udg_inj_list(c):
            xm = (ix - pd_p["ixmin"]) * NB8 + (mdl["x"] - 96.0) / 8.0 - 0.5
            ym = (iy - pd_p["iymin"]) * NB8 + (mdl["y"] - 96.0) / 8.0 - 0.5
            xi, yi = int(round(xm)), int(round(ym))
            u8m = pd_p["mos"]["u8_det"]
            covered = (
                0 <= xi < u8m.shape[1] and 0 <= yi < u8m.shape[0]
                and np.isfinite(u8m[yi, xi])
                and float(pd_p["edge_as"][yi, xi]) >= 15.0
            )
            rad_blk = max(3.5, 0.65 * mdl["re"]) / PIX8
            real_near = False
            if len(D_real):
                dr = D_real[D_real["proj"] == pr]
                if len(dr):
                    real_near = bool((np.hypot(dr["x"].values - xm, dr["y"].values - ym) < rad_blk).any())
            rec = {
                "field_tag": field_tag, "cell": c, "re": mdl["re"], "mu": mdl["mu"],
                "covered": covered, "real_near": real_near,
                "trig6": False, "pass_A1_A4": False, "pass_A1_A6": False,
                "re_fit": np.nan, "mu_fit": np.nan,
            }
            if len(D_inj):
                di = D_inj[D_inj["proj"] == pr]
                if len(di):
                    s = np.hypot(di["x"].values - xm, di["y"].values - ym)
                    j = np.where(s < rad_blk)[0]
                    if len(j):
                        hit = di.iloc[j].sort_values("snr", ascending=False).iloc[0]
                        rec["trig6"] = True
                        rec["pass_A1_A4"] = bool(hit["pass_A1_A4"])
                        rec["pass_A1_A6"] = bool(hit["pass_A1_A6"])
                        rec["re_fit"] = hit["re_as"]
                        rec["mu_fit"] = hit["mu_eff_mean"]
            inj_rows.append(rec)

    inj_df = pd.DataFrame(inj_rows)
    inj_df.to_csv(out_dir / "inj_recovery.csv", index=False)
    usable = inj_df[inj_df["covered"] & (~inj_df["real_near"])]
    if len(usable):
        comp = (
            usable.groupby(["re", "mu"])
            .agg(
                n=("trig6", "size"),
                eff_trig6=("trig6", "mean"),
                eff_A1_A4=("pass_A1_A4", "mean"),
                eff_full_A1_A6=("pass_A1_A6", "mean"),
            )
            .round(3)
            .reset_index()
        )
    else:
        comp = pd.DataFrame()
    comp.to_csv(out_dir / "completeness.csv", index=False)

    # ---- BLIND POSITIVE-CONTROL KNOWN LSB/UDG RECOVERY & SURVIVOR TAGGING ----
    D_surv = D_real[D_real["pass_A1_A6"]].copy().reset_index(drop=True) if len(D_real) else pd.DataFrame()
    known_cov_rows = []
    if len(known_df):
        # Deduplicate known LSB/UDG rows within 5 arcsec (preferring LSB/UDG/FDS catalogs)
        lsb_prio = {"SMUDGes_V_UDG": 0, "SMUDGes_I_Fornax": 1, "DES_Y3_LSBG": 2, "Fornax_FDS_LSB": 3, "Fornax_FDS_Dwarfs": 4, "UNGC_Karachentsev": 5, "HyperLEDA_PGC": 6, "2MASS_XSC": 7}
        kwork = known_df.copy()
        kwork["prio"] = kwork["source_cat"].map(lsb_prio).fillna(9)
        kwork = kwork.sort_values("prio").reset_index(drop=True)
        k_ra = kwork["ra"].values.astype(float)
        k_dec = kwork["dec"].values.astype(float)
        k_cos = np.cos(np.radians(k_dec))
        keep_k = np.ones(len(kwork), dtype=bool)
        for i in range(len(kwork)):
            if not keep_k[i]:
                continue
            cand = np.where(keep_k[i + 1 :] & (np.abs(k_dec[i + 1 :] - k_dec[i]) < 0.002))[0] + (i + 1)
            if cand.size:
                sep = np.hypot((k_ra[cand] - k_ra[i]) * k_cos[i], k_dec[cand] - k_dec[i]) * 3600.0
                keep_k[cand[sep < 5.0]] = False
        kwork = kwork[keep_k].reset_index(drop=True)

        # Vectorized mosaic coverage check across projection regions (avoids 20,000 scalar WCS calls!)
        kw_ra = kwork["ra"].values.astype(float)
        kw_dec = kwork["dec"].values.astype(float)
        in_mos_arr = np.zeros(len(kwork), dtype=bool)
        if len(kwork):
            pts = np.c_[kw_ra, kw_dec]
            for pr, pd_p in proj_data.items():
                xy = pd_p["wcs"].all_world2pix(pts, 0)
                xis = np.rint(xy[:, 0]).astype(int)
                yis = np.rint(xy[:, 1]).astype(int)
                u8m = pd_p["mos"]["u8_det"]
                ok = (xis >= 0) & (xis < u8m.shape[1]) & (yis >= 0) & (yis < u8m.shape[0])
                idx_ok = np.where(ok)[0]
                if idx_ok.size:
                    good_cov = np.isfinite(u8m[yis[idx_ok], xis[idx_ok]]) & (pd_p["edge_as"][yis[idx_ok], xis[idx_ok]] >= 15.0)
                    in_mos_arr[idx_ok[good_cov]] = True

        d_ra = D_real["ra"].values.astype(float) if len(D_real) else np.empty(0)
        d_dec = D_real["dec"].values.astype(float) if len(D_real) else np.empty(0)
        d_pass = D_real["pass_A1_A6"].values.astype(bool) if len(D_real) else np.empty(0, dtype=bool)
        d_ids = D_real["id"].astype(str).values if len(D_real) else np.empty(0, dtype=str)

        for ki, kr in enumerate(kwork.itertuples()):
            if not in_mos_arr[ki]:
                continue
            det6 = False
            pass_full = False
            matched_id = ""
            if d_ra.size:
                seps = np.hypot((d_ra - float(kr.ra)) * math.cos(math.radians(float(kr.dec))), d_dec - float(kr.dec)) * 3600.0
                jmin = int(np.argmin(seps))
                if seps[jmin] <= 8.0:
                    det6 = True
                    pass_full = bool(d_pass[jmin])
                    matched_id = str(d_ids[jmin])
            known_cov_rows.append({
                "field_tag": field_tag,
                "source_cat": kr.source_cat,
                "obj_name": kr.obj_name,
                "ra": kr.ra,
                "dec": kr.dec,
                "cat_re_as": kr.re_arcsec,
                "cat_mu": kr.mu_mag_arcsec2,
                "det_snr6": det6,
                "pass_udg_A1_A6": pass_full,
                "matched_id": matched_id,
            })

    krec_df = pd.DataFrame(known_cov_rows)
    krec_df.to_csv(out_dir / "known_recovery.csv", index=False)

    # Flag each survivor against local known_df within 10 arcsec
    if len(D_surv):
        k_matches = []
        for r in D_surv.itertuples():
            ra_q = float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra)
            dec_q = float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec)
            hit_str = ""
            if len(known_df):
                sub_k = known_df[np.abs(known_df["dec"] - dec_q) < 0.01]
                for kr in sub_k.itertuples():
                    sp = ang_sep_arcsec(ra_q, dec_q, float(kr.ra), float(kr.dec))
                    if sp <= 10.0:
                        hit_str = f"{kr.source_cat}:{kr.obj_name}@{sp:.1f}as"
                        break
            k_matches.append(hit_str)
        D_surv["local_known_match"] = k_matches
        D_surv.to_csv(out_dir / "survivors_A1_A6.csv", index=False)

        # Save 53"x53" (121x121 @ 0.44"/px) multi-band cutouts for every survivor before cell cache cleanup
        surv_stamps = {}
        for r in D_surv.itertuples():
            pr = str(r.proj)
            pd_p = proj_data[pr]
            xi, yi = int(round(float(r.x))), int(round(float(r.y)))
            hw = 60
            pack = np.full((4, 2 * hw + 1, 2 * hw + 1), np.nan, dtype=np.float32)
            srcs = [
                pd_p["mos"]["u8_det"] - pd_p["bg_real"]["det"],
                pd_p["mos"]["b8_det"] - pd_p["bg_real"]["det"],
                (pd_p["mos"]["b8_c1"] - pd_p["bg_real"]["c1"]) if pd_p["bg_real"]["c1"] is not None else None,
                (pd_p["mos"]["b8_c2"] - pd_p["bg_real"]["c2"]) if pd_p["bg_real"]["c2"] is not None else None,
            ]
            for si, src in enumerate(srcs):
                if src is None:
                    continue
                x1, x2 = xi - hw, xi + hw + 1
                y1, y2 = yi - hw, yi + hw + 1
                sx1, sx2 = max(0, x1), min(src.shape[1], x2)
                sy1, sy2 = max(0, y1), min(src.shape[0], y2)
                if sx2 > sx1 and sy2 > sy1:
                    pack[si, sy1 - y1 : sy2 - y1, sx1 - x1 : sx2 - x1] = src[sy1:sy2, sx1:sx2]
            surv_stamps[str(r.id)] = pack
        np.savez_compressed(out_dir / "survivor_stamps_044.npz", **surv_stamps)

    n_lsb_known = len(krec_df[krec_df["source_cat"].isin(["SMUDGes_V_UDG", "SMUDGes_I_Fornax", "DES_Y3_LSBG", "Fornax_FDS_LSB", "Fornax_FDS_Dwarfs"])]) if len(krec_df) else 0
    n_lsb_det = int(krec_df[krec_df["source_cat"].isin(["SMUDGes_V_UDG", "SMUDGes_I_Fornax", "DES_Y3_LSBG", "Fornax_FDS_LSB", "Fornax_FDS_Dwarfs"])]["det_snr6"].sum()) if len(krec_df) else 0
    n_lsb_full = int(krec_df[krec_df["source_cat"].isin(["SMUDGes_V_UDG", "SMUDGes_I_Fornax", "DES_Y3_LSBG", "Fornax_FDS_LSB", "Fornax_FDS_Dwarfs"])]["pass_udg_A1_A6"].sum()) if len(krec_df) else 0

    summary = {
        "field_tag": field_tag,
        "prog": prog,
        "det_filt": det_filt,
        "n_cells_processed": len(metas),
        "area_deg2": round(total_area_deg2, 4),
        "sb_1sig_044_mag_arcsec2": round(float(np.median(sb_depths)), 2) if sb_depths else np.nan,
        "real_A1_A6": int(len(D_surv)),
        "real_uncat_prelim": int((D_surv["local_known_match"] == "").sum()) if len(D_surv) else 0,
        "neg_A1_A6": int(version_tables["neg"]["pass_A1_A6"].sum()) if len(version_tables["neg"]) else 0,
        "n_inj_usable": int(len(usable)),
        "known_lsb_in_footprint": n_lsb_known,
        "known_lsb_det6": n_lsb_det,
        "known_lsb_pass_A1_A6": n_lsb_full,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (out_dir / "field_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[04_udg] {field_tag} SUMMARY: {summary}", flush=True)
    return summary


def main() -> None:
    vdf = pd.read_csv(VISIT_INDEX_CSV, low_memory=False)
    rolls_by_prog = {}
    for p, g in vdf.groupby("prog"):
        rolls_by_prog[int(p)] = [round(float(x), 1) for x in g["roll_ref"].dropna().unique()[:5]]

    if len(sys.argv) > 1 and sys.argv[1] != "--all":
        fields = sys.argv[1:]
    else:
        fsum = pd.read_csv(INV_DIR / "fields_summary.csv")
        # Channel A excludes 1049 COSMOS (2-band shallow, already searched by dwarfgal; searched in Channel B)
        fields = [str(f) for f in fsum["field_tag"] if f != "F1049_COSMOS"]

    all_sum = []
    for ftag in fields:
        s = run_field_channel_a(ftag, rolls_by_prog)
        if s is not None:
            all_sum.append(s)
    if all_sum:
        pd.DataFrame(all_sum).to_csv(OUT_BASE / "channel_a_all_fields_summary.csv", index=False)
        print("\n=== CHANNEL A ALL FIELDS SUMMARY ===", flush=True)
        print(pd.DataFrame(all_sum).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
