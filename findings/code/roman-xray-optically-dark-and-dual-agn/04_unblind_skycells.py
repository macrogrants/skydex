#!/usr/bin/env python3
"""Unblind Roman L3 drizzled (0.055"/px) skycell coadds for ~130+ pure-extragalactic
Chandra CSC + XMM-Newton 5XMM-DR15 + eROSITA eRASS1 sources, alongside:
  - 4x displaced-sky null controls (+-30" RA/Dec on the exact same skycell)
  - Empirical same-skycell PSF construction & held-out single-star PSF controls
  - 1-PSF vs 2-PSF sub-arcsecond dual-nucleus fitting (Delta-BIC, sep, PA, f2/f1)
  - Matched-aperture optical-to-NIR photometry (F062, F158, F184/F213)
Streams one skycell at a time and deletes each _coadd.asdf immediately after processing.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import csv
import gc
import json
import math
import pathlib
import sys
import time
import collections
import numpy as np
from scipy.ndimage import maximum_filter, shift as nd_shift, gaussian_filter
from scipy.optimize import least_squares
from astropy.coordinates import SkyCoord
import astropy.units as u
import asdf

sys.path.insert(0, "common")
import agy_lib

WORK = pathlib.Path("work")
CUTOUT_DIR = WORK / "cutouts"
CUTOUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_DIR = WORK / "_tmp_coadds"
TMP_DIR.mkdir(parents=True, exist_ok=True)

PIX_SCALE = 0.055  # arcsec/pixel for Roman L3 skycell coadds
# 1 MJy/sr * Omega_pix(0.055") in uJy:
OMEGA_PIX_SR = (PIX_SCALE / 206264.806247) ** 2
MJYSR_TO_UJY = 1e12 * OMEGA_PIX_SR  # 1 MJy = 1e12 uJy -> ~0.071102 uJy per (MJy/sr) pixel

# Target skycells: rich pure-extragalactic mix across 1009 (8-band), 1061 (5-band), 1060 (4-band), 1049 (COSMOS), 1062 (EDFS)
SELECTED_CELLS = [
    # 1009 (8-band: F062-F213)
    "1009_245p57x31y44",
    "1009_245p57x30y44",
    "1009_256p34x47y44",
    "1009_256p34x48y43",
    # 1061 (5-band: F062, F106, F146, F158, F213)
    "1061_054m53x62y37",
    "1061_054m53x62y38",
    "1061_054m53x60y64",
    "1061_054m53x58y63",
    "1061_054m53x62y64",
    # 1060 (4-band: F062, F146, F158, F213; outside NGC 1316 core)
    "1060_052m38x59y35",
    "1060_052m38x60y35",
    "1060_052m38x61y35",
    "1060_052m38x62y37",
    # 1049 (COSMOS: F062, F158; deep Chandra + XMM + blind positive controls)
    "1049_149p03x30y43",
    "1049_149p03x31y36",
    "1049_149p03x33y37",
    "1049_149p03x33y39",
    "1049_149p03x31y44",
    "1049_149p03x32y39",
]

NEARBY_GALS = [
    ("NGC1316", 50.6738, -37.2082, 300.0),
    ("NGC300",  13.7228, -37.6844, 540.0),
    ("NGC1433", 55.5065, -47.2219, 240.0),
]


def near_big_gal(ra: float, dec: float) -> bool:
    for _, gra, gdec, r_as in NEARBY_GALS:
        d = math.hypot((ra - gra) * math.cos(math.radians(gdec)), dec - gdec) * 3600.0
        if d < r_as:
            return True
    return False


def sigma_clip_stats(arr: np.ndarray, niter: int = 3, sigma: float = 3.0) -> tuple[float, float]:
    v = arr[np.isfinite(arr)]
    if v.size < 10:
        return 0.0, 1.0
    for _ in range(niter):
        med = float(np.median(v))
        mad = float(np.median(np.abs(v - med))) * 1.4826
        if mad <= 0:
            break
        v = v[np.abs(v - med) < sigma * mad]
        if v.size < 10:
            break
    med = float(np.median(v))
    mad = float(np.median(np.abs(v - med))) * 1.4826
    return med, max(mad, 1e-6)


def build_empirical_psf(data: np.ndarray, err: np.ndarray, half: int = 12) -> tuple[np.ndarray, list[np.ndarray]]:
    """Build a normalized (2*half+1)x(2*half+1) empirical PSF from bright, isolated,
    compact unsaturated point sources on the same skycell. Also return 5 held-out star stamps."""
    ny, nx = data.shape
    # Sample interior region
    sub = data[200:ny-200, 200:nx-200]
    med, std = sigma_clip_stats(sub[::4, ::4])
    # Find local maxima above 40*std and below 2000*std (unsaturated)
    sm = gaussian_filter(np.nan_to_num(sub, nan=med), 1.0)
    mx = maximum_filter(sm, size=41)
    peaks = np.argwhere((sm == mx) & (sm > med + 40.0 * std) & (sm < med + 3000.0 * std))

    stamps = []
    yy, xx = np.mgrid[-half:half+1, -half:half+1]
    r2 = xx*xx + yy*yy
    for py, px in peaks:
        y0, x0 = int(py) + 200, int(px) + 200
        if y0 - half - 5 < 0 or y0 + half + 6 >= ny or x0 - half - 5 < 0 or x0 + half + 6 >= nx:
            continue
        cut = data[y0-half:y0+half+1, x0-half:x0+half+1].astype(np.float64)
        if not np.all(np.isfinite(cut)):
            continue
        bg, _ = sigma_clip_stats(cut[r2 >= (half - 2)**2])
        cut_s = cut - bg
        # Check compactness (point source vs galaxy): flux in r<=3 / flux in r<=8
        f3 = float(np.sum(cut_s[r2 <= 9]))
        f8 = float(np.sum(cut_s[r2 <= 64]))
        if f8 <= 0 or f3 <= 0:
            continue
        conc = f3 / f8
        if conc < 0.50 or conc > 0.98:
            continue
        # Check isolation: no bright neighbor in r=5..11
        ring = cut_s[(r2 >= 25) & (r2 <= 121)]
        if np.max(ring) > 0.15 * np.max(cut_s):
            continue
        # Sub-pixel centroid in r<=3
        core = np.maximum(cut_s, 0.0) * (r2 <= 9)
        s = float(np.sum(core))
        if s <= 0:
            continue
        dx = float(np.sum(core * xx) / s)
        dy = float(np.sum(core * yy) / s)
        if abs(dx) > 1.5 or abs(dy) > 1.5:
            continue
        aligned = nd_shift(cut_s, (-dy, -dx), order=3, mode="nearest")
        tot = float(np.sum(aligned[r2 <= 64]))
        if tot > 0:
            stamps.append((conc, aligned / tot, cut, err[y0-half:y0+half+1, x0-half:x0+half+1].astype(np.float64)))

    # Sort by compactness (most point-like stars first)
    stamps.sort(key=lambda x: -x[0])
    if len(stamps) < 5:
        # Fallback Gaussian PSF (FWHM ~ 2.5 px = 0.14")
        g = np.exp(-0.5 * r2 / (1.1**2))
        g /= np.sum(g)
        return g, []

    # Take top 15 for PSF stack, hold out up to 5 next-best for single-star control
    psf_stack = np.median([s[1] for s in stamps[:min(15, max(5, len(stamps)-5))]], axis=0)
    psf_stack = np.maximum(psf_stack, 0.0)
    psf_stack /= np.sum(psf_stack)
    held_out = [(s[2], s[3]) for s in stamps[min(15, max(5, len(stamps)-5)):min(20, len(stamps))]]
    return psf_stack, held_out


def fit_1vs2_psf(stamp: np.ndarray, err_stamp: np.ndarray, psf: np.ndarray) -> dict:
    """Fit 1 empirical PSF vs 2 empirical PSFs to a cutout centered on the primary peak.
    Returns Delta-BIC, separation (arcsec), PA (deg), flux ratio f2/f1, reduced chi2.
    """
    h, w = stamp.shape
    cy, cx = h // 2, w // 2
    ph, pw = psf.shape
    py_h, px_h = ph // 2, pw // 2

    # Clean err
    med_bg, mad_bg = sigma_clip_stats(stamp)
    sig = np.where(np.isfinite(err_stamp) & (err_stamp > 0), err_stamp, mad_bg)
    # Add 2% PSF systematic floor so bright cores don't produce fake Delta-BIC from minor PSF mismatch
    sig = np.hypot(sig, 0.03 * np.maximum(stamp - med_bg, 0.0))
    mask = np.isfinite(stamp) & np.isfinite(sig) & (sig > 0)
    n_pix = int(np.sum(mask))
    if n_pix < 50:
        return {"ok": False}

    # Embed PSF onto stamp grid at fractional (x, y)
    def render_psf(x0: float, y0: float) -> np.ndarray:
        canvas = np.zeros((h, w), dtype=np.float64)
        # place PSF centered at (cx, cy) then shift by (y0-cy, x0-cx)
        y1, y2 = cy - py_h, cy + py_h + 1
        x1, x2 = cx - px_h, cx + px_h + 1
        if y1 >= 0 and y2 <= h and x1 >= 0 and x2 <= w:
            canvas[y1:y2, x1:x2] = psf
        else:
            # crop PSF if stamp smaller
            sy1, sy2 = max(0, -y1), ph - max(0, y2 - h)
            sx1, sx2 = max(0, -x1), pw - max(0, x2 - w)
            canvas[max(0, y1):min(h, y2), max(0, x1):min(w, x2)] = psf[sy1:sy2, sx1:sx2]
        return nd_shift(canvas, (y0 - cy, x0 - cx), order=1, mode="constant", cval=0.0)

    # Initial flux estimate
    f_raw = float(np.nansum(stamp[cy-4:cy+5, cx-4:cx+5] - med_bg))
    f_init = max(f_raw, 1e-3) if np.isfinite(f_raw) else 1.0
    if not np.isfinite(med_bg):
        med_bg = 0.0
    if not np.isfinite(mad_bg) or mad_bg <= 0:
        mad_bg = 1e-3

    # 1-PSF fit: params = [x1, y1, f1, bg]
    def res1(p):
        mod = p[2] * render_psf(p[0], p[1]) + p[3]
        return ((stamp - mod) / sig)[mask]

    try:
        r1 = least_squares(
            res1,
            x0=[float(cx), float(cy), f_init, med_bg],
            bounds=([cx - 5.0, cy - 5.0, 0.0, med_bg - 10*mad_bg], [cx + 5.0, cy + 5.0, f_init * 20.0 + 1.0, med_bg + 10*mad_bg]),
            max_nfev=80,
        )
    except Exception:
        return {"ok": False}
    chi2_1 = float(np.sum(r1.fun ** 2))
    mod1 = r1.x[2] * render_psf(r1.x[0], r1.x[1]) + r1.x[3]
    resid1 = np.where(mask, stamp - mod1, 0.0)

    # Find best secondary peak in residual within 4.5..32 px (0.25"..1.76") of primary
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.hypot(xx - r1.x[0], yy - r1.x[1])
    sm_res = gaussian_filter(resid1, 1.0)
    ring_mask = (dist >= 4.0) & (dist <= min(32.0, h * 0.45)) & mask
    if not np.any(ring_mask):
        return {"ok": False}
    idx_max = int(np.argmax(np.where(ring_mask, sm_res, -1e30)))
    y2_0, x2_0 = divmod(idx_max, w)
    x2_0 = float(np.clip(x2_0, 2.1, w - 3.1))
    y2_0 = float(np.clip(y2_0, 2.1, h - 3.1))
    f2_0 = float(np.clip(max(float(resid1[int(round(y2_0)), int(round(x2_0))]) / max(float(np.max(psf)), 0.05), 0.05 * r1.x[2]), 1e-6, f_init * 19.0 + 0.9))
    bg_0 = float(np.clip(r1.x[3], med_bg - 9.9*mad_bg, med_bg + 9.9*mad_bg))
    f1_0 = float(np.clip(r1.x[2], 1e-6, f_init * 19.0 + 0.9))
    x1_0 = float(np.clip(r1.x[0], cx - 5.9, cx + 5.9))
    y1_0 = float(np.clip(r1.x[1], cy - 5.9, cy + 5.9))

    # 2-PSF fit: params = [x1, y1, f1, x2, y2, f2, bg]
    def res2(p):
        mod = p[2] * render_psf(p[0], p[1]) + p[5] * render_psf(p[3], p[4]) + p[6]
        return ((stamp - mod) / sig)[mask]

    r2 = least_squares(
        res2,
        x0=[x1_0, y1_0, f1_0, x2_0, y2_0, f2_0, bg_0],
        bounds=(
            [cx - 6.0, cy - 6.0, 0.0, 2.0, 2.0, 0.0, med_bg - 10*mad_bg],
            [cx + 6.0, cy + 6.0, f_init * 20.0 + 1.0, w - 3.0, h - 3.0, f_init * 20.0 + 1.0, med_bg + 10*mad_bg],
        ),
        max_nfev=120,
    )
    chi2_2 = float(np.sum(r2.fun ** 2))
    dbic = (chi2_1 - chi2_2) - 3.0 * math.log(n_pix)

    dx = r2.x[3] - r2.x[0]
    dy = r2.x[4] - r2.x[1]
    sep_px = math.hypot(dx, dy)
    sep_as = sep_px * PIX_SCALE
    pa_deg = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0  # approx E of N (north-up coadd)
    f1_fit, f2_fit = float(r2.x[2]), float(r2.x[5])
    frat = min(f1_fit, f2_fit) / max(f1_fit, f2_fit, 1e-12)
    return {
        "ok": True,
        "dbic": round(dbic, 1),
        "chi2_red_1": round(chi2_1 / max(1, n_pix - 4), 2),
        "chi2_red_2": round(chi2_2 / max(1, n_pix - 7), 2),
        "sep_arcsec": round(sep_as, 3),
        "pa_deg": round(pa_deg, 1),
        "flux_ratio": round(frat, 3),
        "x1": float(r2.x[0]), "y1": float(r2.x[1]),
        "x2": float(r2.x[3]), "y2": float(r2.x[4]),
    }


def measure_aperture(data: np.ndarray, err: np.ndarray, xc: float, yc: float, r_ap_px: float = 7.0) -> dict:
    """Matched circular aperture photometry (r=7 px = 0.385") with local annulus background (r=30..50 px)."""
    ny, nx = data.shape
    ix, iy = int(round(xc)), int(round(yc))
    half = 55
    if ix - half < 0 or ix + half + 1 >= nx or iy - half < 0 or iy + half + 1 >= ny:
        return {"ok": False}
    cut = data[iy-half:iy+half+1, ix-half:ix+half+1].astype(np.float64)
    ecut = err[iy-half:iy+half+1, ix-half:ix+half+1].astype(np.float64)
    yy, xx = np.mgrid[-half:half+1, -half:half+1]
    # exact subpixel distance from (xc, yc)
    r2 = (xx - (xc - ix))**2 + (yy - (yc - iy))**2
    ann = (r2 >= 30.0**2) & (r2 <= 50.0**2) & np.isfinite(cut)
    if np.sum(ann) < 50:
        return {"ok": False}
    bg, bg_std = sigma_clip_stats(cut[ann])
    ap = (r2 <= r_ap_px**2) & np.isfinite(cut)
    n_ap = int(np.sum(ap))
    if n_ap < 20:
        return {"ok": False}
    flux_mjysr = float(np.sum(cut[ap] - bg))
    # Empirical noise: combine pipeline err and sky MAD (accounts for drizzled pixel correlation ~1.8x)
    var_pipe = float(np.sum(np.where(np.isfinite(ecut[ap]) & (ecut[ap] > 0), ecut[ap]**2, bg_std**2)))
    var_sky = n_ap * (bg_std * 1.8) ** 2
    ferr_mjysr = math.sqrt(max(var_pipe, var_sky))
    snr = flux_mjysr / ferr_mjysr if ferr_mjysr > 0 else 0.0
    f_ujy = flux_mjysr * MJYSR_TO_UJY
    e_ujy = ferr_mjysr * MJYSR_TO_UJY
    mag = (23.90 - 2.5 * math.log10(f_ujy)) if f_ujy > 0 else 99.0
    mag_lim5 = 23.90 - 2.5 * math.log10(max(5.0 * e_ujy, 1e-6))
    return {
        "ok": True,
        "flux_uJy": round(f_ujy, 4),
        "err_uJy": round(e_ujy, 4),
        "snr": round(snr, 2),
        "mag_ab": round(mag, 3) if snr >= 3.0 else None,
        "mag_lim5": round(mag_lim5, 3),
    }


def find_peak_in_circle(data: np.ndarray, xc: float, yc: float, r_search_px: float) -> tuple[float, float, float]:
    """Locate the brightest smoothed peak within r_search_px of (xc, yc)."""
    ny, nx = data.shape
    half = int(math.ceil(r_search_px)) + 15
    ix, iy = int(round(xc)), int(round(yc))
    if ix - half < 0 or ix + half + 1 >= nx or iy - half < 0 or iy + half + 1 >= ny:
        return xc, yc, 0.0
    cut = data[iy-half:iy+half+1, ix-half:ix+half+1].astype(np.float64)
    bg, std = sigma_clip_stats(cut)
    sm = gaussian_filter(np.nan_to_num(cut - bg, nan=0.0), 1.5)
    yy, xx = np.mgrid[-half:half+1, -half:half+1]
    r2 = (xx - (xc - ix))**2 + (yy - (yc - iy))**2
    in_c = r2 <= r_search_px**2
    if not np.any(in_c):
        return xc, yc, 0.0
    idx = int(np.argmax(np.where(in_c, sm, -1e30)))
    py, px = divmod(idx, cut.shape[1])
    pk_snr = float(sm[py, px] / max(std, 1e-6))
    # Subpixel centroid in 3x3 around peak
    x_best = ix - half + px
    y_best = iy - half + py
    if 1 <= py < cut.shape[0] - 1 and 1 <= px < cut.shape[1] - 1:
        sub = np.maximum(cut[py-1:py+2, px-1:px+2] - bg, 0.0)
        s = float(np.sum(sub))
        if s > 0:
            gy, gx = np.mgrid[-1:2, -1:2]
            x_best += float(np.sum(sub * gx) / s)
            y_best += float(np.sum(sub * gy) / s)
    return float(x_best), float(y_best), pk_snr


def main():
    manifest = json.loads((WORK / "skycell_manifest.json").read_text())
    xrows = list(csv.DictReader(open(WORK / "xray_l3_matched.csv")))

    # Add top 2 EDFS 1062 skycells automatically
    edfs_cells = sorted(
        [(cid, info["n_xray"]) for cid, info in manifest.items() if info["prog"] == "1062"],
        key=lambda x: -x[1]
    )[:2]
    target_cells = list(SELECTED_CELLS) + [c[0] for c in edfs_cells if c[0] not in SELECTED_CELLS]
    print(f"Unblinding {len(target_cells)} skycells...", flush=True)

    # Group pure-extragalactic X-ray sources by skycell
    by_cell = collections.defaultdict(list)
    for r in xrows:
        if near_big_gal(float(r["ra"]), float(r["dec"])):
            continue
        cid = f"{r['l3_prog']}_{r['l3_cell']}"
        if cid in target_cells:
            by_cell[cid].append(r)

    total_src = sum(len(v) for v in by_cell.values())
    print(f"Total pure-extragalactic X-ray sources in {len(target_cells)} skycells: {total_src}", flush=True)

    real_results = list(csv.DictReader(open(WORK / "unblind_real.csv"))) if (WORK / "unblind_real.csv").exists() else []
    null_results = list(csv.DictReader(open(WORK / "unblind_null4x.csv"))) if (WORK / "unblind_null4x.csv").exists() else []
    star_psf_controls = list(csv.DictReader(open(WORK / "star_psf_controls.csv"))) if (WORK / "star_psf_controls.csv").exists() else []
    done_cells = {r["cell"] for r in real_results}
    if done_cells:
        print(f"Resuming: skipping {len(done_cells)} already-completed skycells ({sorted(done_cells)})", flush=True)

    for ci, cid in enumerate(target_cells, 1):
        if cid in done_cells:
            continue
        slist = by_cell.get(cid, [])
        if not slist or cid not in manifest:
            continue
        info = manifest[cid]
        coadds = info["coadds"]
        # Choose bands to load: f062 + f158 + (f213 if available else f184 if available)
        bands = []
        if "f062" in coadds:
            bands.append("f062")
        if "f158" in coadds:
            bands.append("f158")
        if "f213" in coadds:
            bands.append("f213")
        elif "f184" in coadds:
            bands.append("f184")
        if len(bands) < 2:
            continue

        red_band = bands[-1]  # f213, f184, or f158
        print(f"\n[{ci}/{len(target_cells)}] {cid} (N_xray={len(slist)}, bands={bands})", flush=True)

        # Download bands for this skycell into TMP_DIR (deleted at end of loop!)
        loaded = {}
        tmp_files = []
        try:
            for b in bands:
                t0 = time.time()
                fp = TMP_DIR / f"{cid}_{b}_coadd.asdf"
                tmp_files.append(fp)
                agy_lib.fetch_roman_file(coadds[b], fp)
                af = asdf.open(fp)
                data = np.array(af["roman"]["data"], dtype=np.float32)
                err = np.array(af["roman"]["err"], dtype=np.float32)
                wcs = af["roman"]["meta"]["wcs"]
                af.close()
                psf, held_stars = build_empirical_psf(data, err, half=12)
                loaded[b] = {"data": data, "err": err, "wcs": wcs, "psf": psf}
                # Test held-out single stars for PSF control
                for si, (hst, herr) in enumerate(held_stars[:3]):
                    # pad or use 25x25
                    res_s = fit_1vs2_psf(hst, herr, psf)
                    if res_s.get("ok"):
                        star_psf_controls.append({
                            "cell": cid, "band": b, "star_idx": si,
                            "dbic": res_s["dbic"], "sep_arcsec": res_s["sep_arcsec"],
                            "flux_ratio": res_s["flux_ratio"], "chi2_red_1": res_s["chi2_red_1"]
                        })
                print(f"  loaded {b} ({time.time()-t0:.1f}s, {len(held_stars)} ctrl stars)", flush=True)

            # Process every X-ray source + 4 displaced-sky null controls (+-30" RA/Dec)
            offsets = [("REAL", 0.0, 0.0), ("NULL_E", 30.0, 0.0), ("NULL_W", -30.0, 0.0), ("NULL_N", 0.0, 30.0), ("NULL_S", 0.0, -30.0)]
            for s in slist:
                ra0, dec0 = float(s["ra"]), float(s["dec"])
                pos_err = float(s["pos_err_1sig"]) if s["pos_err_1sig"] else 1.5
                r_search_as = min(3.5, max(1.8, 2.5 * pos_err))
                r_search_px = r_search_as / PIX_SCALE

                for tag, dra_as, ddec_as in offsets:
                    ra = ra0 + dra_as / (3600.0 * math.cos(math.radians(dec0)))
                    dec = dec0 + ddec_as / 3600.0
                    sc = SkyCoord(ra * u.deg, dec * u.deg)

                    # Locate peak in reddest NIR band
                    rb = loaded[red_band]
                    xc_nom, yc_nom = rb["wcs"].world_to_pixel(sc)
                    xc_nom, yc_nom = float(xc_nom), float(yc_nom)
                    ny, nx = rb["data"].shape
                    if not (80 <= xc_nom < nx - 80 and 80 <= yc_nom < ny - 80):
                        continue

                    x_pk, y_pk, pk_snr = find_peak_in_circle(rb["data"], xc_nom, yc_nom, r_search_px)
                    sep_x_as = math.hypot(x_pk - xc_nom, y_pk - yc_nom) * PIX_SCALE
                    pk_sc = rb["wcs"].pixel_to_world(x_pk, y_pk)
                    pk_ra, pk_dec = float(pk_sc.ra.deg), float(pk_sc.dec.deg)

                    # Matched-aperture photometry across all loaded bands at exact (pk_ra, pk_dec)
                    phot = {}
                    for b in bands:
                        bx, by = loaded[b]["wcs"].world_to_pixel(pk_sc)
                        phot[b] = measure_aperture(loaded[b]["data"], loaded[b]["err"], float(bx), float(by), r_ap_px=7.0)

                    p_red = phot[red_band]
                    p_opt = phot.get("f062", {"ok": False})
                    p_158 = phot.get("f158", {"ok": False})
                    if not p_red.get("ok"):
                        continue

                    # Compute optical-to-NIR color (lower limit if f062 SNR < 5)
                    m_red = p_red["mag_ab"] if p_red["mag_ab"] is not None else p_red["mag_lim5"]
                    f062_det = (p_opt.get("ok") and p_opt["snr"] >= 5.0 and p_opt["mag_ab"] is not None)
                    m_062 = p_opt["mag_ab"] if f062_det else (p_opt.get("mag_lim5") if p_opt.get("ok") else None)
                    color_opt_red = round(m_062 - m_red, 3) if (m_062 is not None and p_red["snr"] >= 5.0) else None

                    # 1-PSF vs 2-PSF fit if NIR SNR >= 15
                    psf_fits = {}
                    if p_red["snr"] >= 15.0:
                        for b in bands:
                            if not phot[b].get("ok") or phot[b]["snr"] < 12.0:
                                continue
                            bx, by = loaded[b]["wcs"].world_to_pixel(pk_sc)
                            ix, iy = int(round(float(bx))), int(round(float(by)))
                            sh = 18  # 37x37 stamp (~2.0"x2.0")
                            st = loaded[b]["data"][iy-sh:iy+sh+1, ix-sh:ix+sh+1].astype(np.float64)
                            est = loaded[b]["err"][iy-sh:iy+sh+1, ix-sh:ix+sh+1].astype(np.float64)
                            psf_fits[b] = fit_1vs2_psf(st, est, loaded[b]["psf"])

                    rec = {
                        "tag": tag,
                        "cell": cid,
                        "prog": info["prog"],
                        "mission": s["mission"],
                        "missions_all": s["missions_all"],
                        "name": s["name"],
                        "xray_ra": ra0,
                        "xray_dec": dec0,
                        "pos_err_1sig": pos_err,
                        "flux_cgs": s["flux_cgs"],
                        "hr": s["hr"],
                        "sig_or_ml": s["sig_or_ml"],
                        "n_gaia_2p5": s["n_gaia_2p5"],
                        "gaia_gmag": s["gaia_gmag"],
                        "pk_ra": round(pk_ra, 6),
                        "pk_dec": round(pk_dec, 6),
                        "sep_xray_nir_as": round(sep_x_as, 3),
                        "red_band": red_band,
                        "red_snr": p_red["snr"],
                        "red_mag": p_red["mag_ab"] if p_red["mag_ab"] is not None else "",
                        "red_lim5": p_red["mag_lim5"],
                        "f158_snr": p_158.get("snr", ""),
                        "f158_mag": p_158.get("mag_ab", "") if p_158.get("mag_ab") is not None else "",
                        "f062_snr": p_opt.get("snr", ""),
                        "f062_mag": p_opt.get("mag_ab", "") if f062_det else "",
                        "f062_lim5": p_opt.get("mag_lim5", ""),
                        "f062_det": int(f062_det),
                        "color_062_red": color_opt_red if color_opt_red is not None else "",
                        "dbic_red": psf_fits.get(red_band, {}).get("dbic", ""),
                        "sep2_red": psf_fits.get(red_band, {}).get("sep_arcsec", ""),
                        "pa2_red": psf_fits.get(red_band, {}).get("pa_deg", ""),
                        "frat_red": psf_fits.get(red_band, {}).get("flux_ratio", ""),
                        "dbic_158": psf_fits.get("f158", {}).get("dbic", ""),
                        "sep2_158": psf_fits.get("f158", {}).get("sep_arcsec", ""),
                        "dbic_062": psf_fits.get("f062", {}).get("dbic", ""),
                        "sep2_062": psf_fits.get("f062", {}).get("sep_arcsec", ""),
                    }

                    if tag == "REAL":
                        real_results.append(rec)
                        # Save compact cutout NPZ for interesting Channel 1 or Channel 2 candidates (or bright controls)
                        is_ch2 = (int(s["n_gaia_2p5"]) == 0 and p_red["snr"] >= 10.0 and color_opt_red is not None and color_opt_red >= 2.0)
                        is_ch1 = (psf_fits.get(red_band, {}).get("dbic", -999) >= 25.0 and psf_fits.get(red_band, {}).get("flux_ratio", 0) >= 0.05)
                        if is_ch1 or is_ch2:
                            cut_dict = {"meta": json.dumps(rec)}
                            for b in bands:
                                bx, by = loaded[b]["wcs"].world_to_pixel(pk_sc)
                                ix, iy = int(round(float(bx))), int(round(float(by)))
                                ch = 50  # 101x101 (~5.55"x5.55")
                                cut_dict[f"data_{b}"] = loaded[b]["data"][iy-ch:iy+ch+1, ix-ch:ix+ch+1]
                                cut_dict[f"err_{b}"] = loaded[b]["err"][iy-ch:iy+ch+1, ix-ch:ix+ch+1]
                                cut_dict[f"psf_{b}"] = loaded[b]["psf"]
                            safe_nm = "".join(c if c.isalnum() else "_" for c in s["name"])
                            np.savez_compressed(CUTOUT_DIR / f"{cid}_{safe_nm}.npz", **cut_dict)
                    else:
                        null_results.append(rec)

        finally:
            loaded.clear()
            gc.collect()
            for fp in tmp_files:
                fp.unlink(missing_ok=True)
            print(f"  cleaned temp coadds for {cid}", flush=True)

        # Incremental checkpoint after every skycell
        if real_results:
            with open(WORK / "unblind_real.csv", "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(real_results[0].keys()))
                w.writeheader()
                w.writerows(real_results)
        if null_results:
            with open(WORK / "unblind_null4x.csv", "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(null_results[0].keys()))
                w.writeheader()
                w.writerows(null_results)
        if star_psf_controls:
            with open(WORK / "star_psf_controls.csv", "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(star_psf_controls[0].keys()))
                w.writeheader()
                w.writerows(star_psf_controls)

    print(f"\nDONE! Real unblinded={len(real_results)}, 4x-Null={len(null_results)}, Star-PSF controls={len(star_psf_controls)}", flush=True)


if __name__ == "__main__":
    main()
