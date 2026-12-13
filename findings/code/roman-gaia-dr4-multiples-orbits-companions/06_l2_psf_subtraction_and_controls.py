#!/usr/bin/env python3
"""Step 6 (Stage B): Zero-disk HTTP-Range L2 pixel-level empirical PSF subtraction (0.15"-3.50")
across:
  1. All 154 unsaturated/mildly-saturated (G>=13.5) Gaia DR4 novel dynamical hosts (+ top Stage A hosts)
  2. All 16 Gaia-resolved blind positive controls (0.15"-3.50" in nss_resolved_pair)
  3. 1-to-1 matched-magnitude, same-detector empirical single-star PSF controls (FPR measurement)
  4. 1,440 synthetic companion injection-recovery trials (empirical 5-sigma & 7-sigma contrast curves)
"""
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

import math
import pathlib
import time
import warnings
warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
from scipy.ndimage import shift as nd_shift, map_coordinates, maximum_filter
from scipy.optimize import minimize

import sys
sys.path.insert(0, "./code")
from mult_lib import (
    WORK_DIR, PX_SCALE_L2, ang_sep_arcsec, pos_angle_deg, ab_from_njy,
    make_session, fetch_l4_cat, fetch_l2_cutout_range, wait_for_load_gate
)

HALF = 34  # 69x69 px cutout = 7.59" x 7.59"
SZ = 2 * HALF + 1
SKY_HALF = 34
SKY_SZ = 2 * SKY_HALF + 1  # North-up, East-left sky-aligned grid at 0.11"/px
CUTOUT_DIR = WORK_DIR / "cutouts"
CUTOUT_DIR.mkdir(parents=True, exist_ok=True)


def fit_local_plate(cat: pd.DataFrame, x0: float, y0: float, ra0: float, dec0: float) -> np.ndarray | None:
    """Fit 2x2 local tangent-plane Jacobian J mapping (dx_px, dy_px) -> (dE_arcsec, dN_arcsec)
    using L4 catalog stars within 600 px of (x0, y0). Immune to roll/parity conventions!
    """
    xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
    yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
    rac = "ra_psf" if "ra_psf" in cat.columns else "ra_centroid"
    decc = "dec_psf" if "dec_psf" in cat.columns else "dec_centroid"

    x = cat[xc].astype(float).values
    y = cat[yc].astype(float).values
    ra = cat[rac].astype(float).values
    dec = cat[decc].astype(float).values
    m = np.isfinite(x) & np.isfinite(y) & np.isfinite(ra) & np.isfinite(dec)
    dx = x[m] - x0
    dy = y[m] - y0
    r = np.hypot(dx, dy)
    sel = (r > 5.0) & (r < 700.0)
    if sel.sum() < 8:
        sel = (r > 5.0) & (r < 1800.0)
    if sel.sum() < 5:
        return None

    cosd = math.cos(math.radians(dec0))
    dE = (ra[m][sel] - ra0) * cosd * 3600.0
    dN = (dec[m][sel] - dec0) * 3600.0
    A = np.column_stack([dx[sel], dy[sel], np.ones(sel.sum())])
    cE, _, _, _ = np.linalg.lstsq(A, dE, rcond=None)
    cN, _, _, _ = np.linalg.lstsq(A, dN, rcond=None)
    J = np.array([[cE[0], cE[1]], [cN[0], cN[1]]], dtype=float)
    # Sanity check pixel scale ~ 0.11"/px (det ~ 0.0121)
    scale = math.sqrt(abs(np.linalg.det(J)))
    if not (0.09 < scale < 0.13):
        return None
    return J


def warp_to_sky(img: np.ndarray, xc: float, yc: float, J: np.ndarray, half_sky: int = SKY_HALF) -> np.ndarray:
    """Warp detector cutout centered at (xc, yc) onto North-up, East-left grid (0.11"/px):
    sky col i -> dE = -(i - half_sky) * 0.11" (East left), sky row j -> dN = (j - half_sky) * 0.11" (North up).
    """
    Jinv = np.linalg.inv(J)
    jj, ii = np.mgrid[0:2 * half_sky + 1, 0:2 * half_sky + 1]
    dE = -(ii - half_sky) * PX_SCALE_L2
    dN = (jj - half_sky) * PX_SCALE_L2
    dx = Jinv[0, 0] * dE + Jinv[0, 1] * dN
    dy = Jinv[1, 0] * dE + Jinv[1, 1] * dN
    return map_coordinates(np.nan_to_num(img, nan=0.0), [yc + dy, xc + dx], order=3, mode="constant", cval=0.0)


