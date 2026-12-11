#!/usr/bin/env python3
"""Standalone 7-band analysis and figure builder for Roman strong-lens candidate J162850.04+750754.6.

Reads (or downloads) the 7 public NASA Roman WFI Program 1020 Level-3 skycell coadds (`248p76x44y49`,
F062-F213) from STScI's AWS Open Data bucket and writes every number used by the finding to results.json:

1. Exposure provenance from the L3 `context` bitmask, gwcs orientation, and the deflector core centroid per
   band (the F158 gwcs centroid is reported as `deflector_position`; no Gaia astrometric tie is measured).
2. Empirical multi-band PSFs from isolated stars, global sky, and a drizzle noise-correlation audit.
3. Single-Sersic and 2-component elliptical deflector fits (both sets of totals are reported).
4. PSF-homogenized r = 0.22" photometry of 4 knots, every achromaticity test that is computed (stat-only and
   with 2%, 5% and 10% deflector-subtraction systematics), and the measured difference between model-based
   and model-free (180-deg opposite aperture) deflector subtraction per knot and band.
5. Equal-footing 2D model comparison on the deflector-subtracted F062+F087+F106 annulus: SIE models, and
   unlensed ring / log-spiral arm / arm + inner arc segment alternatives, each with the same 4 free Gaussian
   clumps, plus the older smooth ring/spiral models without clumps. Reports k, chi2, chi2/dof, BIC deltas and
   sector residuals. By default the clump models are evaluated at stored best-fit vectors (ALT_BEST_FIT);
   `--refit-alternatives` reruns the multi-start fits (about 1.5 extra minutes) and reports the new vectors.
6. An exploratory template-grid SED test (not used as evidence; see its `status` field), a lensing mass
   table, the SIE shear axis, the nearest bright neighbour, and four North-up/East-left WebP cutouts.

Usage:
    python3 findings/code/roman-j162850-750754/reproduce_j162850_750754.py \
        --data-dir ./roman_248p76x44y49_cache \
        --out-json findings/code/roman-j162850-750754/results.json \
        --assets-dir findings/assets/roman-j162850-750754 [--refit-alternatives]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import pathlib
import urllib.request
from typing import Any

import asdf
import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter, shift, uniform_filter
from scipy.optimize import least_squares, minimize
from scipy.signal import fftconvolve
from scipy.stats import chi2 as chi2_dist

S3_BASE = "https://stpubdata.s3.amazonaws.com"
SKYCELL = "248p76x44y49"
BANDS = ("f062", "f087", "f106", "f129", "f158", "f184", "f213")
BAND_LAMBDA_UM = {
    "f062": 0.620,
    "f087": 0.869,
    "f106": 1.060,
    "f129": 1.293,
    "f158": 1.577,
    "f184": 1.842,
    "f213": 2.125,
}
S3_KEYS = {
    "f062": "roman/public/1020/L3/r01020_p_v03007001002001_248p76x44y49_f062_coadd.asdf",
    "f087": "roman/public/1020/L3/r01020_p_v03007001007001_248p76x44y49_f087_coadd.asdf",
    "f106": "roman/public/1020/L3/r01020_p_v03007001003001_248p76x44y49_f106_coadd.asdf",
    "f129": "roman/public/1020/L3/r01020_p_v03007001004001_248p76x44y49_f129_coadd.asdf",
    "f158": "roman/public/1020/L3/r01020_p_v03007001005001_248p76x44y49_f158_coadd.asdf",
    "f184": "roman/public/1020/L3/r01020_p_v03007001006001_248p76x44y49_f184_coadd.asdf",
    "f213": "roman/public/1020/L3/r01020_p_v03007001001001_248p76x44y49_f213_coadd.asdf",
}

# Search start position (deg). The deflector core is re-measured in every band from the L3 data with the
# L3 gwcs; the measured F158 centroid is written to results.json as "deflector_position".
# This script measures no Gaia astrometric tie.
INIT_RA_DEG = 247.208515
INIT_DEC_DEG = 75.131829

# External DESI Legacy Surveys photo-z values (catalogue values copied by hand; not measured by this script)
DESI_DR9_ZPHOT = 0.844
DESI_DR9_ZPHOT_ERR = 0.035
DESI_DR8_ZPHOT = 0.768
DESI_DR8_ZPHOT_ERR = 0.075

# ALT_BEST_FIT_BEGIN
# Best-fit parameter vectors from a --refit-alternatives run of this script (multi-start least squares plus a
# Powell polish; starts include the previously stored vector). The default run only evaluates chi2 at these
# vectors and checks that it reproduces chi2_pix. Layouts: SIE+4c = SIE-1src (10) + clumps; ring+4c = ring (10)
# + clumps; arm+4c = disk (xc, yc, q, phi) + arm (r0, k, th0, dth, w, a) + clumps; arm+segment+4c = disk + arm
# + segment + clumps; clumps = 4 x (x, y, sigma) for K1, K2, K3, K4. Arcsec and radians, +x = East, +y = North.
ALT_BEST_FIT: dict[str, dict[str, Any] | None] = {
    "sie_plus_4clumps": {
        "chi2_pix": 9645.98,
        "x": [
            0.8021514680466734, 0.6859252704951018, 0.3098740278359757, -0.07767704072118096,
            0.018023572485604183, -0.10056687044360449, -0.1516239175622234, 0.10389943361104323,
            0.35506042932307397, -0.9010521591172964, -0.4069138736197971, -0.9076734746382638,
            0.037908764188914555, 0.3283700847831277, 0.4449833552184658, 0.06870394700647424,
            -0.6411570724882419, 0.5813802702948914, 0.020000075053421495, -0.8280020041503138,
            0.09658507756904548, 0.06886756622724116,
        ],
    },
    "ring_plus_4clumps_unlensed": {
        "chi2_pix": 14485.854,
        "x": [
            -0.053880225071017335, -0.2328517185716148, 0.9750676305164013, 0.0500358947748572,
            0.7619963551542984, -0.9871681333252931, 0.809139443255009, -2.3531706172099973,
            0.9863278750765042, -1.0831459393298164, -0.19805874393037728, -1.0344436953194658,
            0.10773374773294087, 0.43304130869010604, 0.3323992244629171, 0.09460610818584123,
            -0.6585258046744933, 0.5176229156726535, 0.10029395149423004, -0.8136668112661773,
            0.18361138683755726, 0.0898627927458544,
        ],
    },
    "arm_plus_4clumps_unlensed": {
        "chi2_pix": 13780.583,
        "x": [
            -0.013266959133443222, -0.08163184606074782, 0.8442936229618828, -0.870861983167313,
            0.693796930246978, 0.11298898635614223, 1.1829226982094776, 4.4271929279901405,
            0.03467180024948054, 0.49209730382879213, -0.21219536812699993, -1.028249061294625,
            0.11126416276421679, 0.4274657567709321, 0.3403608880401199, 0.09541271349113079,
            -0.656652521177863, 0.5281245855451133, 0.10111704937803506, -0.8016186261094222,
            0.19612352366119276, 0.08734067161514175,
        ],
    },
    "arm_plus_inner_segment_plus_4clumps_unlensed": {
        "chi2_pix": 13069.931,
        "x": [
            0.0076333563599391575, 0.001291678020115527, 0.8718505198226653, -0.6597353824195253,
            0.5479711146855215, 0.18309937571102103, 0.8431934408420753, 4.524764723665477,
            0.030064652788311278, 1.406554657867935, 0.5517144896102263, 0.12075432167299258,
            0.18217723910924935, 1.543921815432334, 0.035678307856337084, 3.0757141717653322,
            -0.21231018165396154, -1.028522166511848, 0.11211573146104827, 0.462001860498051,
            0.2988040237013859, 0.07003459416047739, -0.6492602983280897, 0.5338426918989913,
            0.10377227837851954, -0.7994227442467485, 0.19842984343280148, 0.08837285350265063,
        ],
    },
}
# ALT_BEST_FIT_END

MJY_SR_TO_UJY_PER_PIX_FACTOR = 1e12 * (math.pi / (180.0 * 3600.0)) ** 2


def ensure_asdf_file(data_dir: pathlib.Path, band: str) -> pathlib.Path:
    """Locate a cached L3 ASDF file or download it from STScI's public S3 bucket."""
    data_dir.mkdir(parents=True, exist_ok=True)
    key = S3_KEYS[band]
    canonical = data_dir / pathlib.Path(key).name
    short_alias = data_dir / f"{SKYCELL}_{band}.asdf"
    if short_alias.exists() and short_alias.stat().st_size > 1_000_000:
        return short_alias
    if canonical.exists() and canonical.stat().st_size > 1_000_000:
        return canonical
    url = f"{S3_BASE}/{key}"
    print(f"Downloading {url} -> {canonical} ...")
    tmp = canonical.with_suffix(".asdf.part")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(canonical)
    return canonical


def sigma_clipped_stats(arr: np.ndarray, sigma: float = 3.0, iters: int = 5) -> tuple[float, float]:
    vals = arr[np.isfinite(arr)]
    for _ in range(iters):
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med))) * 1.4826
        if mad <= 0:
            return med, 0.0
        keep = np.abs(vals - med) < sigma * mad
        if keep.sum() < 50:
            break
        vals = vals[keep]
    return float(np.median(vals)), float(np.std(vals))


def mjy_sr_to_ujy(flux_sum_mjy_sr: float, pix_scale_arcsec: float) -> float:
    return float(flux_sum_mjy_sr * MJY_SR_TO_UJY_PER_PIX_FACTOR * (pix_scale_arcsec**2))


def ujy_to_ab(ujy: float) -> float | None:
    if ujy <= 0 or not math.isfinite(ujy):
        return None
    return float(23.9 - 2.5 * math.log10(ujy))


def array_angle_to_pa_east_of_north(phi_deg_ccw_from_plus_x: float, dx_e_sign: float, dy_n_sign: float) -> float:
    """Convert ellipse major-axis angle (deg CCW from +x toward +y) to astronomical PA (deg E of N, [0, 180))."""
    rad = math.radians(phi_deg_ccw_from_plus_x)
    e_comp = dx_e_sign * math.cos(rad)
    n_comp = dy_n_sign * math.sin(rad)
    return float(math.degrees(math.atan2(e_comp, n_comp)) % 180.0)


def extract_clean_multiband_psfs(
    imgs: dict[str, np.ndarray],
    weights: dict[str, np.ndarray],
    psf_size: int = 25,
    max_stars: int = 60,
) -> tuple[dict[str, np.ndarray], dict[str, float], int]:
    """Build clean sub-pixel recentered empirical PSFs from isolated multi-band point sources."""
    half = psf_size // 2
    ref = imgs["f158"]
    H, W = ref.shape
    valid_all = np.ones((H, W), dtype=bool)
    for b in BANDS:
        valid_all &= np.isfinite(imgs[b]) & (weights[b] > 0)

    bg_ref, sig_ref = sigma_clipped_stats(ref[valid_all][::25])
    sub_ref = np.where(valid_all, ref - bg_ref, 0.0)
    pks = (sub_ref == maximum_filter(sub_ref, size=31)) & (sub_ref > 30.0 * sig_ref) & (sub_ref < 40.0) & valid_all
    ys, xs = np.nonzero(pks)

    yy, xx = np.mgrid[-half : half + 1, -half : half + 1].astype(np.float64)
    rr = np.hypot(xx, yy)
    m_core = rr <= 2.2
    m_ring1 = (rr >= 0.9) & (rr <= 1.5)
    m_wing = (rr >= 4.0) & (rr <= 8.0)
    m_ann = (rr >= half - 2) & (rr <= half)
    m_cen = rr <= 3.0

    # Sort candidate stars by F158 peak brightness (moderate-to-bright unsaturated stars)
    order = np.argsort(sub_ref[ys, xs])[::-1]
    per_band: dict[str, list[np.ndarray]] = {b: [] for b in BANDS}

    for idx in order:
        y, x = int(ys[idx]), int(xs[idx])
        if x < half + 5 or x >= W - half - 5 or y < half + 5 or y >= H - half - 5:
            continue
        if not valid_all[y - half : y + half + 1, x - half : x + half + 1].all():
            continue

        # Reject galaxies via F158 concentration and single-pixel hot spikes across ALL 7 bands
        p158 = imgs["f158"][y - half : y + half + 1, x - half : x + half + 1].astype(np.float64)
        p158 = p158 - float(np.median(p158[m_ann]))
        c158 = float(np.mean(p158[m_core]))
        w158 = float(np.mean(p158[m_wing]))
        if c158 <= 0 or (w158 / c158) > 0.065 or float(np.max(p158[rr >= 5.5])) > 0.08 * float(p158.max()):
            continue

        band_patches: dict[str, np.ndarray] = {}
        ok = True
        for b in BANDS:
            patch = imgs[b][y - half : y + half + 1, x - half : x + half + 1].astype(np.float64)
            patch = patch - float(np.median(patch[m_ann]))
            pk = float(patch[half, half])
            pmax = float(patch.max())
            if pk <= 0 or pk < 0.65 * pmax:
                ok = False
                break
            ring1_med = float(np.median(patch[m_ring1]))
            core = float(np.mean(patch[m_core]))
            wing = float(np.mean(patch[m_wing]))
            # Real drizzled Roman stars have FWHM ~2.5-3.8 px -> 1-px ring median >= 0.16 * peak
            if core <= 0 or (ring1_med / pmax) < 0.16 or (wing / core) > 0.12:
                ok = False
                break
            if float(np.max(patch[rr >= 6.0])) > 0.12 * pmax:
                ok = False
                break
            # Sub-pixel centroid shift so stacked PSF is not broadened by pixel-phase jitter
            w_cen = np.clip(patch * m_cen, 0.0, None)
            w_sum = float(w_cen.sum())
            if w_sum <= 0:
                ok = False
                break
            dx = float((w_cen * xx).sum() / w_sum)
            dy = float((w_cen * yy).sum() / w_sum)
            if abs(dx) > 0.9 or abs(dy) > 0.9:
                ok = False
                break
            shifted = shift(patch, (-dy, -dx), order=3, mode="nearest")
            s_tot = float(shifted[rr <= half - 1].sum())
            if s_tot <= 0:
                ok = False
                break
            band_patches[b] = np.clip(shifted, 0.0, None) / s_tot

        if not ok:
            continue
        for b in BANDS:
            per_band[b].append(band_patches[b])
        if len(per_band["f158"]) >= max_stars:
            break

    n_stars = len(per_band["f158"])
    if n_stars < 5:
        raise RuntimeError(f"Too few clean multi-band PSF stars found ({n_stars})")

    psfs: dict[str, np.ndarray] = {}
    fwhm_px: dict[str, float] = {}
    for b in BANDS:
        med_psf = np.median(np.stack(per_band[b], axis=0), axis=0)
        med_psf = np.clip(med_psf, 0.0, None)
        med_psf /= float(med_psf.sum())
        psfs[b] = med_psf
        # Radial half-maximum interpolation for accurate FWHM (non-empty 0.5-px bins)
        pk = float(med_psf[half, half])
        r_vals = rr.ravel()
        p_vals = med_psf.ravel()
        bins = np.linspace(0.0, 6.0, 13)
        rc_list = [0.0]
        prof_list = [pk]
        for a, c in itertools.pairwise(bins):
            m = (r_vals > a) & (r_vals <= c)
            if m.any():
                rc_list.append(float(np.mean(r_vals[m])))
                prof_list.append(float(np.mean(p_vals[m])))
        rc = np.array(rc_list)
        prof = np.array(prof_list)
        below = np.where(prof <= 0.5 * pk)[0]
        if len(below) > 0 and below[0] > 0:
            i = int(below[0])
            r_half = rc[i - 1] + (0.5 * pk - prof[i - 1]) / (prof[i] - prof[i - 1]) * (rc[i] - rc[i - 1])
            fwhm_px[b] = float(2.0 * r_half)
        else:
            fwhm_px[b] = float(2.355 * math.sqrt(float((med_psf * rr**2).sum()) / 2.0))

    return psfs, fwhm_px, n_stars