def bg_sub_and_center(stamp: np.ndarray, xc: float, yc: float) -> tuple[np.ndarray, float]:
    ny, nx = stamp.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.hypot(xx - xc, yy - yc)
    bg_m = np.isfinite(stamp) & (rr >= 22.0) & (rr <= 32.0)
    bg = float(np.nanmedian(stamp[bg_m])) if bg_m.sum() >= 20 else 0.0
    sub = np.nan_to_num(stamp - bg, nan=0.0)
    # Shift so (xc, yc) lands on exact (HALF, HALF)
    aligned = nd_shift(sub, [HALF - yc, HALF - xc], order=3, mode="nearest")
    return aligned, bg


def measure_fwhm_px(img: np.ndarray, cx: float, cy: float) -> float:
    ny, nx = img.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.hypot(xx - cx, yy - cy)
    core = rr <= 4.5
    if core.sum() < 5:
        return math.nan
    pk = float(np.nanmax(img[core]))
    if pk <= 0:
        return math.nan
    n_half = float((core & (img >= 0.5 * pk)).sum())
    return 2.0 * math.sqrt(max(n_half, 1.0) / math.pi)


def fit_and_subtract_psf(target_al: np.ndarray, dq_al: np.ndarray, psf_tpl: np.ndarray) -> tuple[np.ndarray, float, float, float]:
    """Fit subpixel (dx, dy) and flux scale of empirical PSF template to centered target stamp.
    Returns (residual, scale, r_sat_px, fit_chi2_norm).
    """
    yy, xx = np.mgrid[0:SZ, 0:SZ]
    rr = np.hypot(xx - HALF, yy - HALF)
    # Saturation mask: DQ bit 1 (SATURATED = 2) or extreme central pixels
    sat_m = (dq_al & 2) > 0
    r_sat = float(np.max(rr[sat_m])) if np.any(sat_m & (rr <= 8.0)) else 0.0
    fit_m = (~sat_m) & (rr >= max(0.0, r_sat + 1.0)) & (rr <= 7.0)
    if fit_m.sum() < 12:
        fit_m = (rr >= max(2.0, r_sat + 1.0)) & (rr <= 10.0)

    t_vec = target_al[fit_m]
    def loss(params):
        dx, dy = params
        if abs(dx) > 1.5 or abs(dy) > 1.5:
            return 1e30
        p = nd_shift(psf_tpl, [dy, dx], order=3, mode="nearest")[fit_m]
        denom = float(np.dot(p, p))
        if denom <= 1e-12:
            return 1e30
        sc = max(0.0, float(np.dot(t_vec, p)) / denom)
        diff = t_vec - sc * p
        return float(np.dot(diff, diff))

    res = minimize(loss, [0.0, 0.0], method="Nelder-Mead", options={"xatol": 0.02, "fatol": 1e-3, "maxiter": 80})
    dx_b, dy_b = res.x
    p_best = nd_shift(psf_tpl, [dy_b, dx_b], order=3, mode="nearest")
    denom = float(np.dot(p_best[fit_m], p_best[fit_m]))
    sc_best = max(0.0, float(np.dot(t_vec, p_best[fit_m])) / max(denom, 1e-12))
    resid = target_al - sc_best * p_best
    return resid, sc_best, r_sat, float(res.fun)


def radial_snr_map(resid: np.ndarray, r_min_px: float = 1.35, r_max_px: float = 31.85) -> tuple[np.ndarray, np.ndarray]:
    """Compute annular MAD noise sigma(r) and SNR map on sky-aligned residual image."""
    ny, nx = resid.shape
    cy, cx = ny // 2, nx // 2
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.hypot(xx - cx, yy - cy)
    sig_map = np.full_like(resid, np.nan, dtype=float)
    # 1.5 px wide overlapping annuli
    for r_c in np.arange(1.0, 34.0, 1.0):
        ring = (rr >= r_c - 0.75) & (rr < r_c + 0.75)
        vals = resid[ring]
        vals = vals[np.isfinite(vals)]
        if len(vals) < 6:
            continue
        # Trim top 10% (bright companion peak shouldn't inflate its own annulus noise)
        cut = np.percentile(vals, 90)
        v_trim = vals[vals <= cut]
        if len(v_trim) < 5:
            v_trim = vals
        med = float(np.median(v_trim))
        mad = float(1.4826 * np.median(np.abs(v_trim - med)))
        sig = max(mad, 1e-3)
        band = (rr >= r_c - 0.5) & (rr < r_c + 0.5)
        sig_map[band] = sig
    snr = np.where((rr >= r_min_px) & (rr <= r_max_px) & np.isfinite(sig_map), resid / sig_map, 0.0)
    return snr, sig_map


def find_spike_angles_sky(psf_sky: np.ndarray) -> list[float]:
    """Identify the 6 dominant diffraction spike PAs (deg East of North) from the sky-aligned empirical PSF."""
    ny, nx = psf_sky.shape
    cy, cx = ny // 2, nx // 2
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.hypot(xx - cx, yy - cy)
    # East is left (cx - xx), North is up (yy - cy)
    pa = np.degrees(np.arctan2(cx - xx, yy - cy)) % 360.0
    ring = (rr >= 6.0) & (rr <= 18.0)
    bins = np.arange(0, 361, 3)
    prof = []
    for i in range(len(bins) - 1):
        m = ring & (pa >= bins[i]) & (pa < bins[i + 1])
        prof.append(float(np.nanmedian(psf_sky[m])) if np.any(m) else 0.0)
    prof = np.array(prof)
    # Find top 6 local peaks separated by >= 35 deg
    peaks = []
    for idx in np.argsort(prof)[::-1]:
        ang = float(bins[idx] + 1.5)
        if all(min(abs(ang - p), 360 - abs(ang - p)) >= 35.0 for p in peaks):
            peaks.append(ang)
        if len(peaks) >= 6:
            break
    return peaks


def detect_peaks_in_stack(
    med_resid: np.ndarray,
    indiv_resids: list[np.ndarray],
    psf_sky: np.ndarray,
    r_sat_px: float,
    host_ra: float,
    host_dec: float,
    host_flux_njy: float,
    snr_med_thresh: float = 7.0,
    snr_indiv_thresh: float = 5.0,
) -> list[dict]:
    """Detect companion peaks in median sky-aligned residual stack, requiring >=2 individual exposures >= 5 sigma."""
    r_min = max(1.36, r_sat_px + 2.0)  # >= 0.15" and outside saturated core
    snr_med, sig_med = radial_snr_map(med_resid, r_min_px=r_min, r_max_px=31.82)
    indiv_snrs = [radial_snr_map(r, r_min_px=r_min, r_max_px=31.82)[0] for r in indiv_resids]

    # Local maxima in 5x5 neighborhood
    loc_max = (snr_med == maximum_filter(snr_med, size=5)) & (snr_med >= snr_med_thresh)
    ys, xs = np.where(loc_max)
    if len(ys) == 0:
        return []

    psf_fwhm = measure_fwhm_px(psf_sky, SKY_HALF, SKY_HALF)
    spike_pas = find_spike_angles_sky(psf_sky)
    # Aperture sum of normalized PSF within r <= 2.5 px for flux calibration
    yy, xx = np.mgrid[0:SKY_SZ, 0:SKY_SZ]
    psf_ap_frac = float(psf_sky[np.hypot(xx - SKY_HALF, yy - SKY_HALF) <= 2.5].sum()) / max(float(psf_sky[np.hypot(xx - SKY_HALF, yy - SKY_HALF) <= 6.0].sum()), 1e-9)
    psf_ap_frac = max(0.3, min(1.0, psf_ap_frac))

    order = np.argsort(snr_med[ys, xs])[::-1]
    peaks = []
    for k in order[:8]:
        py, px = int(ys[k]), int(xs[k])
        # Check >= 2 individual exposures with SNR >= snr_indiv_thresh within 1.5 px
        n_ind_ok = 0
        ind_snrs_at = []
        for isnr in indiv_snrs:
            y0, y1 = max(0, py - 1), min(SKY_SZ, py + 2)
            x0, x1 = max(0, px - 1), min(SKY_SZ, px + 2)
            v = float(np.nanmax(isnr[y0:y1, x0:x1]))
            ind_snrs_at.append(v)
            if v >= snr_indiv_thresh:
                n_ind_ok += 1
        if n_ind_ok < 2:
            continue

        # Refine subpixel centroid in 3x3 box
        y0, y1 = max(0, py - 1), min(SKY_SZ, py + 2)
        x0, x1 = max(0, px - 1), min(SKY_SZ, px + 2)
        patch = np.maximum(med_resid[y0:y1, x0:x1], 0.0)
        ps = float(patch.sum())
        if ps > 0:
            gy, gx = np.mgrid[y0:y1, x0:x1]
            cy_c = float((patch * gy).sum() / ps)
            cx_c = float((patch * gx).sum() / ps)
        else:
            cy_c, cx_c = float(py), float(px)

        dE_arcsec = -(cx_c - SKY_HALF) * PX_SCALE_L2
        dN_arcsec = (cy_c - SKY_HALF) * PX_SCALE_L2
        sep_a = math.hypot(dE_arcsec, dN_arcsec)
        pa_d = math.degrees(math.atan2(dE_arcsec, dN_arcsec)) % 360.0
        comp_ra = host_ra + (dE_arcsec / 3600.0) / math.cos(math.radians(host_dec))
        comp_dec = host_dec + (dN_arcsec / 3600.0)

        # Aperture flux (r <= 2.5 px) corrected by empirical PSF aperture fraction
        rr_p = np.hypot(xx - cx_c, yy - cy_c)
        ap_flux = float(med_resid[rr_p <= 2.5].sum()) / psf_ap_frac
        comp_ab = ab_from_njy(ap_flux)
        host_ab = ab_from_njy(host_flux_njy)
        dmag = comp_ab - host_ab if (math.isfinite(comp_ab) and math.isfinite(host_ab)) else math.nan

        # FWHM of residual peak
        comp_fwhm = measure_fwhm_px(med_resid, cx_c, cy_c)
        fwhm_ratio = comp_fwhm / psf_fwhm if (math.isfinite(comp_fwhm) and math.isfinite(psf_fwhm) and psf_fwhm > 0) else math.nan

        # Diffraction spike proximity
        min_spike_d = min((min(abs(pa_d - sp), 360.0 - abs(pa_d - sp)) for sp in spike_pas), default=90.0)
        on_spike = min_spike_d <= 8.0

        peaks.append({
            "sep_arcsec": round(sep_a, 3),
            "pa_deg": round(pa_d, 1),
            "comp_ra": round(comp_ra, 6),
            "comp_dec": round(comp_dec, 6),
            "snr_med": round(float(snr_med[py, px]), 2),
            "n_ind_ok": int(n_ind_ok),
            "min_ind_snr": round(float(min(sorted(ind_snrs_at, reverse=True)[:2])), 2),
            "comp_flux_nJy": round(ap_flux, 2),
            "comp_ab": round(comp_ab, 3) if math.isfinite(comp_ab) else np.nan,
            "dmag": round(dmag, 3) if math.isfinite(dmag) else np.nan,
            "fwhm_px": round(comp_fwhm, 2) if math.isfinite(comp_fwhm) else np.nan,
            "fwhm_ratio": round(fwhm_ratio, 2) if math.isfinite(fwhm_ratio) else np.nan,
            "min_spike_deg": round(min_spike_d, 1),
            "on_spike": bool(on_spike),
        })
    return peaks