def build_psf_matching_kernel(psf_src: np.ndarray, psf_tgt: np.ndarray, reg: float = 2e-3) -> np.ndarray:
    """Build a Tikhonov-regularized Fourier kernel K such that psf_src * K ≈ psf_tgt."""
    n = psf_src.shape[0]
    pad = n * 2
    s_pad = np.zeros((pad, pad), dtype=np.float64)
    t_pad = np.zeros((pad, pad), dtype=np.float64)
    c = pad // 2
    h = n // 2
    s_pad[c - h : c + h + 1, c - h : c + h + 1] = psf_src
    t_pad[c - h : c + h + 1, c - h : c + h + 1] = psf_tgt
    Fs = np.fft.rfft2(np.fft.ifftshift(s_pad))
    Ft = np.fft.rfft2(np.fft.ifftshift(t_pad))
    # Cosine high-frequency apodization suppresses Fourier ringing
    fy = np.fft.fftfreq(pad)[:, None]
    fx = np.fft.rfftfreq(pad)[None, :]
    freq = np.hypot(fx, fy)
    taper = np.where(freq < 0.35, 1.0, np.where(freq < 0.5, 0.5 * (1.0 + np.cos(math.pi * (freq - 0.35) / 0.15)), 0.0))
    Fk = taper * Ft * np.conj(Fs) / (np.abs(Fs) ** 2 + reg)
    k_full = np.fft.fftshift(np.fft.irfft2(Fk, s=(pad, pad)))
    k = k_full[c - h : c + h + 1, c - h : c + h + 1]
    k /= float(k.sum())
    return k


def sersic_2d(
    x: np.ndarray,
    y: np.ndarray,
    x0: float,
    y0: float,
    re: float,
    n: float,
    q: float,
    phi_rad: float,
    oversample_core: int = 1,
) -> np.ndarray:
    """Unit-peak-normalized 2D elliptical Sérsic profile (b_n via Ciotti & Bertin 1999)."""
    q_c = max(0.25, min(1.0, q))
    n_c = max(0.3, min(8.0, n))
    bn = 2.0 * n_c - 1.0 / 3.0 + 4.0 / (405.0 * n_c) + 46.0 / (25515.0 * n_c * n_c)
    c, s = math.cos(phi_rad), math.sin(phi_rad)
    re_c = max(0.05, re)

    def _eval(xx_in: np.ndarray, yy_in: np.ndarray) -> np.ndarray:
        dx = xx_in - x0
        dy = yy_in - y0
        xp = dx * c + dy * s
        yp = -dx * s + dy * c
        r_ell = np.sqrt(xp * xp + (yp / q_c) ** 2 + 1e-6)
        arg = np.clip(bn * ((r_ell / re_c) ** (1.0 / n_c) - 1.0), -25.0, 50.0)
        return np.exp(-arg)

    out = _eval(x, y)
    if oversample_core > 1 and x.ndim == 2:
        dx_pix = abs(float(x[0, 1] - x[0, 0]))
        core_m = np.hypot(x - x0, y - y0) < 9.0 * dx_pix
        ys_c, xs_c = np.nonzero(core_m)
        if len(ys_c) > 0:
            offs = (np.arange(oversample_core) - (oversample_core - 1) / 2.0) * (dx_pix / oversample_core)
            oy, ox = np.meshgrid(offs, offs, indexing="ij")
            xx_sub = x[ys_c, xs_c, None, None] + ox[None, :, :]
            yy_sub = y[ys_c, xs_c, None, None] + oy[None, :, :]
            out[ys_c, xs_c] = _eval(xx_sub, yy_sub).mean(axis=(1, 2))
    return out