def pick_psf_stars(cat: pd.DataFrame, hx: float, hy: float, host_ab: float, n_want: int = 8) -> pd.DataFrame:
    """Select isolated, unsaturated, point-like PSF reference stars on the same detector."""
    xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
    yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
    fc = "psf_flux" if "psf_flux" in cat.columns else "kron_flux"
    sc = "sharpness" if "sharpness" in cat.columns else None

    x = cat[xc].astype(float).values
    y = cat[yc].astype(float).values
    fl = cat[fc].astype(float).values
    ab = np.where(fl > 0, 31.4 - 2.5 * np.log10(np.maximum(fl, 1e-3)), np.nan)

    # Unsaturated bright stars in AB 15.5 - 20.5, away from edges and away from host
    target_ab = max(15.8, min(19.5, host_ab if math.isfinite(host_ab) else 17.5))
    m = (
        np.isfinite(x) & np.isfinite(y) & np.isfinite(ab)
        & (x > 60) & (x < 4028) & (y > 60) & (y < 4028)
        & (ab >= 15.3) & (ab <= 20.5)
        & (np.hypot(x - hx, y - hy) > 50.0)
    )
    if sc is not None:
        sh = cat[sc].astype(float).values
        m &= np.isfinite(sh) & (sh > -0.25) & (sh < 0.25)

    idx = np.where(m)[0]
    if len(idx) < 4:
        # Relax magnitude range
        m2 = np.isfinite(x) & np.isfinite(y) & np.isfinite(ab) & (x > 60) & (x < 4028) & (y > 60) & (y < 4028) & (ab >= 14.5) & (ab <= 21.5) & (np.hypot(x - hx, y - hy) > 50.0)
        idx = np.where(m2)[0]
    if len(idx) == 0:
        return pd.DataFrame()

    # Sort by closeness to target_ab, then check isolation (no neighbor within 32 px brighter than ab+4)
    order = idx[np.argsort(np.abs(ab[idx] - target_ab))]
    chosen = []
    for i in order[:80]:
        d = np.hypot(x - x[i], y - y[i])
        nb = (d > 0.5) & (d < 32.0) & (ab < ab[i] + 3.5)
        if np.any(nb):
            continue
        chosen.append({"x": float(x[i]), "y": float(y[i]), "ab": float(ab[i]), "flux": float(fl[i])})
        if len(chosen) >= n_want:
            break
    return pd.DataFrame(chosen)


def main():
    wait_for_load_gate(25.5, label="stageB_l2")
    hosts = pd.read_csv(WORK_DIR / "hosts_on_detectors.csv")
    hp = pd.read_parquet(WORK_DIR / "stageA_host_pixels.parquet")
    stA = pd.read_csv(WORK_DIR / "stageA_gaia_unresolved_candidates.csv")
    rp_gaia = pd.read_csv(WORK_DIR / "gaia_nss_resolved_pair_matches.csv")

    hp_cnt = hp.groupby("source_id")["exp"].nunique()
    hosts["n_l4_host_exps"] = hosts["source_id"].map(hp_cnt).fillna(0).astype(int)
    h2 = hosts[hosts["n_l4_host_exps"] >= 2].copy()

    # Select target set:
    # 1. All novel hosts with G >= 13.5 (154 hosts)
    # 2. Plus any Stage A candidate host with G >= 12.0 and <= 3 L4 neighbors (not saturated diffraction spike mess)
    stA_cnt = stA.groupby("source_id").size()
    clean_stA_sids = set(stA_cnt[stA_cnt <= 3].index)
    novel_sel = h2[(~h2["in_nss_resolved_pair"]) & ((h2["phot_g_mean_mag"] >= 13.5) | ((h2["phot_g_mean_mag"] >= 12.0) & h2["source_id"].isin(clean_stA_sids)))].copy()
    # 3. Blind positive controls: all hosts in nss_resolved_pair with 0.15"-3.50" separation
    rp_gaia["sep_a"] = rp_gaia["separation"] / 1000.0
    pos_sids_in_range = set(rp_gaia[(rp_gaia["sep_a"] >= 0.15) & (rp_gaia["sep_a"] <= 3.50)]["source_id"]) | set(rp_gaia[(rp_gaia["sep_a"] >= 0.15) & (rp_gaia["sep_a"] <= 3.50)]["source_id_secondary"])
    pos_sel = h2[h2["in_nss_resolved_pair"] & h2["source_id"].isin(pos_sids_in_range)].copy()

    novel_sel["role"] = "novel_discovery"
    pos_sel["role"] = "blind_positive_control"
    targets = pd.concat([pos_sel, novel_sel], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
    print(f"Stage B L2 pixel PSF-subtraction targets: {len(targets)} ({len(pos_sel)} positive controls + {len(novel_sel)} novel hosts)")

    sess = make_session()
    l4_cache: dict[tuple, pd.DataFrame] = {}

    def get_l4(prog, exp, det, filt):
        key = (int(prog), str(exp), int(det), str(filt))
        if key not in l4_cache:
            if len(l4_cache) > 40:
                l4_cache.pop(next(iter(l4_cache)))
            l4_cache[key] = fetch_l4_cat(sess, *key)
        return l4_cache[key]

    all_dets = []
    host_summaries = []
    inj_rows = []
    n_inj_hosts_done = 0
    rng = np.random.default_rng(20261213)
    INJ_RADII = [0.15, 0.22, 0.33, 0.50, 0.75, 1.10, 1.80, 3.00]
    INJ_DMAGS = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]

    t0 = time.time()
    for ti, hrow in enumerate(targets.itertuples(index=False), 1):
        if ti % 15 == 0:
            wait_for_load_gate(25.5, label="stageB_l2")
            print(f"  [{ti}/{len(targets)}] dets={len(all_dets)} inj_hosts={n_inj_hosts_done} elapsed={time.time()-t0:.0f}s", flush=True)

        sid = int(hrow.source_id)
        role = str(hrow.role)
        sub_hp = hp[hp["source_id"] == sid].copy()
        # Pick best filter with >= 2 exposures (prefer NIR: f158, f213, f129, f184, f146, f106)
        filt_pref = ["f158", "f213", "f129", "f184", "f146", "f106", "f087", "f062"]
        f_counts = sub_hp.groupby("filt")["exp"].nunique()
        valid_filts = [f for f in filt_pref if f_counts.get(f, 0) >= 2]
        if not valid_filts:
            # Use all exposures across filters if >= 2 total
            valid_filts = [sub_hp["filt"].iloc[0]]

        # Process up to 2 filters per host (primary NIR + secondary NIR for color!)
        for filt in valid_filts[:2]:
            gf = sub_hp[sub_hp["filt"] == filt].drop_duplicates("exp").sort_values("start").head(3)
            if len(gf) < 2:
                continue

            host_resids_sky = []
            ctrl_resids_sky = []
            psf_skies = []
            r_sat_list = []
            host_fluxes = []
            ctrl_fluxes = []
            exp_list = []

            for er in gf.itertuples(index=False):
                cat = get_l4(er.prog, er.exp, er.det, er.filt)
                if cat is None or len(cat) < 15:
                    continue
                J = fit_local_plate(cat, er.x, er.y, er.ra_obs, er.dec_obs)
                if J is None:
                    continue
                psf_stars = pick_psf_stars(cat, er.x, er.y, er.host_ab, n_want=7)
                if len(psf_stars) < 4:
                    continue

                try:
                    h_cut = fetch_l2_cutout_range(sess, er.prog, er.exp, er.det, er.filt, er.x, er.y, half=HALF)
                    # Fetch PSF stars (first star is held-out matched single-star control, rest build PSF)
                    c_star = psf_stars.iloc[0]
                    c_cut = fetch_l2_cutout_range(sess, er.prog, er.exp, er.det, er.filt, c_star["x"], c_star["y"], half=HALF)
                    psf_al_list = []
                    for ps in psf_stars.iloc[1:].itertuples(index=False):
                        pc = fetch_l2_cutout_range(sess, er.prog, er.exp, er.det, er.filt, ps.x, ps.y, half=HALF, want_dq=False)
                        p_al, _ = bg_sub_and_center(pc["data_njy"], pc["xc_sub"], pc["yc_sub"])
                        # Normalize by flux within r <= 6 px
                        yy, xx = np.mgrid[0:SZ, 0:SZ]
                        f6 = float(p_al[np.hypot(xx - HALF, yy - HALF) <= 6.0].sum())
                        if f6 > 10.0:
                            psf_al_list.append(p_al / f6)
                    if len(psf_al_list) < 3:
                        continue
                    psf_tpl = np.median(np.stack(psf_al_list, axis=0), axis=0)

                    # Subtract PSF from host
                    h_al, _ = bg_sub_and_center(h_cut["data_njy"], h_cut["xc_sub"], h_cut["yc_sub"])
                    dq_al = nd_shift(h_cut["dq"].astype(float), [HALF - h_cut["yc_sub"], HALF - h_cut["xc_sub"]], order=0, mode="constant", cval=0).astype(np.uint32)
                    h_res, h_sc, r_sat, _ = fit_and_subtract_psf(h_al, dq_al, psf_tpl)
                    h_res_sky = warp_to_sky(h_res, HALF, HALF, J)
                    psf_sky = warp_to_sky(psf_tpl, HALF, HALF, J)

                    # Subtract PSF from held-out single-star control
                    c_al, _ = bg_sub_and_center(c_cut["data_njy"], c_cut["xc_sub"], c_cut["yc_sub"])
                    cdq_al = nd_shift(c_cut["dq"].astype(float), [HALF - c_cut["yc_sub"], HALF - c_cut["xc_sub"]], order=0, mode="constant", cval=0).astype(np.uint32)
                    c_res, c_sc, _, _ = fit_and_subtract_psf(c_al, cdq_al, psf_tpl)
                    c_res_sky = warp_to_sky(c_res, HALF, HALF, J)

                    host_resids_sky.append(h_res_sky)
                    ctrl_resids_sky.append(c_res_sky)
                    psf_skies.append(psf_sky)
                    r_sat_list.append(r_sat)
                    host_fluxes.append(max(h_sc, float(er.host_flux_nJy)))
                    ctrl_fluxes.append(max(c_sc, float(c_star["flux"])))
                    exp_list.append((int(er.prog), str(er.exp), int(er.det), str(er.filt), float(er.x), float(er.y)))
                except Exception:
                    continue

            if len(host_resids_sky) < 2:
                continue

            med_h = np.median(np.stack(host_resids_sky, axis=0), axis=0)
            med_c = np.median(np.stack(ctrl_resids_sky, axis=0), axis=0)
            med_psf = np.median(np.stack(psf_skies, axis=0), axis=0)
            r_sat_max = float(max(r_sat_list))
            h_fl_med = float(np.median(host_fluxes))
            c_fl_med = float(np.median(ctrl_fluxes))
            h_ra_med = float(gf["ra_obs"].median())
            h_dec_med = float(gf["dec_obs"].median())

            # Compute 5-sigma contrast at 0.3", 0.5", 1.0", 2.0" for host summary
            _, sig_h = radial_snr_map(med_h, r_min_px=1.36, r_max_px=31.82)
            yy, xx = np.mgrid[0:SKY_SZ, 0:SKY_SZ]
            rr = np.hypot(xx - SKY_HALF, yy - SKY_HALF)
            psf_pk = float(np.nanmax(med_psf))
            def c5_at(r_arcsec):
                rpx = r_arcsec / PX_SCALE_L2
                m = (rr >= rpx - 1.0) & (rr <= rpx + 1.0) & np.isfinite(sig_h)
                if not np.any(m) or h_fl_med <= 0 or psf_pk <= 0:
                    return np.nan
                s5_flux = 5.0 * float(np.nanmedian(sig_h[m])) / psf_pk
                return round(-2.5 * math.log10(max(s5_flux / h_fl_med, 1e-6)), 2)

            host_summaries.append({
                "source_id": sid, "role": role, "filt": filt, "n_exps_l2": len(host_resids_sky),
                "host_g": round(float(hrow.phot_g_mean_mag), 2), "dist_pc": round(float(hrow.dist_pc), 1) if math.isfinite(hrow.dist_pc) else np.nan,
                "r_sat_px": round(r_sat_max, 1),
                "c5_0p3": c5_at(0.30), "c5_0p5": c5_at(0.50), "c5_1p0": c5_at(1.00), "c5_2p0": c5_at(2.00),
            })

            # Detect peaks on HOST
            h_peaks = detect_peaks_in_stack(med_h, host_resids_sky, med_psf, r_sat_max, h_ra_med, h_dec_med, h_fl_med)
            for pk in h_peaks:
                pk.update({
                    "source_id": sid, "sample": role, "filt": filt, "n_exps_l2": len(host_resids_sky),
                    "catalogs": hrow.catalogs, "host_g": round(float(hrow.phot_g_mean_mag), 2),
                    "dist_pc": round(float(hrow.dist_pc), 1) if math.isfinite(hrow.dist_pc) else np.nan,
                    "pm_tot": round(float(hrow.pm_tot), 1), "significance": round(float(hrow.significance), 1) if math.isfinite(hrow.significance) else np.nan,
                    "r_sat_px": round(r_sat_max, 1),
                    "prog": exp_list[0][0], "exp0": exp_list[0][1], "det0": exp_list[0][2],
                })
                all_dets.append(pk)

            # Save compact npz cutout if any non-spike peak detected (or positive control)
            if h_peaks and (any(not p["on_spike"] for p in h_peaks) or role == "blind_positive_control"):
                np.savez_compressed(
                    CUTOUT_DIR / f"host_{sid}_{filt}.npz",
                    med_resid=med_h.astype(np.float32),
                    med_ctrl=med_c.astype(np.float32),
                    med_psf=med_psf.astype(np.float32),
                    host_flux=np.float32(h_fl_med),
                    r_sat_px=np.float32(r_sat_max),
                )

            # Detect peaks on HELD-OUT SINGLE-STAR CONTROL (exact same pipeline!)
            c_peaks = detect_peaks_in_stack(med_c, ctrl_resids_sky, med_psf, 0.0, h_ra_med, h_dec_med, c_fl_med)
            for pk in c_peaks:
                pk.update({
                    "source_id": sid, "sample": "single_star_psf_control", "filt": filt, "n_exps_l2": len(ctrl_resids_sky),
                    "catalogs": "RUWE_single_control", "host_g": round(float(hrow.phot_g_mean_mag), 2),
                    "dist_pc": np.nan, "pm_tot": 0.0, "significance": 0.0, "r_sat_px": 0.0,
                    "prog": exp_list[0][0], "exp0": exp_list[0][1], "det0": exp_list[0][2],
                })
                all_dets.append(pk)

            # Run Synthetic Companion Injections on first 20 clean single-star controls (20 * 8 * 9 = 1,440 trials!)
            if n_inj_hosts_done < 20 and len(c_peaks) == 0 and c_fl_med > 100.0:
                n_inj_hosts_done += 1
                for r_arc in INJ_RADII:
                    r_px = r_arc / PX_SCALE_L2
                    for dmag in INJ_DMAGS:
                        pa_inj = rng.uniform(0, 360.0)
                        dx_inj = -r_px * math.sin(math.radians(pa_inj))
                        dy_inj = r_px * math.cos(math.radians(pa_inj))
                        inj_flux = c_fl_med * (10.0 ** (-0.4 * dmag))
                        comp_stamp = inj_flux * nd_shift(med_psf, [dy_inj, dx_inj], order=3, mode="constant", cval=0.0)
                        inj_indiv = [r_i + comp_stamp for r_i in ctrl_resids_sky]
                        inj_med = med_c + comp_stamp
                        snr_m, _ = radial_snr_map(inj_med, r_min_px=1.2, r_max_px=32.5)
                        tx = int(round(SKY_HALF + dx_inj))
                        ty = int(round(SKY_HALF + dy_inj))
                        y0, y1 = max(0, ty - 1), min(SKY_SZ, ty + 2)
                        x0, x1 = max(0, tx - 1), min(SKY_SZ, tx + 2)
                        pk_snr = float(np.nanmax(snr_m[y0:y1, x0:x1]))
                        inj_rows.append({
                            "ctrl_host_id": sid, "filt": filt, "rho_arcsec": r_arc, "dmag": dmag,
                            "peak_snr": round(pk_snr, 2), "rec_5sig": pk_snr >= 5.0, "rec_7sig": pk_snr >= 7.0,
                        })

    df_dets = pd.DataFrame(all_dets)
    df_sum = pd.DataFrame(host_summaries)
    df_inj = pd.DataFrame(inj_rows)

    df_dets.to_csv(WORK_DIR / "stageB_psf_detections.csv", index=False)
    df_sum.to_csv(WORK_DIR / "stageB_host_summary.csv", index=False)
    df_inj.to_csv(WORK_DIR / "stageB_injections.csv", index=False)

    print("\n=== STAGE B L2 PIXEL PSF-SUBTRACTION SUMMARY ===")
    print(f"Host-filter stacks processed: {len(df_sum)} ({df_sum['source_id'].nunique()} unique hosts)")
    if len(df_dets):
        for samp in ["blind_positive_control", "single_star_psf_control", "novel_discovery"]:
            sub = df_dets[df_dets["sample"] == samp]
            clean = sub[(~sub["on_spike"]) & (sub["fwhm_ratio"].fillna(1.0).between(0.55, 2.1))]
            print(f"  {samp:26s}: total peaks={len(sub):3d}, clean non-spike={len(clean):3d} ({clean['source_id'].nunique()} hosts)")
    if len(df_inj):
        print(f"\nSynthetic injections completed: {len(df_inj)} trials across {n_inj_hosts_done} single-star controls")
        piv5 = df_inj.pivot_table(index="rho_arcsec", columns="dmag", values="rec_5sig", aggfunc="mean")
        print("5-sigma injection recovery fraction (rho vs dmag):")
        print(piv5.round(2).to_string())


if __name__ == "__main__":
    main()