def sie_deflection(
    x: np.ndarray,
    y: np.ndarray,
    theta_e: float,
    q: float,
    phi_rad: float,
    g1: float,
    g2: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Kormann et al. (1994) Singular Isothermal Ellipsoid deflection + external shear."""
    c, s = math.cos(phi_rad), math.sin(phi_rad)
    xp = x * c + y * s
    yp = -x * s + y * c
    q_c = max(0.30, min(0.999, q))
    if q_c > 0.995:
        r = np.sqrt(xp * xp + yp * yp + 1e-6)
        axp = theta_e * xp / r
        ayp = theta_e * yp / r
    else:
        f = math.sqrt(1.0 - q_c * q_c)
        psi = np.sqrt(q_c * q_c * xp * xp + yp * yp + 1e-6)
        pref = theta_e * math.sqrt(q_c) / f
        axp = pref * np.arctan(f * xp / psi)
        ayp = pref * np.arctanh(np.clip(f * yp / (psi + 1e-6), -0.9999, 0.9999))
    ax = axp * c - ayp * s + g1 * x + g2 * y
    ay = axp * s + ayp * c + g2 * x - g1 * y
    return ax, ay


ARM_T = np.linspace(0.0, 1.0, 160)


def log_spiral_arm(xs: np.ndarray, ys: np.ndarray, n_bin: int, p_geo: Any, p_arm: Any) -> np.ndarray:
    """Unlensed log-spiral arm segment in an inclined disk, rendered on a 2x oversampled grid and binned.

    p_geo = (xc, yc, q, phi): disk centre (arcsec), disk axis ratio, disk major-axis angle (rad, CCW from +x).
    p_arm = (r0, k, th0, dth, w, a): r(th) = r0 * exp(k * (th - th0)) for th in [th0, th0 + dth] (disk-plane
    angle in rad, CCW from +x = East); pitch angle = atan(|k|); Gaussian cross-section sigma w (arcsec);
    brightness exp(a * t) along the arm, t in [0, 1].
    """
    xc, yc, q, phi = p_geo
    r0, k, th0, dth, w, a = p_arm
    dx = xs - xc
    dy = ys - yc
    c, s = math.cos(phi), math.sin(phi)
    xp = dx * c + dy * s
    yp = (-dx * s + dy * c) / q
    th = th0 + dth * ARM_T
    r = r0 * np.exp(k * (th - th0))
    cx = r * np.cos(th)
    cy = r * np.sin(th)
    d2 = (xp.ravel()[:, None] - cx[None, :]) ** 2 + (yp.ravel()[:, None] - cy[None, :]) ** 2
    j = np.argmin(d2, axis=1)
    dmin = d2[np.arange(d2.shape[0]), j]
    img = (np.exp(-0.5 * dmin / (w * w)) * np.exp(a * ARM_T[j])).reshape(xs.shape)
    return img.reshape(n_bin, 2, n_bin, 2).mean(axis=(1, 3))


def shear_perturber_axis_pa(g1: float, g2: float) -> float:
    """PA (deg E of N, [0, 180)) of the axis toward a mass that would produce external shear (g1, g2).

    The lens potential term is psi = g1 (x^2 - y^2) / 2 + g2 x y (x = East, y = North). A point mass at
    array angle t gives (g1, g2) = -gamma (cos 2t, sin 2t), so t = atan2(-g2, -g1) / 2.
    """
    t_deg = math.degrees(0.5 * math.atan2(-g2, -g1))
    return array_angle_to_pa_east_of_north(t_deg, 1.0, 1.0)


def fit_deflector_models(
    stamps: dict[str, np.ndarray],
    errs_pix: dict[str, np.ndarray],
    psfs: dict[str, np.ndarray],
    pix_scale: float,
) -> dict[str, Any]:
    """Fit single-Sérsic (joint NIR) and 2-component elliptical deflector models on arc-masked cutouts."""
    n = stamps["f158"].shape[0]
    half = n // 2
    yy, xx = np.mgrid[-half : half + 1, -half : half + 1].astype(np.float64) * pix_scale
    rr = np.hypot(xx, yy)

    # Mask ONLY the actual lensed features using astronomical PA (E of N, +x=East, +y=North):
    #   (1) Primary W/NW/S Einstein arc: 0.42" <= r <= 1.45", PA in [-180, -15] or >= +165
    #   (2) Inner NE counter-image: 0.32" <= r <= 0.82", PA in [+10, +100]
    # This keeps the entire clean outer East/SE half (r = 0.82"-1.50", PA = +10..+165) unmasked,
    # directly constraining the elliptical profile and axis ratio at the Einstein radius!
    pa_e_n = np.degrees(np.arctan2(xx, yy))
    mask_primary = (rr >= 0.42) & (rr <= 1.45) & ((pa_e_n <= -15.0) | (pa_e_n >= 165.0))
    mask_counter = (rr >= 0.32) & (rr <= 0.82) & (pa_e_n >= 10.0) & (pa_e_n <= 100.0)
    arc_mask = mask_primary | mask_counter
    ext_mask = (rr > 1.75) & (stamps["f158"] > 0.08)
    ext_mask = maximum_filter(ext_mask.astype(np.uint8), size=15).astype(bool)
    fit_mask = (rr <= 2.90) & ~arc_mask & ~ext_mask

    nir_bands = ("f106", "f129", "f158", "f184", "f213")

    def weight_map(b: str) -> np.ndarray:
        # 2% surface-brightness modeling floor balances inner core vs. outer halo (r = 1"-2.9")
        sig = np.hypot(np.maximum(errs_pix[b][fit_mask], 1e-4), 0.02 * np.maximum(stamps[b][fit_mask], 0.0))
        return 1.0 / sig

    def eval_single_sersic(p: np.ndarray) -> tuple[np.ndarray, dict[str, np.ndarray], dict[str, float]]:
        x0, y0, re, n_ser, q, phi = p
        prof = sersic_2d(xx, yy, x0, y0, re, n_ser, q, phi, oversample_core=5)
        res_all = []
        mods: dict[str, np.ndarray] = {}
        amps: dict[str, float] = {}
        for b in nir_bands:
            conv = fftconvolve(prof, psfs[b], mode="same")
            w = weight_map(b)
            c_m = conv[fit_mask] * w
            d_m = stamps[b][fit_mask] * w
            amp = max(0.0, float(np.dot(c_m, d_m) / max(1e-12, float(np.dot(c_m, c_m)))))
            mods[b] = amp * conv
            amps[b] = amp
            res_all.append((stamps[b][fit_mask] - mods[b][fit_mask]) * w)
        return np.concatenate(res_all), mods, amps

    p0 = np.array([0.0, 0.0, 1.5, 4.5, 0.66, math.radians(15.0)])
    lo = np.array([-0.15, -0.15, 0.25, 0.8, 0.35, -math.pi / 2])
    hi = np.array([0.15, 0.15, 4.0, 7.5, 0.98, math.pi / 2])
    sol1 = least_squares(lambda p: eval_single_sersic(p)[0], p0, bounds=(lo, hi), max_nfev=300)
    x0_1, y0_1, re_1, n_1, q_1, phi_1 = [float(v) for v in sol1.x]

    # Single-Sérsic evaluated across all 7 bands with shared geometry
    prof1 = sersic_2d(xx, yy, x0_1, y0_1, re_1, n_1, q_1, phi_1, oversample_core=5)
    single_models: dict[str, np.ndarray] = {}
    single_tot_ab: dict[str, float | None] = {}
    for b in BANDS:
        conv = fftconvolve(prof1, psfs[b], mode="same")
        w = weight_map(b)
        amp = max(0.0, float(np.dot(conv[fit_mask] * w, stamps[b][fit_mask] * w) / max(1e-12, float(np.dot(conv[fit_mask] * w, conv[fit_mask] * w)))))
        single_models[b] = amp * conv
        single_tot_ab[b] = ujy_to_ab(mjy_sr_to_ujy(float(single_models[b].sum()), pix_scale))

    # 2-component elliptical model (inner de Vaucouleurs bulge + smooth outer elliptical envelope)
    def eval_two_comp(p: np.ndarray) -> tuple[np.ndarray, dict[str, np.ndarray]]:
        x0, y0, re1, n1, q1, phi1, re2, n2, q2, phi2 = p
        pr1 = sersic_2d(xx, yy, x0, y0, re1, n1, q1, phi1, oversample_core=5)
        pr2 = sersic_2d(xx, yy, x0, y0, re2, n2, q2, phi2, oversample_core=5)
        res_all = []
        mods: dict[str, np.ndarray] = {}
        for b in nir_bands:
            c1 = fftconvolve(pr1, psfs[b], mode="same")
            c2 = fftconvolve(pr2, psfs[b], mode="same")
            w = weight_map(b)
            A = np.column_stack([c1[fit_mask] * w, c2[fit_mask] * w])
            y_v = stamps[b][fit_mask] * w
            coef, *_ = np.linalg.lstsq(A, y_v, rcond=None)
            coef = np.clip(coef, 0.0, None)
            mods[b] = coef[0] * c1 + coef[1] * c2
            res_all.append((stamps[b][fit_mask] - mods[b][fit_mask]) * w)
        return np.concatenate(res_all), mods

    p0_2 = np.array([x0_1, y0_1, 0.80, 4.0, 0.78, phi_1, 2.0, 0.8, 0.65, phi_1])
    lo_2 = np.array([-0.15, -0.15, 0.40, 2.5, 0.55, -math.pi / 2, 1.1, 0.4, 0.55, -math.pi / 2])
    hi_2 = np.array([0.15, 0.15, 2.2, 6.5, 0.99, math.pi / 2, 3.8, 2.5, 0.95, math.pi / 2])
    sol2 = least_squares(lambda p: eval_two_comp(p)[0], p0_2, bounds=(lo_2, hi_2), max_nfev=350)
    x0_2, y0_2, re1, n1, q1, phi1, re2, n2, q2, phi2 = [float(v) for v in sol2.x]

    two_models: dict[str, np.ndarray] = {}
    two_tot_ab: dict[str, float | None] = {}
    bt_f158 = 0.0
    for b in BANDS:
        # Allow tiny <= 0.02" per-band WCS sub-pixel alignment on the shared 2-component profile
        w = weight_map(b)

        def _band_res(dxy: np.ndarray, _b: str = b, _w: np.ndarray = w) -> np.ndarray:
            p1 = sersic_2d(xx, yy, x0_2 + float(dxy[0]), y0_2 + float(dxy[1]), re1, n1, q1, phi1, oversample_core=5)
            p2 = sersic_2d(xx, yy, x0_2 + float(dxy[0]), y0_2 + float(dxy[1]), re2, n2, q2, phi2, oversample_core=5)
            c1 = fftconvolve(p1, psfs[_b], mode="same")
            c2 = fftconvolve(p2, psfs[_b], mode="same")
            A = np.column_stack([c1[fit_mask] * _w, c2[fit_mask] * _w])
            coef, *_ = np.linalg.lstsq(A, stamps[_b][fit_mask] * _w, rcond=None)
            coef = np.clip(coef, 0.0, None)
            return (stamps[_b][fit_mask] - (coef[0] * c1[fit_mask] + coef[1] * c2[fit_mask])) * _w

        sb = least_squares(_band_res, np.array([0.0, 0.0]), bounds=([-0.025, -0.025], [0.025, 0.025]), max_nfev=30)
        p1 = sersic_2d(xx, yy, x0_2 + float(sb.x[0]), y0_2 + float(sb.x[1]), re1, n1, q1, phi1, oversample_core=5)
        p2 = sersic_2d(xx, yy, x0_2 + float(sb.x[0]), y0_2 + float(sb.x[1]), re2, n2, q2, phi2, oversample_core=5)
        c1 = fftconvolve(p1, psfs[b], mode="same")
        c2 = fftconvolve(p2, psfs[b], mode="same")
        A = np.column_stack([c1[fit_mask] * w, c2[fit_mask] * w])
        coef, *_ = np.linalg.lstsq(A, stamps[b][fit_mask] * w, rcond=None)
        coef = np.clip(coef, 0.0, None)
        m1 = coef[0] * c1
        m2 = coef[1] * c2
        two_models[b] = m1 + m2
        two_tot_ab[b] = ujy_to_ab(mjy_sr_to_ujy(float(two_models[b].sum()), pix_scale))
        if b == "f158":
            bt_f158 = float(m1.sum() / max(1e-12, float((m1 + m2).sum())))

    # Enclosed light fraction within R = 0.80" in F213
    f_enc_080 = float(two_models["f213"][rr <= 0.80].sum() / max(1e-12, float(two_models["f213"].sum())))

    return {
        "single_sersic": {
            "x0_arcsec": round(x0_1, 4),
            "y0_arcsec": round(y0_1, 4),
            "re_arcsec": round(re_1, 3),
            "n": round(n_1, 2),
            "q": round(q_1, 3),
            "phi_array_deg": round(math.degrees(phi_1), 2),
            "pa_east_of_north_deg": round(array_angle_to_pa_east_of_north(math.degrees(phi_1), 1.0, 1.0), 2),
            "total_ab": {b: (round(v, 3) if v is not None else None) for b, v in single_tot_ab.items()},
        },
        "two_component": {
            "x0_arcsec": round(x0_2, 4),
            "y0_arcsec": round(y0_2, 4),
            "comp1": {
                "re_arcsec": round(re1, 3),
                "n": round(n1, 2),
                "q": round(q1, 3),
                "pa_east_of_north_deg": round(array_angle_to_pa_east_of_north(math.degrees(phi1), 1.0, 1.0), 2),
            },
            "comp2": {
                "re_arcsec": round(re2, 3),
                "n": round(n2, 2),
                "q": round(q2, 3),
                "pa_east_of_north_deg": round(array_angle_to_pa_east_of_north(math.degrees(phi2), 1.0, 1.0), 2),
            },
            "f158_comp1_flux_fraction": round(bt_f158, 3),
            "f213_enclosed_fraction_r080": round(f_enc_080, 3),
            "total_ab": {b: (round(v, 3) if v is not None else None) for b, v in two_tot_ab.items()},
        },
        "two_models": two_models,
        "single_models": single_models,
    }


def fit_lens_and_impostors(
    res_stamps: dict[str, np.ndarray],
    errs_pix: dict[str, np.ndarray],
    errs_pipe: dict[str, np.ndarray],
    psfs: dict[str, np.ndarray],
    pix_scale: float,
    x0_def: float,
    y0_def: float,
    phi_def_rad: float,
    f_corr_mean: float,
    knot_ra_pa: list[tuple[float, float]],
    refit_alternatives: bool,
) -> dict[str, Any]:
    """2D PSF-convolved SIE vs. unlensed ring/spiral/arm model selection on F062+F087+F106.

    knot_ra_pa: (r arcsec, PA deg E of N) of the 4 knots in the order K1, K2, K3, K4; used only to start and
    bound the 4 free Gaussian clumps when --refit-alternatives is set.
    """
    fit_bands = ("f062", "f087", "f106")
    n = res_stamps["f062"].shape[0]
    half = n // 2
    # Work on central 75x75 (4.125" x 4.125") cutout for fast exact FFT convolutions
    ch = 37
    s0, s1 = half - ch, half + ch + 1
    yy, xx = np.mgrid[-ch : ch + 1, -ch : ch + 1].astype(np.float64) * pix_scale
    rr = np.hypot(xx - x0_def, yy - y0_def)
    ann = (rr >= 0.28) & (rr <= 1.75)

    # Oversample 2x for ray-tracing accuracy
    sub_n = (2 * ch + 1) * 2
    grid1d = (np.arange(sub_n) - (sub_n - 1) / 2.0) * (pix_scale / 2.0)
    xs_sub, ys_sub = np.meshgrid(grid1d, grid1d)

    data_b = {b: res_stamps[b][s0:s1, s0:s1] for b in fit_bands}
    epix_b = {b: np.maximum(errs_pix[b][s0:s1, s0:s1], 1e-4) for b in fit_bands}
    epip_b = {b: np.maximum(errs_pipe[b][s0:s1, s0:s1], 1e-4) for b in fit_bands}
    n_pix = int(ann.sum()) * len(fit_bands)
    n_eff = float(n_pix / (f_corr_mean**2))

    def solve_linear_amplitudes(basis_list: list[np.ndarray]) -> tuple[np.ndarray, dict[str, np.ndarray], float, float]:
        res_pix = []
        chi2_pix = 0.0
        chi2_pipe = 0.0
        mods: dict[str, np.ndarray] = {}
        for b in fit_bands:
            convs = [fftconvolve(m, psfs[b], mode="same") for m in basis_list]
            w = 1.0 / epix_b[b][ann]
            A = np.column_stack([c[ann] * w for c in convs])
            y_v = data_b[b][ann] * w
            if A.shape[1] == 1:
                coef = np.array([max(0.0, float(np.dot(A[:, 0], y_v) / max(1e-12, float(np.dot(A[:, 0], A[:, 0])))))])
            else:
                coef, *_ = np.linalg.lstsq(A, y_v, rcond=None)
                coef = np.clip(coef, 0.0, None)
            mod = sum(float(a) * c for a, c in zip(coef, convs))
            mods[b] = mod
            r_pix = (data_b[b][ann] - mod[ann]) / epix_b[b][ann]
            r_pip = (data_b[b][ann] - mod[ann]) / epip_b[b][ann]
            res_pix.append(r_pix)
            chi2_pix += float(np.sum(r_pix * r_pix))
            chi2_pipe += float(np.sum(r_pip * r_pip))
        return np.concatenate(res_pix), mods, chi2_pix, chi2_pipe

    def render_sie_source(
        xc: float,
        yc: float,
        theta_e: float,
        q_l: float,
        phi_l: float,
        g1: float,
        g2: float,
        sx: float,
        sy: float,
        sr: float,
        sq: float,
        sphi: float,
    ) -> tuple[np.ndarray, float]:
        ax, ay = sie_deflection(xs_sub - xc, ys_sub - yc, theta_e, q_l, phi_l, g1, g2)
        bx = (xs_sub - xc) - ax
        by = (ys_sub - yc) - ay
        img_sub = sersic_2d(bx, by, sx, sy, sr, 1.0, sq, sphi)
        img_bin = img_sub.reshape(2 * ch + 1, 2, 2 * ch + 1, 2).mean(axis=(1, 3))
        src_plane = sersic_2d(xs_sub, ys_sub, sx, sy, sr, 1.0, sq, sphi)
        mu = float(img_sub.sum() / max(1e-12, float(src_plane.sum())))
        return img_bin, mu

    # 1. Pinned-center SIE + external shear, 1 source (10 nonlinear + 3 linear = 13 params)
    def res_sie1_pinned(p: np.ndarray) -> np.ndarray:
        te, ql, phil, g1, g2, sx, sy, sr, sq, sphi = p
        im, _ = render_sie_source(x0_def, y0_def, te, ql, phil, g1, g2, sx, sy, sr, sq, sphi)
        return solve_linear_amplitudes([im])[0]

    p0_sie1 = np.array([0.80, 0.65, phi_def_rad, 0.04, -0.04, -0.04, -0.04, 0.14, 0.70, 0.0])
    lo_sie1 = np.array([0.45, 0.35, -math.pi / 2, -0.25, -0.25, -0.45, -0.45, 0.04, 0.30, -math.pi / 2])
    hi_sie1 = np.array([1.35, 0.99, math.pi / 2, 0.25, 0.25, 0.45, 0.45, 0.45, 1.00, math.pi / 2])
    sol_sie1 = least_squares(res_sie1_pinned, p0_sie1, bounds=(lo_sie1, hi_sie1), max_nfev=300)
    im_sie1, mu_sie1 = render_sie_source(x0_def, y0_def, *sol_sie1.x)
    _, mods_sie1, _, _ = solve_linear_amplitudes([im_sie1])

    # 1b. Free-center SIE + external shear, 1 source (12 nonlinear + 3 linear = 15 params)
    def res_sie1_free(p: np.ndarray) -> np.ndarray:
        xc, yc, te, ql, phil, g1, g2, sx, sy, sr, sq, sphi = p
        im, _ = render_sie_source(xc, yc, te, ql, phil, g1, g2, sx, sy, sr, sq, sphi)
        return solve_linear_amplitudes([im])[0]

    p0_free = np.concatenate([[x0_def, y0_def], sol_sie1.x])
    lo_free = np.concatenate([[-0.35, -0.35], lo_sie1])
    hi_free = np.concatenate([[0.35, 0.35], hi_sie1])
    sol_free = least_squares(res_sie1_free, p0_free, bounds=(lo_free, hi_free), max_nfev=250)
    im_free, mu_free = render_sie_source(*sol_free.x)
    free_dx = float(sol_free.x[0] - x0_def)
    free_dy = float(sol_free.x[1] - y0_def)
    free_dr = float(math.hypot(free_dx, free_dy))

    # 2. Pinned-center SIE + external shear, 2-clump source (11 nonlinear + 6 linear = 17 params)
    def res_sie2(p: np.ndarray) -> np.ndarray:
        te, ql, phil, g1, g2, sx1, sy1, sr1, sx2, sy2, sr2 = p
        im1, _ = render_sie_source(x0_def, y0_def, te, ql, phil, g1, g2, sx1, sy1, sr1, 0.85, 0.0)
        im2, _ = render_sie_source(x0_def, y0_def, te, ql, phil, g1, g2, sx2, sy2, sr2, 0.85, 0.0)
        return solve_linear_amplitudes([im1, im2])[0]

    p0_sie2 = np.array([
        sol_sie1.x[0], sol_sie1.x[1], sol_sie1.x[2], sol_sie1.x[3], sol_sie1.x[4],
        sol_sie1.x[5], sol_sie1.x[6], 0.12,
        sol_sie1.x[5] + 0.08, sol_sie1.x[6] - 0.06, 0.14,
    ])
    lo_sie2 = np.array([0.45, 0.35, -math.pi / 2, -0.25, -0.25, -0.45, -0.45, 0.04, -0.45, -0.45, 0.04])
    hi_sie2 = np.array([1.35, 0.99, math.pi / 2, 0.25, 0.25, 0.45, 0.45, 0.40, 0.45, 0.45, 0.40])
    sol_sie2 = least_squares(res_sie2, p0_sie2, bounds=(lo_sie2, hi_sie2), max_nfev=300)
    te2, ql2, phil2, g1_2, g2_2, sx1, sy1, sr1, sx2, sy2, sr2 = [float(v) for v in sol_sie2.x]
    im2_a, _ = render_sie_source(x0_def, y0_def, te2, ql2, phil2, g1_2, g2_2, sx1, sy1, sr1, 0.85, 0.0)
    im2_b, _ = render_sie_source(x0_def, y0_def, te2, ql2, phil2, g1_2, g2_2, sx2, sy2, sr2, 0.85, 0.0)
    _, mods_sie2, _, _ = solve_linear_amplitudes([im2_a, im2_b])

    # 3. Unlensed m=1,2 azimuthally modulated elliptical ring (10 nonlinear + 3 linear = 13 params)
    def render_ring(p: np.ndarray) -> np.ndarray:
        xc, yc, r0, w_r, q_r, phi_r, a1, p1, a2, p2 = p
        dx = xx - xc
        dy = yy - yc
        c, s = math.cos(phi_r), math.sin(phi_r)
        xp = dx * c + dy * s
        yp = -dx * s + dy * c
        re = np.sqrt(xp * xp + (yp / q_r) ** 2 + 1e-6)
        th = np.arctan2(yp / q_r, xp)
        az = np.clip(1.0 + a1 * np.cos(th - p1) + a2 * np.cos(2.0 * (th - p2)), 0.0, None)
        return np.exp(-0.5 * ((re - r0) / w_r) ** 2) * az

    p0_ring = np.array([x0_def, y0_def, 0.85, 0.14, 0.72, phi_def_rad, 0.4, 2.5, 0.3, 0.5])
    lo_ring = np.array([-0.35, -0.35, 0.40, 0.05, 0.40, -math.pi / 2, 0.0, -math.pi, 0.0, -math.pi])
    hi_ring = np.array([0.35, 0.35, 1.40, 0.45, 1.00, math.pi / 2, 1.5, math.pi, 1.5, math.pi])
    sol_ring = least_squares(lambda p: solve_linear_amplitudes([render_ring(p)])[0], p0_ring, bounds=(lo_ring, hi_ring), max_nfev=300)

    # 4 & 5. Unlensed 1-arm and 2-arm logarithmic spirals (10 nonlinear + 3 linear = 13 params each)
    def render_spiral(p: np.ndarray, n_arms: int) -> np.ndarray:
        xc, yc, r_ref, k_pitch, phi0, w_rad, q_d, phi_d, r_in, r_out = p
        dx = xx - xc
        dy = yy - yc
        c, s = math.cos(phi_d), math.sin(phi_d)
        xp = dx * c + dy * s
        yp = -dx * s + dy * c
        re = np.sqrt(xp * xp + (yp / q_d) ** 2 + 1e-6)
        th = np.arctan2(yp / q_d, xp)
        # Signed distance to nearest logarithmic spiral arm in radians
        th_arm = phi0 + k_pitch * np.log(np.maximum(re, 0.05) / r_ref)
        dphi = np.angle(np.exp(1j * n_arms * (th - th_arm))) / n_arms
        arc_dist = re * np.abs(dphi)
        rad_env = (1.0 / (1.0 + np.exp(-(re - r_in) / 0.08))) * (1.0 / (1.0 + np.exp((re - r_out) / 0.12)))
        return np.exp(-0.5 * (arc_dist / w_rad) ** 2) * rad_env

    lo_sp = np.array([-0.30, -0.30, 0.40, -6.0, -math.pi, 0.05, 0.40, -math.pi / 2, 0.25, 0.80])
    hi_sp = np.array([0.30, 0.30, 1.30, 6.0, math.pi, 0.40, 1.00, math.pi / 2, 0.90, 1.80])

    best_sp1 = None
    for k_init in (-2.5, 2.5):
        p0_sp = np.array([x0_def, y0_def, 0.85, k_init, 0.5, 0.15, 0.70, phi_def_rad, 0.45, 1.35])
        s = least_squares(lambda p: solve_linear_amplitudes([render_spiral(p, 1)])[0], p0_sp, bounds=(lo_sp, hi_sp), max_nfev=250)
        if best_sp1 is None or s.cost < best_sp1.cost:
            best_sp1 = s

    best_sp2 = None
    for k_init in (-2.5, 2.5):
        p0_sp = np.array([x0_def, y0_def, 0.85, k_init, 0.5, 0.15, 0.70, phi_def_rad, 0.45, 1.35])
        s = least_squares(lambda p: solve_linear_amplitudes([render_spiral(p, 2)])[0], p0_sp, bounds=(lo_sp, hi_sp), max_nfev=250)
        if best_sp2 is None or s.cost < best_sp2.cost:
            best_sp2 = s

    # ===== Equal-footing alternatives: each model below gets the same 4 free Gaussian clumps =====
    n_bin = 2 * ch + 1

    def render_blob(xc: float, yc: float, sg: float) -> np.ndarray:
        return np.exp(-0.5 * ((xx - xc) ** 2 + (yy - yc) ** 2) / (sg * sg))

    def clump_bases(p: np.ndarray) -> list[np.ndarray]:
        return [render_blob(float(p[3 * j]), float(p[3 * j + 1]), float(p[3 * j + 2])) for j in range(4)]

    def bases_sie4c(p: np.ndarray) -> list[np.ndarray]:
        return [render_sie_source(x0_def, y0_def, *p[:10])[0], *clump_bases(p[10:])]

    def bases_ring4c(p: np.ndarray) -> list[np.ndarray]:
        return [render_ring(p[:10]), *clump_bases(p[10:])]

    def bases_arm4c(p: np.ndarray) -> list[np.ndarray]:
        return [log_spiral_arm(xs_sub, ys_sub, n_bin, p[0:4], p[4:10]), *clump_bases(p[10:])]

    def bases_armseg4c(p: np.ndarray) -> list[np.ndarray]:
        return [
            log_spiral_arm(xs_sub, ys_sub, n_bin, p[0:4], p[4:10]),
            log_spiral_arm(xs_sub, ys_sub, n_bin, p[0:4], p[10:16]),
            *clump_bases(p[16:]),
        ]

    alt_bases = {
        "sie_plus_4clumps": bases_sie4c,
        "ring_plus_4clumps_unlensed": bases_ring4c,
        "arm_plus_4clumps_unlensed": bases_arm4c,
        "arm_plus_inner_segment_plus_4clumps_unlensed": bases_armseg4c,
    }
    alt_x: dict[str, np.ndarray] = {}
    if refit_alternatives:
        c_p0: list[float] = []
        c_lo: list[float] = []
        c_hi: list[float] = []
        for r_k, pa_k in knot_ra_pa:
            xk = r_k * math.sin(math.radians(pa_k))
            yk = r_k * math.cos(math.radians(pa_k))
            c_p0 += [xk, yk, 0.08]
            c_lo += [xk - 0.3, yk - 0.3, 0.02]
            c_hi += [xk + 0.3, yk + 0.3, 0.35]

        def refit(name: str, starts: list[Any], lo: list[float], hi: list[float]) -> np.ndarray:
            fn = alt_bases[name]
            lo_a = np.asarray(lo, dtype=np.float64)
            hi_a = np.asarray(hi, dtype=np.float64)
            stored = ALT_BEST_FIT.get(name)
            if stored is not None:
                starts = [*starts, stored["x"]]
            best_x, best_c2 = None, math.inf
            for st0 in starts:
                p_start = np.clip(np.asarray(st0, dtype=np.float64), lo_a + 1e-6, hi_a - 1e-6)
                sol = least_squares(lambda p: solve_linear_amplitudes(fn(p))[0], p_start, bounds=(lo_a, hi_a), max_nfev=300)
                c2 = solve_linear_amplitudes(fn(sol.x))[2]
                if c2 < best_c2:
                    best_x, best_c2 = sol.x.copy(), c2
            # Derivative-free polish (the arm renderer is piecewise in its parameters)
            pol = minimize(
                lambda p: solve_linear_amplitudes(fn(p))[2], best_x, method="Powell",
                bounds=list(zip(lo_a, hi_a)), options={"maxfev": 5000, "xtol": 1e-4, "ftol": 1e-7},
            )
            c2_pol = solve_linear_amplitudes(fn(pol.x))[2]
            if c2_pol < best_c2:
                best_x = np.asarray(pol.x, dtype=np.float64)
            print(f"  refit {name}: chi2_pix = {solve_linear_amplitudes(fn(best_x))[2]:.1f}")
            return best_x

        geo_lo = [x0_def - 0.35, y0_def - 0.35, 0.40, -math.pi / 2]
        geo_hi = [x0_def + 0.35, y0_def + 0.35, 1.0, math.pi / 2]
        arm_lo = [0.2, -0.6, -2 * math.pi, 0.3, 0.03, -4.0]
        arm_hi = [1.5, 0.6, 2 * math.pi, 2 * math.pi, 0.40, 4.0]
        alt_x["sie_plus_4clumps"] = refit("sie_plus_4clumps", [[*sol_sie1.x, *c_p0]], [*lo_sie1, *c_lo], [*hi_sie1, *c_hi])
        alt_x["ring_plus_4clumps_unlensed"] = refit(
            "ring_plus_4clumps_unlensed", [[*sol_ring.x, *c_p0]], [*lo_ring, *c_lo], [*hi_ring, *c_hi]
        )
        arm_starts = [  # (geometry, arm); array angle th = 90 deg - PA
            ([x0_def, y0_def, 0.99, 0.0], [0.50, 0.167, 0.0, 4.71, 0.08, 0.0]),  # ridge-matched, pitch ~9.5 deg
            ([x0_def, y0_def, 0.70, phi_def_rad], [0.50, 0.167, 0.0, 4.71, 0.08, 0.0]),
            ([x0_def, y0_def, 0.99, 0.0], [0.55, 0.12, -0.26, 4.9, 0.08, 0.0]),  # pitch ~7 deg
            ([x0_def, y0_def, 0.85, phi_def_rad], [0.45, 0.25, 0.2, 4.3, 0.10, 0.5]),  # pitch ~14 deg
            ([x0_def, y0_def, 0.99, 0.0], [1.10, -0.167, -1.57, 4.71, 0.08, 0.0]),  # opposite winding
            ([x0_def, y0_def, 0.80, phi_def_rad], [0.80, 0.0, 0.0, 4.71, 0.10, 0.0]),  # zero pitch
        ]
        alt_x["arm_plus_4clumps_unlensed"] = refit(
            "arm_plus_4clumps_unlensed", [[*g, *a, *c_p0] for g, a in arm_starts],
            [*geo_lo, *arm_lo, *c_lo], [*geo_hi, *arm_hi, *c_hi],
        )
        xa = list(alt_x["arm_plus_4clumps_unlensed"])
        seg_starts = ([0.55, 0.0, -0.26, 1.9, 0.08, 0.0], [0.6, 0.0, 0.0, 1.5, 0.06, 0.0], [0.5, 0.08, -0.26, 1.83, 0.08, 0.0])
        alt_x["arm_plus_inner_segment_plus_4clumps_unlensed"] = refit(
            "arm_plus_inner_segment_plus_4clumps_unlensed", [[*xa[:10], *sg, *xa[10:]] for sg in seg_starts],
            [*geo_lo, *arm_lo, *arm_lo, *c_lo], [*geo_hi, *arm_hi, *arm_hi, *c_hi],
        )
    else:
        for name in alt_bases:
            stored = ALT_BEST_FIT.get(name)
            if stored is None:
                raise RuntimeError(f"No stored best-fit vector for {name}; run with --refit-alternatives")
            alt_x[name] = np.asarray(stored["x"], dtype=np.float64)

    # Sector masks (centred on the deflector; PA East of North)
    pa_def = np.degrees(np.arctan2(xx - x0_def, yy - y0_def))
    sectors = {
        "inner_NE_r0.30-0.80_PA-15to+105": ann & (rr >= 0.30) & (rr <= 0.80) & (pa_def >= -15.0) & (pa_def <= 105.0),
        "outer_W_arc_r0.60-1.45_PA<=-25_or>=+165": ann & (rr >= 0.60) & (rr <= 1.45) & ((pa_def <= -25.0) | (pa_def >= 165.0)),
        "empty_gap_r0.30-1.45_PA+105to+165": ann & (rr >= 0.30) & (rr <= 1.45) & (pa_def > 105.0) & (pa_def < 165.0),
    }

    def sector_chi2(mods: dict[str, np.ndarray]) -> dict[str, dict[str, float]]:
        out: dict[str, dict[str, float]] = {}
        for sname, sm in sectors.items():
            c2s = sum(float((((data_b[b] - mods[b]) / epix_b[b])[sm] ** 2).sum()) for b in fit_bands)
            out[sname] = {"chi2_pix": round(c2s, 1), "n_pix_3band": int(sm.sum()) * len(fit_bands)}
        return out

    model_defs: list[tuple[str, list[np.ndarray], int, str]] = [
        ("sie_1src_pinned", [im_sie1], 13, "lens: SIE + shear, 1 Sersic source, centre pinned to deflector light"),
        ("sie_1src_free_center", [im_free], 15, "lens: as above with free mass centre"),
        ("sie_2clump_pinned", [im2_a, im2_b], 17, "lens: SIE + shear, 2 source clumps"),
        ("sie_plus_4clumps", bases_sie4c(alt_x["sie_plus_4clumps"]), 37, "lens: SIE-1src + 4 free Gaussian clumps"),
        ("ring_plus_4clumps_unlensed", bases_ring4c(alt_x["ring_plus_4clumps_unlensed"]), 37,
         "unlensed: m=1,2 modulated elliptical ring + 4 free Gaussian clumps"),
        ("arm_plus_4clumps_unlensed", bases_arm4c(alt_x["arm_plus_4clumps_unlensed"]), 37,
         "unlensed: log-spiral arm (free pitch, extent, width, taper, disk plane) + 4 free Gaussian clumps"),
        ("arm_plus_inner_segment_plus_4clumps_unlensed",
         bases_armseg4c(alt_x["arm_plus_inner_segment_plus_4clumps_unlensed"]), 46,
         "unlensed: log-spiral arm + separate inner arc segment + 4 free Gaussian clumps"),
        ("smooth_modulated_ring_no_clumps", [render_ring(sol_ring.x)], 13, "unlensed, smooth (no clumps): modulated ring"),
        ("smooth_1arm_spiral_no_clumps", [render_spiral(best_sp1.x, 1)], 13, "unlensed, smooth (no clumps): 1-arm spiral"),
        ("smooth_2arm_spiral_no_clumps", [render_spiral(best_sp2.x, 2)], 13, "unlensed, smooth (no clumps): 2-arm spiral"),
    ]
    log_n = math.log(n_pix)
    log_neff = math.log(n_eff)
    raw: dict[str, tuple[float, int]] = {}
    table: dict[str, dict[str, Any]] = {}
    for name, bases, k_params, desc in model_defs:
        _, mods, c2_pix, c2_pip = solve_linear_amplitudes(bases)
        raw[name] = (c2_pix, k_params)
        dof = n_pix - k_params
        table[name] = {
            "description": desc,
            "k_params": k_params,
            "chi2_pix": round(c2_pix, 1),
            "chi2_dof_pix": round(c2_pix / dof, 3),
            "chi2_dof_pipe": round(c2_pip / dof, 3),
            "bic_pix": round(c2_pix + k_params * log_n, 1),
            "bic_eff": round(c2_pix / (f_corr_mean**2) + k_params * log_neff, 1),
            "sector_chi2_pix": sector_chi2(mods),
        }
    for name, m in table.items():
        c2a, ka = raw[name]
        for ref in ("sie_1src_pinned", "sie_plus_4clumps"):
            c2b, kb = raw[ref]
            tag = "sie1" if ref == "sie_1src_pinned" else "sie_plus_4clumps"
            m[f"delta_bic_pix_vs_{tag}"] = round((c2a - c2b) + (ka - kb) * log_n, 1)
            m[f"delta_bic_eff_vs_{tag}"] = round((c2a - c2b) / (f_corr_mean**2) + (ka - kb) * log_neff, 1)

    stored_check = {}
    for name in alt_bases:
        stored = ALT_BEST_FIT.get(name)
        stored_check[name] = {
            "stored_chi2_pix": stored["chi2_pix"] if stored is not None else None,
            "this_run_chi2_pix": round(raw[name][0], 3),
            "reproduces": bool(abs(raw[name][0] - stored["chi2_pix"]) < 0.05) if stored is not None else None,
        }

    # Magnification of the 2-clump model: amplitude-weighted over the two source clumps, per band
    def band_amplitudes(basis_list: list[np.ndarray]) -> dict[str, np.ndarray]:
        out = {}
        for b in fit_bands:
            convs = [fftconvolve(m, psfs[b], mode="same") for m in basis_list]
            w = 1.0 / epix_b[b][ann]
            A = np.column_stack([c[ann] * w for c in convs])
            coef, *_ = np.linalg.lstsq(A, data_b[b][ann] * w, rcond=None)
            out[b] = np.clip(coef, 0.0, None)
        return out

    _, mu2_a = render_sie_source(x0_def, y0_def, te2, ql2, phil2, g1_2, g2_2, sx1, sy1, sr1, 0.85, 0.0)
    _, mu2_b = render_sie_source(x0_def, y0_def, te2, ql2, phil2, g1_2, g2_2, sx2, sy2, sr2, 0.85, 0.0)
    s2_a = float(sersic_2d(xs_sub, ys_sub, sx1, sy1, sr1, 1.0, 0.85, 0.0).sum())
    s2_b = float(sersic_2d(xs_sub, ys_sub, sx2, sy2, sr2, 1.0, 0.85, 0.0).sum())
    amps2 = band_amplitudes([im2_a, im2_b])
    mu2_band = {
        b: round(float((amps2[b][0] * mu2_a * s2_a + amps2[b][1] * mu2_b * s2_b) / max(1e-12, amps2[b][0] * s2_a + amps2[b][1] * s2_b)), 2)
        for b in fit_bands
    }

    def angle_diff_deg(a_rad: float, b_rad: float) -> float:
        d = (math.degrees(a_rad - b_rad) + 90.0) % 180.0 - 90.0
        return abs(d)

    te1, ql1, phil1, g1_1, g2_1 = [float(v) for v in sol_sie1.x[:5]]
    x4 = alt_x["sie_plus_4clumps"]
    table["sie_1src_pinned"].update({
        "theta_e_arcsec": round(te1, 4),
        "q_lens": round(ql1, 3),
        "pa_lens_east_of_north_deg": round(array_angle_to_pa_east_of_north(math.degrees(phil1), 1.0, 1.0), 2),
        "delta_pa_mass_light_deg": round(angle_diff_deg(phil1, phi_def_rad), 2),
        "shear_g1": round(g1_1, 3),
        "shear_g2": round(g2_1, 3),
        "shear_gamma": round(math.hypot(g1_1, g2_1), 3),
        "shear_perturber_axis_pa_east_of_north_deg": round(shear_perturber_axis_pa(g1_1, g2_1), 1),
        "magnification_mu": round(mu_sie1, 2),
    })
    table["sie_1src_free_center"].update({
        "theta_e_arcsec": round(float(sol_free.x[2]), 4),
        "dx_arcsec": round(free_dx, 4),
        "dy_arcsec": round(free_dy, 4),
        "offset_arcsec": round(free_dr, 4),
        "offset_px": round(free_dr / pix_scale, 2),
        "magnification_mu": round(mu_free, 2),
    })
    table["sie_2clump_pinned"].update({
        "theta_e_arcsec": round(te2, 4),
        "q_lens": round(ql2, 3),
        "pa_lens_east_of_north_deg": round(array_angle_to_pa_east_of_north(math.degrees(phil2), 1.0, 1.0), 2),
        "delta_pa_mass_light_deg": round(angle_diff_deg(phil2, phi_def_rad), 2),
        "shear_gamma": round(math.hypot(g1_2, g2_2), 3),
        "shear_perturber_axis_pa_east_of_north_deg": round(shear_perturber_axis_pa(g1_2, g2_2), 1),
        "magnification_mu_per_band": mu2_band,
        "magnification_mu_mean_3band": round(float(np.mean(list(mu2_band.values()))), 2),
    })
    table["sie_plus_4clumps"].update({
        "theta_e_arcsec": round(float(x4[0]), 4),
        "q_lens": round(float(x4[1]), 3),
        "shear_gamma": round(math.hypot(float(x4[3]), float(x4[4])), 3),
        "shear_perturber_axis_pa_east_of_north_deg": round(shear_perturber_axis_pa(float(x4[3]), float(x4[4])), 1),
    })
    for name in ("arm_plus_4clumps_unlensed", "arm_plus_inner_segment_plus_4clumps_unlensed"):
        xa_ = alt_x[name]
        table[name].update({
            "arm_pitch_deg": round(math.degrees(math.atan(abs(float(xa_[5])))), 1),
            "arm_extent_deg": round(math.degrees(float(xa_[7])), 0),
            "arm_width_sigma_arcsec": round(float(xa_[8]), 3),
        })
        if name.startswith("arm_plus_inner"):
            table[name].update({
                "segment_pitch_deg": round(math.degrees(math.atan(abs(float(xa_[11])))), 1),
                "segment_extent_deg": round(math.degrees(float(xa_[13])), 0),
                "segment_start_radius_arcsec": round(float(xa_[10]), 3),
            })

    return {
        "n_pix_3band": n_pix,
        "n_eff_3band": round(n_eff, 1),
        "f_corr_mean": round(f_corr_mean, 3),
        "annulus_arcsec": [0.28, 1.75],
        "alternatives_mode": "refit (--refit-alternatives)" if refit_alternatives else "evaluated at stored ALT_BEST_FIT vectors",
        "stored_vector_check": stored_check,
        "notes": [
            "chi2 uses the empirical pixel-RMS noise map; bic_eff divides chi2 by f_corr^2 and uses N_eff = N_pix / f_corr^2.",
            "All '+4clumps' models share the same 4 free Gaussian clumps (x, y, sigma) with free per-band amplitudes.",
            "Fits are multi-start local optimisations (least squares + Powell), not a global search.",
            "shear_perturber_axis_pa: axis (mod 180 deg) toward a mass that would produce the fitted external shear.",
        ],
        "models": table,
        "best_fit_param_vectors": {k: [float(v) for v in x] for k, x in alt_x.items()},
        "models_sie2_3band": mods_sie2,
        "models_sie1_3band": mods_sie1,
        "crop_half": ch,
    }


def two_redshift_sed_test(
    def_ujy: dict[str, float],
    def_err: dict[str, float],
    arc_ujy: dict[str, float],
    arc_err: dict[str, float],
) -> dict[str, Any]:
    """Self-contained 7-band (0.62-2.13 um) photometric SED test of z_S == z_L vs. free (z_L, z_S).

    Uses smooth physically motivated rest-frame templates spanning passive early-type galaxies
    (strong 4000 A / Balmer break + red optical/NIR continuum) and young star-forming galaxies
    (blue UV slope + moderate Balmer break + [OII]/Hbeta/[OIII]/Halpha emission + Calzetti dust).
    """
    lam_obs = np.array([BAND_LAMBDA_UM[b] for b in BANDS], dtype=np.float64)
    y_d = np.array([def_ujy[b] for b in BANDS], dtype=np.float64)
    e_d = np.array([max(def_err[b], 0.03 * def_ujy[b]) for b in BANDS], dtype=np.float64)
    y_a = np.array([arc_ujy[b] for b in BANDS], dtype=np.float64)
    e_a = np.array([max(arc_err[b], 0.03 * arc_ujy[b]) for b in BANDS], dtype=np.float64)

    def calzetti_k(lam_rest_um: np.ndarray) -> np.ndarray:
        k = np.where(
            lam_rest_um < 0.63,
            2.659 * (-2.156 + 1.509 / lam_rest_um - 0.198 / lam_rest_um**2 + 0.011 / lam_rest_um**3) + 4.05,
            2.659 * (-1.857 + 1.040 / lam_rest_um) + 4.05,
        )
        return np.clip(k, 0.0, 20.0)

    def eval_template(lam_rest_um: np.ndarray, kind: str, av: float, ew_hb: float) -> np.ndarray:
        # Smooth rest-frame f_nu templates calibrated to match passive E and young SF continua
        if kind == "passive_old":
            brk = 0.18 + 0.82 / (1.0 + np.exp(-(lam_rest_um - 0.395) / 0.022))
            cont = brk * (lam_rest_um / 0.55) ** 1.35 / (1.0 + 0.25 * (lam_rest_um / 1.4) ** 2)
        elif kind == "passive_med":
            brk = 0.22 + 0.78 / (1.0 + np.exp(-(lam_rest_um - 0.390) / 0.025))
            cont = brk * (lam_rest_um / 0.55) ** 1.10 / (1.0 + 0.25 * (lam_rest_um / 1.4) ** 2)
        elif kind == "sf_young":
            brk = 0.55 + 0.45 / (1.0 + np.exp(-(lam_rest_um - 0.375) / 0.020))
            cont = brk * (lam_rest_um / 0.55) ** (-0.15)
        elif kind == "sf_burst":
            brk = 0.68 + 0.32 / (1.0 + np.exp(-(lam_rest_um - 0.370) / 0.018))
            cont = brk * (lam_rest_um / 0.55) ** (-0.40)
        else:  # intermediate disk/Sbc
            brk = 0.38 + 0.62 / (1.0 + np.exp(-(lam_rest_um - 0.385) / 0.024))
            cont = brk * (lam_rest_um / 0.55) ** 0.55 / (1.0 + 0.20 * (lam_rest_um / 1.5) ** 2)

        # Nebular emission lines ([OII] 3727, Hbeta 4861, [OIII] 5007, Halpha 6563) in ~15% broadbands
        if ew_hb > 0:
            lines = [(0.3727, 1.2), (0.4861, 1.0), (0.5007, 2.5), (0.6563, 2.9)]
            boost = np.zeros_like(lam_rest_um)
            for l0, rel in lines:
                sig = 0.08 * l0
                boost += (rel * ew_hb / 1000.0) * np.exp(-0.5 * ((lam_rest_um - l0) / sig) ** 2) / (0.15 * l0)
            cont = cont * (1.0 + boost)

        # Calzetti attenuation
        atten = 10.0 ** (-0.4 * av * calzetti_k(lam_rest_um) / 4.05)
        # Simple Lyman-alpha IGM cutoff below 0.1216 um
        igm = np.where(lam_rest_um < 0.1216, 0.2, 1.0)
        return cont * atten * igm

    z_grid = np.round(np.arange(0.20, 2.65, 0.05), 2)
    tpl_grid = [
        (k, av, ew)
        for k in ("passive_old", "passive_med", "disk_sbc", "sf_young", "sf_burst")
        for av in (0.0, 0.2, 0.4, 0.7, 1.0)
        for ew in ((0.0,) if k.startswith("passive") else (0.0, 20.0, 50.0, 100.0))
    ]

    def min_chi2_at_z(y: np.ndarray, e: np.ndarray, z: float) -> tuple[float, tuple[str, float, float]]:
        lr = lam_obs / (1.0 + z)
        best_c2 = 1e18
        best_t = ("", 0.0, 0.0)
        w = 1.0 / (e * e)
        for k, av, ew in tpl_grid:
            m = eval_template(lr, k, av, ew)
            scale = float(np.sum(m * y * w) / max(1e-30, float(np.sum(m * m * w))))
            c2 = float(np.sum(((y - scale * m) / e) ** 2))
            if c2 < best_c2:
                best_c2 = c2
                best_t = (k, av, ew)
        return best_c2, best_t

    c2_def = []
    c2_arc = []
    meta_def = []
    meta_arc = []
    for z in z_grid:
        cd, td = min_chi2_at_z(y_d, e_d, float(z))
        ca, ta = min_chi2_at_z(y_a, e_a, float(z))
        c2_def.append(cd)
        c2_arc.append(ca)
        meta_def.append(td)
        meta_arc.append(ta)

    c2_def_arr = np.array(c2_def)
    c2_arc_arr = np.array(c2_arc)
    id_best = int(np.argmin(c2_def_arr))
    ia_best = int(np.argmin(c2_arc_arr))
    c2_same = c2_def_arr + c2_arc_arr
    is_best = int(np.argmin(c2_same))

    chi2_two_z = float(c2_def_arr[id_best] + c2_arc_arr[ia_best])
    chi2_same_z = float(c2_same[is_best])
    delta_chi2 = float(chi2_same_z - chi2_two_z)
    sigma_rej = float(math.sqrt(max(0.0, delta_chi2)))

    i085 = int(np.argmin(np.abs(z_grid - 0.85)))
    return {
        "def_chi2_at_z0.85": round(float(c2_def_arr[i085]), 2),
        "def_template_at_z0.85": meta_def[i085][0],
        "def_chi2_best_minus_z0.85": round(float(c2_def_arr[id_best] - c2_def_arr[i085]), 2),
        "z_def_best": float(z_grid[id_best]),
        "def_template": meta_def[id_best][0],
        "def_chi2": round(float(c2_def_arr[id_best]), 2),
        "z_arc_best": float(z_grid[ia_best]),
        "arc_template": meta_arc[ia_best][0],
        "arc_chi2": round(float(c2_arc_arr[ia_best]), 2),
        "z_same_best": float(z_grid[is_best]),
        "chi2_two_z": round(chi2_two_z, 2),
        "chi2_same_z": round(chi2_same_z, 2),
        "delta_chi2_same_vs_two_z": round(delta_chi2, 2),
        "same_z_rejection_sigma": round(sigma_rej, 2),
    }


def flat_lcdm_ang_diam_mpc(z1: float, z2: float, h0: float = 70.0, om: float = 0.3) -> float:
    """Angular diameter distance D_A(z1, z2) in Mpc for flat LambdaCDM."""
    c_kms = 299792.458
    zs = np.linspace(z1, z2, 2000)
    ez = np.sqrt(om * (1.0 + zs) ** 3 + (1.0 - om))
    dc = (c_kms / h0) * float(np.trapezoid(1.0 / ez, zs))
    return dc / (1.0 + z2)


def lensing_mass_table(theta_e_arcsec: float) -> list[dict[str, float]]:
    """Compute physical Einstein radius, enclosed mass, and SIE velocity dispersion across (z_d, z_s)."""
    c_kms = 299792.458
    g_msun_mpc = 4.30091e-9  # (km/s)^2 Mpc / Msun
    te_rad = math.radians(theta_e_arcsec / 3600.0)
    rows = []
    for zd, zs in [(0.768, 1.35), (0.844, 1.35), (0.844, 1.50), (0.844, 1.70), (0.844, 2.00)]:
        dd = flat_lcdm_ang_diam_mpc(0.0, zd)
        ds = flat_lcdm_ang_diam_mpc(0.0, zs)
        dds = flat_lcdm_ang_diam_mpc(zd, zs)
        re_kpc = dd * te_rad * 1000.0
        sigma_sie = c_kms * math.sqrt(te_rad * ds / (4.0 * math.pi * dds))
        m_e = (c_kms**2 / (4.0 * g_msun_mpc)) * (dd * ds / dds) * (te_rad**2)
        rows.append(
            {
                "z_lens": zd,
                "z_source": zs,
                "r_e_kpc": round(re_kpc, 2),
                "sigma_sie_kms": round(sigma_sie, 1),
                "m_e_1e11_msun": round(m_e / 1e11, 2),
            }
        )
    return rows


def to_asinh_rgb(r: np.ndarray, g: np.ndarray, b: np.ndarray, scale: float, stretch: float = 0.08) -> np.ndarray:
    """Convert 3 flux arrays into an asinh-stretched uint8 RGB image (same array orientation)."""
    stack = np.stack([r, g, b], axis=-1)
    norm = np.arcsinh(np.clip(stack / scale, -0.5, 50.0) / stretch) / np.arcsinh(1.0 / stretch)
    return np.clip(norm * 255.0, 0, 255).astype(np.uint8)


def save_north_up_east_left_webp(rgb_array: np.ndarray, out_path: pathlib.Path, size: int = 512) -> int:
    """Flip (+x=East, +y=North) array to astronomical North-up, East-left PIL image and save <=150 KB WebP."""
    # Row 0 (top) = max y (North); Col 0 (left) = max x (East) -> flip both axes
    oriented = rgb_array[::-1, ::-1, :]
    img = Image.fromarray(oriented, mode="RGB").resize((size, size), Image.Resampling.BICUBIC)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "WEBP", quality=84, method=6)
    return int(out_path.stat().st_size)


def main() -> None:
    ap = argparse.ArgumentParser(description="Reproduce 7-band analysis of Roman lens J162850.04+750754.6.")
    ap.add_argument("--data-dir", type=pathlib.Path, default=pathlib.Path("roman_248p76x44y49_cache"))
    ap.add_argument("--out-json", type=pathlib.Path, default=pathlib.Path("findings/code/roman-j162850-750754/results.json"))
    ap.add_argument("--assets-dir", type=pathlib.Path, default=pathlib.Path("findings/assets/roman-j162850-750754"))
    ap.add_argument(
        "--refit-alternatives", action="store_true",
        help="Rerun the multi-start fits of the 4-clump models (about 1.5 extra minutes) instead of evaluating stored vectors.",
    )
    args = ap.parse_args()

    # 1. Load all 7 Roman L3 skycell coadds & verify provenance, WCS orientation, and pixel flags
    imgs: dict[str, np.ndarray] = {}
    errs_pipe_full: dict[str, np.ndarray] = {}
    weights: dict[str, np.ndarray] = {}
    band_meta: dict[str, Any] = {}
    cx = cy = 0.0
    pix_scale = 0.055

    for b in BANDS:
        path = ensure_asdf_file(args.data_dir, b)
        with asdf.open(path, memmap=True) as af:
            rom = af["roman"]
            wcs = rom["meta"]["wcs"]
            if b == "f062":
                x0, y0 = wcs.world_to_pixel_values(INIT_RA_DEG, INIT_DEC_DEG)
                cx, cy = float(x0), float(y0)
                ra0, dec0 = wcs.pixel_to_world_values(cx, cy)
                ra_x, _ = wcs.pixel_to_world_values(cx + 1.0, cy)
                _, dec_y = wcs.pixel_to_world_values(cx, cy + 1.0)
                dx_e = (ra_x - ra0) * math.cos(math.radians(dec0)) * 3600.0
                dy_n = (dec_y - dec0) * 3600.0
                pix_scale = float(0.5 * (abs(dx_e) + abs(dy_n)))
                if not (dx_e > 0 and dy_n > 0):
                    raise RuntimeError(f"Unexpected WCS orientation dx_e={dx_e}, dy_n={dy_n}")

            ix, iy = round(cx), round(cy)
            # Load full skycell for high-S/N multi-band PSF star stacking (~100 MB/band)
            y0s, y1s = 0, rom["data"].shape[0]
            x0s, x1s = 0, rom["data"].shape[1]
            imgs[b] = np.asarray(rom["data"][y0s:y1s, x0s:x1s], dtype=np.float32)
            errs_pipe_full[b] = np.asarray(rom["err"][y0s:y1s, x0s:x1s], dtype=np.float32)
            weights[b] = np.asarray(rom["weight"][y0s:y1s, x0s:x1s], dtype=np.float32)

            # Check local 81x81 (4.45" x 4.45") integrity & context exposure bitmask
            ctx_box = np.asarray(rom["context"][0, iy - 40 : iy + 41, ix - 40 : ix + 41])
            d_box = np.asarray(rom["data"][iy - 40 : iy + 41, ix - 40 : ix + 41])
            w_box = np.asarray(rom["weight"][iy - 40 : iy + 41, ix - 40 : ix + 41])
            e_box = np.asarray(rom["err"][iy - 40 : iy + 41, ix - 40 : ix + 41])
            uniq_ctx = sorted({int(v) for v in np.unique(ctx_box)})
            # Decode bitmask bits against individual_image_meta
            n_local_exp = uniq_ctx[0].bit_count() if len(uniq_ctx) == 1 else -1
            indiv = rom["meta"]["individual_image_meta"]
            det_list = []
            local_exp_s = 0.0
            if len(uniq_ctx) == 1:
                bits = [bit for bit in range(32) if (uniq_ctx[0] >> bit) & 1]
                det_col = list(indiv["instrument"]["detector"])
                exp_col = list(indiv["exposure"]["effective_exposure_time"])
                for bit in bits:
                    det_list.append(str(det_col[bit]))
                    local_exp_s += float(exp_col[bit])

            # Refine Gaussian-weighted core centroid in each band
            cbox = np.asarray(rom["data"][iy - 4 : iy + 5, ix - 4 : ix + 5], dtype=np.float64)
            gy, gx = np.mgrid[-4:5, -4:5].astype(np.float64)
            gw = np.exp(-0.5 * (gx * gx + gy * gy) / (1.5**2)) * np.clip(cbox, 0.0, None)
            bx_c = ix + float((gw * gx).sum() / gw.sum())
            by_c = iy + float((gw * gy).sum() / gw.sum())
            bra, bdec = wcs.pixel_to_world_values(bx_c, by_c)

            band_meta[b] = {
                "gwcs_core_ra_deg": round(float(bra), 7),
                "gwcs_core_dec_deg": round(float(bdec), 7),
                "context_unique": uniq_ctx,
                "local_n_exp": n_local_exp,
                "local_detectors": det_list,
                "local_exposure_s": round(local_exp_s, 2),
                "skycell_mean_exposure_s": round(float(rom["meta"]["coadd_info"]["exposure_time"]), 2),
                "nan_pixels_4p45arcsec": int((~np.isfinite(d_box)).sum()),
                "zero_weight_pixels_4p45arcsec": int((w_box <= 0).sum()),
                "zero_err_pixels_4p45arcsec": int((e_box <= 0).sum()),
            }
            if b == "f158":
                # Local indices of core inside sub-frame
                local_cx = bx_c - x0s
                local_cy = by_c - y0s

    # 2. Extract clean multi-band empirical star PSFs (rejecting hot-pixel spikes)
    psfs, fwhm_px, n_psf_stars = extract_clean_multiband_psfs(imgs, weights, psf_size=25, max_stars=60)

    # 3. Global sky (r > 5"), drizzle noise covariance, and calibrated 127x127 (7.0" x 7.0") cutouts
    cut_h = 63  # 127x127 = 6.985" x 6.985"
    icx, icy = round(local_cx), round(local_cy)
    sky_h = 220  # 24" x 24" box for global sky & empirical aperture noise
    sy_grid, sx_grid = np.mgrid[-sky_h : sky_h + 1, -sky_h : sky_h + 1].astype(np.float64) * pix_scale
    srr = np.hypot(sx_grid, sy_grid)

    stamps: dict[str, np.ndarray] = {}
    errs_pipe: dict[str, np.ndarray] = {}
    errs_pix: dict[str, np.ndarray] = {}
    ap_err_emp_ujy: dict[str, float] = {}
    noise_audit: dict[str, Any] = {}
    rng = np.random.default_rng(42)

    # Pre-build clean empty-sky mask across all bands at r > 5"
    sky_valid = srr > 5.0
    for b in BANDS:
        box = imgs[b][icy - sky_h : icy + sky_h + 1, icx - sky_h : icx + sky_h + 1].astype(np.float64)
        med0, std0 = sigma_clipped_stats(box[srr > 5.0])
        src_dil = maximum_filter((box > med0 + 3.0 * std0).astype(np.uint8), size=11).astype(bool)
        sky_valid &= np.isfinite(box) & ~src_dil

    yy_ap, xx_ap = np.mgrid[-5:6, -5:6].astype(np.float64) * pix_scale
    ap_mask_022 = np.hypot(xx_ap, yy_ap) <= 0.22
    sky_ys, sky_xs = np.nonzero(sky_valid)
    keep_sky = (sky_ys > 10) & (sky_ys < 2 * sky_h - 10) & (sky_xs > 10) & (sky_xs < 2 * sky_h - 10)
    sky_ys, sky_xs = sky_ys[keep_sky], sky_xs[keep_sky]
    pick = rng.choice(len(sky_ys), size=min(400, len(sky_ys)), replace=False)

    for b in BANDS:
        box = imgs[b][icy - sky_h : icy + sky_h + 1, icx - sky_h : icx + sky_h + 1].astype(np.float64)
        ebox = errs_pipe_full[b][icy - sky_h : icy + sky_h + 1, icx - sky_h : icx + sky_h + 1].astype(np.float64)
        sky_med, sky_std = sigma_clipped_stats(box[sky_valid])
        err_pipe_med = float(np.median(ebox[sky_valid]))
        # Drizzle lag-1 autocorrelation & 4x4 block correlation factor f_corr
        bsub = box - sky_med
        m_pair = sky_valid[:, :-1] & sky_valid[:, 1:]
        r_lag1 = float(np.corrcoef(bsub[:, :-1][m_pair], bsub[:, 1:][m_pair])[0, 1])
        # 4x4 block std vs uncorrelated std / 4
        nb = (box.shape[0] // 4) * 4
        b4 = bsub[:nb, :nb].reshape(nb // 4, 4, nb // 4, 4).mean(axis=(1, 3))
        v4 = sky_valid[:nb, :nb].reshape(nb // 4, 4, nb // 4, 4).all(axis=(1, 3))
        _, std4 = sigma_clipped_stats(b4[v4])
        f_corr4 = float(std4 * 4.0 / max(1e-9, sky_std))

        # Empirical r=0.22" sky aperture RMS
        ap_fluxes = [
            float(bsub[sky_ys[i] - 5 : sky_ys[i] + 6, sky_xs[i] - 5 : sky_xs[i] + 6][ap_mask_022].sum())
            for i in pick
        ]
        _, ap_std_mjy_sr = sigma_clipped_stats(np.array(ap_fluxes))
        ap_err_emp_ujy[b] = mjy_sr_to_ujy(ap_std_mjy_sr, pix_scale)

        stamps[b] = imgs[b][icy - cut_h : icy + cut_h + 1, icx - cut_h : icx + cut_h + 1].astype(np.float64) - sky_med
        errs_pipe[b] = errs_pipe_full[b][icy - cut_h : icy + cut_h + 1, icx - cut_h : icx + cut_h + 1].astype(np.float64)
        # Rescale pipeline error map to empirical pixel-to-pixel RMS while preserving spatial Poisson variance
        errs_pix[b] = errs_pipe[b] * (sky_std / max(1e-9, err_pipe_med))

        noise_audit[b] = {
            "sky_med_mjy_sr": round(sky_med, 5),
            "std_sky_mjy_sr": round(sky_std, 5),
            "err_pipe_sky_mjy_sr": round(err_pipe_med, 5),
            "err_pipe_over_std_sky": round(err_pipe_med / max(1e-9, sky_std), 3),
            "lag1_corr": round(r_lag1, 3),
            "f_corr_4x4": round(f_corr4, 3),
            "psf_fwhm_arcsec": round(fwhm_px[b] * pix_scale, 3),
            "emp_ap022_err_ujy": round(ap_err_emp_ujy[b], 4),
        }

    # 4. Deflector single-Sérsic + 2-component elliptical subtraction
    def_fit = fit_deflector_models(stamps, errs_pix, psfs, pix_scale)
    res_stamps = {b: stamps[b] - def_fit["two_models"][b] for b in BANDS}

    # 5. PSF-homogenized 7-band 4-knot photometry & strict achromaticity chi2 / p
    kernels = {b: (np.eye(1) if b == "f213" else build_psf_matching_kernel(psfs[b], psfs["f213"])) for b in BANDS}
    hom_res = {b: (res_stamps[b] if b == "f213" else fftconvolve(res_stamps[b], kernels[b], mode="same")) for b in BANDS}
    hom_def = {b: (def_fit["two_models"][b] if b == "f213" else fftconvolve(def_fit["two_models"][b], kernels[b], mode="same")) for b in BANDS}
    hom_raw = {b: (stamps[b] if b == "f213" else fftconvolve(stamps[b], kernels[b], mode="same")) for b in BANDS}

    # Verify PSF homogenization encircled energy at r = 0.22"
    ph = psfs["f213"].shape[0] // 2
    pyy, pxx = np.mgrid[-ph : ph + 1, -ph : ph + 1].astype(np.float64) * pix_scale
    pee_m = np.hypot(pxx, pyy) <= 0.22
    hom_ee022 = {
        b: round(float((psfs[b] if b == "f213" else fftconvolve(psfs[b], kernels[b], mode="same"))[pee_m].sum()), 4)
        for b in BANDS
    }

    # Locate the 4 bright lensed knot peaks on the combined optical residual (F062+F087+F106)
    opt_comb = (res_stamps["f062"] / noise_audit["f062"]["std_sky_mjy_sr"]
                + res_stamps["f087"] / noise_audit["f087"]["std_sky_mjy_sr"]
                + res_stamps["f106"] / noise_audit["f106"]["std_sky_mjy_sr"]) / math.sqrt(3.0)
    yy_c, xx_c = np.mgrid[-cut_h : cut_h + 1, -cut_h : cut_h + 1].astype(np.float64) * pix_scale
    rr_c = np.hypot(xx_c, yy_c)
    # Astronomical PA East of North in [-180, +180): +x = East, +y = North -> atan2(x, y)
    pa_c = np.degrees(np.arctan2(xx_c, yy_c))

    # Define non-overlapping angular sectors in astronomical PA (E of N) for the 4 knots
    knot_sectors = {
        "K1_South_Arc": (0.70, 1.35, -175.0, -125.0),
        "K2_NE_Counter": (0.35, 0.80, 25.0, 95.0),
        "K3_NW_Cusp": (0.60, 1.15, -70.0, -25.0),
        "K4_W_Cusp": (0.60, 1.15, -110.0, -70.0),
    }
    knots: dict[str, Any] = {}
    for kname, (rlo, rhi, palo, pahi) in knot_sectors.items():
        sm = (rr_c >= rlo) & (rr_c <= rhi) & (pa_c >= palo) & (pa_c <= pahi)
        vals = np.where(sm, opt_comb, -1e9)
        ky, kx = np.unravel_index(int(np.argmax(vals)), vals.shape)
        x_a = float(xx_c[ky, kx])
        y_a = float(yy_c[ky, kx])
        r_a = float(math.hypot(x_a, y_a))
        pa_a = float(math.degrees(math.atan2(x_a, y_a)))
        ap = np.hypot(xx_c - x_a, yy_c - y_a) <= 0.22
        sed_ujy: dict[str, float] = {}
        sed_err: dict[str, float] = {}
        sed_ab: dict[str, float | None] = {}
        sed_ab_err: dict[str, float | None] = {}
        def_bg_ujy: dict[str, float] = {}
        for b in BANDS:
            flx = mjy_sr_to_ujy(float(hom_res[b][ap].sum()), pix_scale)
            dbg = mjy_sr_to_ujy(float(hom_def[b][ap].sum()), pix_scale)
            # Combine empirical sky aperture RMS with Poisson photon noise from local pipeline err
            epip_sum = mjy_sr_to_ujy(math.sqrt(float(np.sum(errs_pipe[b][ap] ** 2))), pix_scale)
            err_stat = max(ap_err_emp_ujy[b], epip_sum)
            sed_ujy[b] = round(flx, 4)
            sed_err[b] = round(err_stat, 4)
            def_bg_ujy[b] = round(dbg, 4)
            ab = ujy_to_ab(flx)
            sed_ab[b] = round(ab, 3) if ab is not None else None
            sed_ab_err[b] = round(1.0857 * err_stat / flx, 3) if (ab is not None and flx > 0) else None
        knots[kname] = {
            "r_arcsec": round(r_a, 3),
            "pa_east_of_north_deg": round(pa_a, 1),
            "f062_snr_corr": round(float(sed_ujy["f062"] / max(1e-6, sed_err["f062"])), 1),
            "ujy": sed_ujy,
            "err_ujy": sed_err,
            "ab": sed_ab,
            "ab_err": sed_ab_err,
            "deflector_bg_ujy": def_bg_ujy,
        }

    # Core r < 0.22" photometry (PSF-homogenized)
    ap_core = rr_c <= 0.22
    core_sed = {
        b: {
            "ujy": round(mjy_sr_to_ujy(float(hom_raw[b][ap_core].sum()), pix_scale), 4),
            "ab": round(ujy_to_ab(mjy_sr_to_ujy(float(hom_raw[b][ap_core].sum()), pix_scale)) or 99.0, 3),
        }
        for b in BANDS
    }

    # Strict achromaticity chi2 / p test: H0: f_{k,b} = alpha_k * S_b
    def achromaticity_test(knot_names: list[str], def_sys_frac: float) -> dict[str, float]:
        K = len(knot_names)
        B = len(BANDS)
        F = np.array([[knots[kn]["ujy"][b] for b in BANDS] for kn in knot_names], dtype=np.float64)
        E = np.array(
            [[math.hypot(knots[kn]["err_ujy"][b], def_sys_frac * knots[kn]["deflector_bg_ujy"][b]) for b in BANDS] for kn in knot_names],
            dtype=np.float64,
        )
        # Alternating exact weighted least squares for template S_b and achromatic scales alpha_k (alpha_0 = 1)
        alpha = np.ones(K, dtype=np.float64)
        S = F[0].copy()
        W = 1.0 / (E * E)
        for _ in range(40):
            S = np.sum(W * F * alpha[:, None], axis=0) / np.sum(W * (alpha[:, None] ** 2), axis=0)
            for k in range(1, K):
                alpha[k] = float(np.sum(W[k] * F[k] * S) / np.sum(W[k] * S * S))
        chi2_val = float(np.sum(W * (F - alpha[:, None] * S[None, :]) ** 2))
        dof = (K - 1) * (B - 1)
        pval = float(chi2_dist.sf(chi2_val, dof))
        return {"chi2": round(chi2_val, 2), "dof": dof, "chi2_dof": round(chi2_val / dof, 2), "p_value": round(pval, 4)}

    all4 = ["K1_South_Arc", "K2_NE_Counter", "K3_NW_Cusp", "K4_W_Cusp"]
    k3k4k2 = ["K3_NW_Cusp", "K4_W_Cusp", "K2_NE_Counter"]
    achrom_tests = {
        "K3_K4_K2_stat_only": achromaticity_test(k3k4k2, def_sys_frac=0.0),
        "K3_K4_K2_plus_2pct_deflector_sys": achromaticity_test(k3k4k2, def_sys_frac=0.02),
        "K3_vs_K1_stat_only": achromaticity_test(["K3_NW_Cusp", "K1_South_Arc"], def_sys_frac=0.0),
        "all_4_knots_stat_only": achromaticity_test(all4, def_sys_frac=0.0),
        "all_4_knots_plus_2pct_deflector_sys": achromaticity_test(all4, def_sys_frac=0.02),
        "all_4_knots_plus_5pct_deflector_sys": achromaticity_test(all4, def_sys_frac=0.05),
        "all_4_knots_plus_10pct_deflector_sys": achromaticity_test(all4, def_sys_frac=0.10),
    }

    # Model-free 180-deg check on PSF-homogenized stamps: knot aperture minus the aperture at the point-reflected
    # position. Compared with the 2-component-model subtraction, the difference measures the deflector-
    # subtraction systematic. The opposite aperture can itself hold lensed light; its share is reported.
    model_free: dict[str, dict[str, Any]] = {}
    for kname in all4:
        ra_k = knots[kname]["r_arcsec"]
        pa_k = knots[kname]["pa_east_of_north_deg"]
        xk = ra_k * math.sin(math.radians(pa_k))
        yk = ra_k * math.cos(math.radians(pa_k))
        m_pos = np.hypot(xx_c - xk, yy_c - yk) <= 0.22
        m_opp = np.hypot(xx_c + xk, yy_c + yk) <= 0.22
        mf_ab: dict[str, float | None] = {}
        dmag: dict[str, float | None] = {}
        opp_frac: dict[str, float] = {}
        for b in BANDS:
            ab_mf = ujy_to_ab(mjy_sr_to_ujy(float(hom_raw[b][m_pos].sum() - hom_raw[b][m_opp].sum()), pix_scale))
            mf_ab[b] = round(ab_mf, 3) if ab_mf is not None else None
            ab_2c = knots[kname]["ab"][b]
            dmag[b] = round(ab_2c - ab_mf, 3) if (ab_mf is not None and ab_2c is not None) else None
            opp_frac[b] = round(float(hom_res[b][m_opp].sum()) / max(1e-12, float(hom_res[b][m_pos].sum())), 3)
        valid = [abs(v) for v in dmag.values() if v is not None]
        model_free[kname] = {
            "model_free_ab": mf_ab,
            "two_comp_minus_model_free_mag": dmag,
            "opposite_aperture_lensed_light_fraction": opp_frac,
        }
        knots[kname]["subtraction_systematic_mag"] = {
            "per_band_abs": {b: (abs(v) if v is not None else None) for b, v in dmag.items()},
            "max_abs": round(max(valid), 3) if valid else None,
            "definition": "|2-component-model AB - model-free 180-deg opposite AB| per band",
        }

    # Brightest neighbour 2.0"-3.4" from the deflector core in the deflector-subtracted F158 stamp
    nb_zone = (rr_c >= 2.0) & (rr_c <= 3.4)
    sm158 = uniform_filter(res_stamps["f158"], size=3)
    ny, nx = np.unravel_index(int(np.argmax(np.where(nb_zone, sm158, -np.inf))), sm158.shape)
    cbox_n = np.clip(res_stamps["f158"][ny - 3 : ny + 4, nx - 3 : nx + 4], 0.0, None)
    gy_n, gx_n = np.mgrid[-3:4, -3:4].astype(np.float64)
    x_nb = (nx + float((cbox_n * gx_n).sum() / cbox_n.sum()) - cut_h) * pix_scale
    y_nb = (ny + float((cbox_n * gy_n).sum() / cbox_n.sum()) - cut_h) * pix_scale
    ap_nb = np.hypot(xx_c - x_nb, yy_c - y_nb) <= 0.50
    nb_ab = ujy_to_ab(mjy_sr_to_ujy(float(res_stamps["f158"][ap_nb].sum()), pix_scale))
    neighbour = {
        "search": "brightest 3x3-smoothed F158 peak at r = 2.0-3.4 arcsec in the deflector-subtracted stamp",
        "r_arcsec": round(math.hypot(x_nb, y_nb), 2),
        "pa_east_of_north_deg": round(math.degrees(math.atan2(x_nb, y_nb)), 1),
        "f158_ab_r050_aperture": round(nb_ab, 2) if nb_ab is not None else None,
        "aperture_inside_stamp": bool(max(abs(x_nb), abs(y_nb)) + 0.50 <= cut_h * pix_scale),
    }

    # 6. 2D PSF-convolved SIE vs. unlensed ring/spiral model selection
    f_corr_3band = float(np.mean([noise_audit[b]["f_corr_4x4"] for b in ("f062", "f087", "f106")]))
    lens_fit = fit_lens_and_impostors(
        res_stamps,
        errs_pix,
        errs_pipe,
        psfs,
        pix_scale,
        def_fit["two_component"]["x0_arcsec"],
        def_fit["two_component"]["y0_arcsec"],
        math.radians(def_fit["single_sersic"]["phi_array_deg"]),
        f_corr_3band,
        [(knots[k]["r_arcsec"], knots[k]["pa_east_of_north_deg"]) for k in all4],
        args.refit_alternatives,
    )

    # 7. Two-redshift vs. single-redshift (z_S == z_L) 7-band SED kill test
    def_tot_ujy = {b: mjy_sr_to_ujy(float(def_fit["two_models"][b].sum()), pix_scale) for b in BANDS}
    def_tot_err = {b: max(0.03 * def_tot_ujy[b], 0.05) for b in BANDS}
    arc_comb_ujy = {b: knots["K1_South_Arc"]["ujy"][b] + knots["K3_NW_Cusp"]["ujy"][b] for b in BANDS}
    arc_comb_err = {b: math.hypot(knots["K1_South_Arc"]["err_ujy"][b], knots["K3_NW_Cusp"]["err_ujy"][b]) for b in BANDS}
    sed_test = two_redshift_sed_test(def_tot_ujy, def_tot_err, arc_comb_ujy, arc_comb_err)

    # 8. Physical lensing mass table
    mass_rows = lensing_mass_table(lens_fit["models"]["sie_1src_pinned"]["theta_e_arcsec"])

    # 9. Save 4 clean North-up, East-left 512x512 WebP cutouts (<= 150 KB each)
    # Crop 120x120 (6.60" x 6.60") centered on deflector core with balanced RGB gains
    # (gold-amber passive elliptical vs ice-blue lensed Einstein ring)
    vh = 60
    sl = slice(cut_h - vh, cut_h + vh)
    rgb_raw = to_asinh_rgb(
        stamps["f158"][sl, sl] * 0.85,
        stamps["f106"][sl, sl] * 1.15,
        stamps["f062"][sl, sl] * 2.40,
        scale=1.5,
        stretch=0.055,
    )
    rgb_res = to_asinh_rgb(
        res_stamps["f158"][sl, sl] * 0.85,
        res_stamps["f106"][sl, sl] * 1.15,
        res_stamps["f062"][sl, sl] * 2.40,
        scale=0.35,
        stretch=0.09,
    )
    f062_s = stamps["f062"][sl, sl]
    rgb_f062 = to_asinh_rgb(f062_s * 0.88, f062_s * 0.96, f062_s * 1.08, scale=0.40, stretch=0.08)

    # Embed the 75x75 SIE 2-clump 3-band model into the same 120x120 (6.60" x 6.60") frame
    ch = lens_fit["crop_half"]
    mod_pad = {b: np.zeros((2 * vh, 2 * vh), dtype=np.float64) for b in ("f062", "f087", "f106")}
    p0 = vh - ch
    p1 = p0 + 2 * ch + 1
    for b in ("f062", "f087", "f106"):
        mod_pad[b][p0:p1, p0:p1] = lens_fit["models_sie2_3band"][b]
    rgb_sie = to_asinh_rgb(
        mod_pad["f106"] * 0.85,
        mod_pad["f087"] * 1.35,
        mod_pad["f062"] * 2.25,
        scale=0.35,
        stretch=0.09,
    )

    asset_sizes = {
        "roman_rgb.webp": save_north_up_east_left_webp(rgb_raw, args.assets_dir / "roman_rgb.webp"),
        "roman_arc_residual.webp": save_north_up_east_left_webp(rgb_res, args.assets_dir / "roman_arc_residual.webp"),
        "roman_f062.webp": save_north_up_east_left_webp(rgb_f062, args.assets_dir / "roman_f062.webp"),
        "sie_lens_model.webp": save_north_up_east_left_webp(rgb_sie, args.assets_dir / "sie_lens_model.webp"),
    }

    # Assemble clean JSON receipts (strip numpy arrays)
    out = {
        "object_id": "J162850.04+750754.6",
        "program": "NASA Roman WFI Commissioning Program 1020",
        "skycell": SKYCELL,
        "search_start_position_deg": {"ra_deg": INIT_RA_DEG, "dec_deg": INIT_DEC_DEG},
        "deflector_position": {
            "ra_deg": band_meta["f158"]["gwcs_core_ra_deg"],
            "dec_deg": band_meta["f158"]["gwcs_core_dec_deg"],
            "method": "F158 Gaussian-weighted 9x9 px core centroid converted with the L3 gwcs; no Gaia tie measured",
            "max_band_offset_from_f158_mas": round(max(
                3.6e6 * math.hypot(
                    (band_meta[b]["gwcs_core_ra_deg"] - band_meta["f158"]["gwcs_core_ra_deg"])
                    * math.cos(math.radians(band_meta["f158"]["gwcs_core_dec_deg"])),
                    band_meta[b]["gwcs_core_dec_deg"] - band_meta["f158"]["gwcs_core_dec_deg"],
                )
                for b in BANDS
            ), 1),
        },
        "pixel_scale_arcsec": round(pix_scale, 6),
        "cutout_fov_arcsec": round(2 * vh * pix_scale, 2),
        "n_clean_psf_stars": n_psf_stars,
        "psf_homogenized_ee_r022": hom_ee022,
        "band_provenance": band_meta,
        "noise_and_psf_audit": noise_audit,
        "deflector_single_sersic": def_fit["single_sersic"],
        "deflector_two_component": def_fit["two_component"],
        "deflector_total_ab": {
            "two_component_model": def_fit["two_component"]["total_ab"],
            "single_sersic_model": def_fit["single_sersic"]["total_ab"],
        },
        "core_r022_sed": core_sed,
        "lensed_knots_r022_psf_homogenized": knots,
        "achromaticity_tests": {
            "hypothesis": "H0: every knot has the same 7-band SED up to a scale factor; small p rejects H0.",
            "errors": "stat = max(empirical sky aperture RMS, pipeline err); X%sys adds X% of the 2-comp deflector light in the aperture",
            "all_tests_run": achrom_tests,
            "model_free_180deg_opposite": model_free,
        },
        "lens_vs_impostor_2d_fit": {
            k: v for k, v in lens_fit.items() if k not in ("models_sie2_3band", "models_sie1_3band", "crop_half")
        },
        "two_redshift_sed_test": {
            "status": "exploratory; analytic template grid misplaces the deflector (best z = "
            f"{sed_test['z_def_best']:.2f}, template {sed_test['def_template']}), not used as evidence",
            **sed_test,
        },
        "nearest_bright_neighbour_f158": neighbour,
        "external_photo_z_not_measured_here": {
            "desi_ls_dr9_zhou": {"z_phot": DESI_DR9_ZPHOT, "err": DESI_DR9_ZPHOT_ERR},
            "desi_ls_dr8_duncan": {"z_phot": DESI_DR8_ZPHOT, "err": DESI_DR8_ZPHOT_ERR},
        },
        "physical_lensing_mass_table": mass_rows,
        "asset_bytes": asset_sizes,
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(out, indent=2) + "\n")
    print(f"Wrote {args.out_json} and 4 North-up/East-left WebP assets ({asset_sizes})")
    mods = out["lens_vs_impostor_2d_fit"]["models"]
    print(
        f"Summary: N_psf={n_psf_stars} | SIE-1 theta_E={mods['sie_1src_pinned']['theta_e_arcsec']}\" | "
        + " ".join(f"{k}: k={v['k_params']} chi2={v['chi2_pix']} dBIC_eff(vs SIE-1)={v['delta_bic_eff_vs_sie1']};" for k, v in mods.items())
        + " | achromaticity p: "
        + " ".join(f"{k}={v['p_value']}" for k, v in achrom_tests.items())
        + f" | stored-vector check: {out['lens_vs_impostor_2d_fit']['stored_vector_check']}"
    )


if __name__ == "__main__":
    main()
