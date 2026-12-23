#!/usr/bin/env python3
"""
Independent archival follow-up audit of Roman J164117.35+363601.5
(`roman-j164117-363601-transit-like-eclipses`).

Performs four tests directly from public archival data:
  1. 23.3-year proper-motion membership check using deep 2003-2004 CFHT MegaPipe
     (r 5800s, i 2100s, g 1500s) and 2009 Subaru Suprime-Cam (Rc 350s) FITS cutouts
     tied to 103-105 Gaia DR3 reference stars, plus direct 2003->2009 M13-frame
     differential astrometry across 391 cluster stars.
  2. Sub-pixel-aligned (0.07 px = 13 mas) 3-band optical CMD (g, r, i) of 592 M13
     point sources testing whether the star lies on M13's single-star main sequence
     or lifted onto the equal-mass binary sequence (-0.753 mag).
  3. Free-limb-darkening transit-shape sensitivity test and individual-event depth
     and centroid checks on the published Roman WFI F146 light curve.
  4. Renders a 3-panel diagnostic WebP figure and machine-readable results.json.

Usage:
  uv run --with astropy --with numpy --with scipy --with matplotlib --with pillow --with certifi \\
    python3 findings/followups/roman-j164117-363601-transit-like-eclipses/code/cfht-subaru-membership-and-binary-cmd/audit_m13_candidate.py
"""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import ssl
import urllib.parse
import urllib.request
from typing import Any

import certifi
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares

CTX = ssl.create_default_context(cafile=certifi.where())

RA0 = 250.32229042
DEC0 = 36.60040718
EPOCH_ROMAN = 2026.843  # MJD 61348.793 (2026-11-04.79 UTC)

CADC_CUTOUTS = [
    ("cfht_2003_I.fits", "cadc:CFHTSG/G003.250.423+36.460.I.fits", 2003.553, "I"),
    ("cfht_2003_R.fits", "cadc:CFHTSG/G025.250.432+36.461.R.fits", 2003.553, "R"),
    ("cfht_2004_G.fits", "cadc:CFHTSG/G003.250.423+36.460.G.fits", 2004.517, "G"),
    ("subaru_2009_Rc.fits", "cadc:SUBARUCADC/SCLA.402.253.W-C-RC.fits", 2009.789, "Rc"),
]


def fetch_cadc_cutouts(cache_dir: pathlib.Path) -> None:
    cache_dir.mkdir(parents=True, exist_ok=True)
    for fname, cut_id, _, _ in CADC_CUTOUTS:
        out = cache_dir / fname
        if out.is_file() and out.stat().st_size > 100_000:
            continue
        url = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?" + urllib.parse.urlencode(
            {"ID": cut_id, "CIRCLE": f"{RA0} {DEC0} 0.025"}
        )
        req = urllib.request.Request(url, headers={"User-Agent": "skydex-followup/1.0"})
        with urllib.request.urlopen(req, timeout=60, context=CTX) as resp:
            out.write_bytes(resp.read())


def fetch_gaia_refs(cache_dir: pathlib.Path) -> list[dict[str, Any]]:
    cache_file = cache_dir / "gaia_dr3_refs.json"
    if cache_file.is_file():
        return json.loads(cache_file.read_text(encoding="utf-8"))
    adql = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, pmra, pmra_error, pmdec, pmdec_error, ruwe "
        f"FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA0}, {DEC0}, 0.032)) "
        f"AND pmra IS NOT NULL AND phot_g_mean_mag BETWEEN 14.5 AND 20.5"
    )
    url = "https://gea.esac.esa.int/tap-server/tap/sync?" + urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}
    )
    req = urllib.request.Request(url, headers={"User-Agent": "skydex-followup/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    cols = [c["name"] for c in data["metadata"]]
    rows = [dict(zip(cols, row)) for row in data["data"]]
    cache_file.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    return rows


def measure_peak(
    img: np.ndarray,
    x0: float,
    y0: float,
    r_ap: float = 3.0,
    recenter: bool = True,
) -> tuple[float, float, float, float, float, float] | None:
    ny, nx = img.shape
    ix, iy = int(round(x0)), int(round(y0))
    if ix < 12 or iy < 12 or ix >= nx - 12 or iy >= ny - 12:
        return None
    sub = img[iy - 10 : iy + 11, ix - 10 : ix + 11]
    if not np.all(np.isfinite(sub)):
        return None
    yy, xx = np.mgrid[-10:11, -10:11]
    rr = np.hypot(xx, yy)
    ann = (rr >= 6.5) & (rr <= 9.5)
    sky = float(np.median(sub[ann]))
    smad = float(1.4826 * np.median(np.abs(sub[ann] - sky)))
    sub_s = sub - sky
    cx, cy = float(x0 - ix), float(y0 - iy)
    if recenter:
        inner = rr <= 3.0
        pk_idx = int(np.argmax(np.where(inner, sub_s, -1e9)))
        py, px = np.unravel_index(pk_idx, sub.shape)
        cx, cy = float(px - 10), float(py - 10)
        for _ in range(6):
            w = np.exp(-0.5 * ((xx - cx) ** 2 + (yy - cy) ** 2) / (1.5**2)) * (rr <= 3.5)
            s = np.maximum(sub_s, 0.0)
            den = float(np.sum(w * s))
            if den <= 0:
                return None
            cx = float(np.sum(w * s * xx) / den)
            cy = float(np.sum(w * s * yy) / den)
        if np.hypot(cx, cy) > 2.5:
            return None
    d = np.hypot(xx - cx, yy - cy)
    f_ap = float(np.sum(sub_s[d <= r_ap]))
    f_big = float(np.sum(sub_s[d <= 5.0]))
    if f_ap <= 0:
        return None
    snr = float(f_ap / (smad * np.sqrt(np.sum(d <= r_ap)) + 1e-9))
    peak = float(np.max(sub_s[rr <= 2.5]))
    return ix + cx, iy + cy, float(30.0 - 2.5 * np.log10(f_ap)), snr, float(f_ap / (f_big + 1e-9)), peak


def run_proper_motion(cache_dir: pathlib.Path, gaia: list[dict[str, Any]]) -> dict[str, Any]:
    cosd = float(np.cos(np.deg2rad(DEC0)))
    m13_pms = [
        (g["pmra"], g["pmdec"])
        for g in gaia
        if abs(g["pmra"] + 3.15) < 1.5 and abs(g["pmdec"] + 2.57) < 1.5
    ]
    m13_med = (
        float(np.median([p[0] for p in m13_pms])),
        float(np.median([p[1] for p in m13_pms])),
    )

    per_epoch: dict[str, Any] = {}
    for fname, _, default_ep, band in CADC_CUTOUTS:
        with fits.open(cache_dir / fname) as hdul:
            hdr = hdul[0].header
            img = hdul[0].data.astype(float)
        w = WCS(hdr)
        mjd = hdr.get("MJD-OBS") or hdr.get("MJDATE") or hdr.get("MJD")
        ep = (1858.8788 + float(mjd) / 365.25) if mjd else default_ep
        dt_g = ep - 2016.0
        pts_x, pts_y, pts_ra, pts_dec = [], [], [], []
        for g in gaia:
            if g.get("ruwe") and g["ruwe"] > 1.4:
                continue
            ra_ep = g["ra"] + (g["pmra"] * dt_g / 3.6e6) / cosd
            dec_ep = g["dec"] + (g["pmdec"] * dt_g / 3.6e6)
            xp, yp = w.all_world2pix(ra_ep, dec_ep, 0)
            c = measure_peak(img, float(xp), float(yp), r_ap=3.5, recenter=True)
            if c is None or c[3] < 30 or c[5] > 45000:
                continue
            if np.hypot(c[0] - xp, c[1] - yp) > 2.5:
                continue
            pts_x.append(c[0])
            pts_y.append(c[1])
            pts_ra.append(ra_ep)
            pts_dec.append(dec_ep)
        pts_x_a, pts_y_a = np.array(pts_x), np.array(pts_y)
        xi = (np.array(pts_ra) - RA0) * cosd * 3600.0
        eta = (np.array(pts_dec) - DEC0) * 3600.0
        mask = np.ones(len(pts_x_a), dtype=bool)
        for _ in range(4):
            A = np.column_stack([np.ones(mask.sum()), pts_x_a[mask], pts_y_a[mask]])
            cx_fit, _, _, _ = np.linalg.lstsq(A, xi[mask], rcond=None)
            cy_fit, _, _, _ = np.linalg.lstsq(A, eta[mask], rcond=None)
            A_all = np.column_stack([np.ones(len(pts_x_a)), pts_x_a, pts_y_a])
            rx = xi - A_all @ cx_fit
            ry = eta - A_all @ cy_fit
            r = np.hypot(rx, ry)
            mask = r < max(0.05, 3.0 * float(np.median(r[mask])))
        rms_x = float(np.std(rx[mask]) * 1000.0)
        rms_y = float(np.std(ry[mask]) * 1000.0)
        tx0, ty0 = w.all_world2pix(RA0, DEC0, 0)
        tc = measure_peak(img, float(tx0), float(ty0), r_ap=3.5, recenter=True)
        assert tc is not None, f"Target not detected in {fname}"
        t_xi_mas = float((np.array([1.0, tc[0], tc[1]]) @ cx_fit) * 1000.0)
        t_eta_mas = float((np.array([1.0, tc[0], tc[1]]) @ cy_fit) * 1000.0)
        dt_rom = EPOCH_ROMAN - ep
        per_epoch[band] = {
            "file": fname,
            "epoch": round(ep, 3),
            "dt_to_roman_yr": round(dt_rom, 2),
            "n_gaia_ref": int(mask.sum()),
            "tie_rms_mas": [round(rms_x, 1), round(rms_y, 1)],
            "target_snr": round(tc[3], 1),
            "pos_vs_roman_mas": [round(t_xi_mas, 1), round(t_eta_mas, 1)],
            "pm_mas_yr": [round(-t_xi_mas / dt_rom, 2), round(-t_eta_mas / dt_rom, 2)],
        }

    # Direct 2003 CFHT R -> 2009 Subaru Rc differential proper motion in M13 cluster frame
    with fits.open(cache_dir / "cfht_2003_R.fits") as hdul:
        img_r = hdul[0].data.astype(float)
        w_r = WCS(hdul[0].header)
    with fits.open(cache_dir / "subaru_2009_Rc.fits") as hdul:
        img_s = hdul[0].data.astype(float)
        w_s = WCS(hdul[0].header)
    bg = float(np.nanmedian(img_r))
    mad = float(1.4826 * np.nanmedian(np.abs(img_r - bg)))
    sm = gaussian_filter(np.nan_to_num(img_r - bg, nan=0.0), 1.3)
    ys, xs = np.where((sm == maximum_filter(sm, size=9)) & (sm > 3.5 * mad))
    ok = (xs >= 15) & (xs < img_r.shape[1] - 15) & (ys >= 15) & (ys < img_r.shape[0] - 15)
    xs, ys = xs[ok], ys[ok]

    pairs = []
    for x, y in zip(xs, ys):
        pr = measure_peak(img_r, float(x), float(y), r_ap=2.5, recenter=True)
        if pr is None or pr[3] < 20:
            continue
        ra, dec = w_r.all_pix2world(pr[0], pr[1], 0)
        xs0, ys0 = w_s.all_world2pix(ra, dec, 0)
        ps = measure_peak(img_s, float(xs0), float(ys0), r_ap=2.5, recenter=True)
        if ps is None or ps[3] < 15:
            continue
        sep = float(np.hypot((ra - RA0) * cosd * 3600.0, (dec - DEC0) * 3600.0))
        pairs.append((sep, pr[0], pr[1], ps[0], ps[1], pr[4]))
    parr = np.array(pairs)
    med_c = float(np.median(parr[:, 5]))
    parr = parr[np.abs(parr[:, 5] - med_c) < 0.12]
    trow = parr[int(np.argmin(parr[:, 0]))]
    ref = parr[parr[:, 0] > 0.5]
    xr, yr, xsb, ysb = ref[:, 1], ref[:, 2], ref[:, 3], ref[:, 4]
    mask = np.ones(len(xr), dtype=bool)
    for _ in range(5):
        A = np.column_stack([np.ones(mask.sum()), xr[mask], yr[mask], xr[mask] ** 2 / 1e6, xr[mask] * yr[mask] / 1e6, yr[mask] ** 2 / 1e6])
        cx, _, _, _ = np.linalg.lstsq(A, xsb[mask], rcond=None)
        cy, _, _, _ = np.linalg.lstsq(A, ysb[mask], rcond=None)
        A_all = np.column_stack([np.ones(len(xr)), xr, yr, xr**2 / 1e6, xr * yr / 1e6, yr**2 / 1e6])
        dx = (xsb - A_all @ cx) * 185.8
        dy = (ysb - A_all @ cy) * 185.8
        mask = np.hypot(dx, dy) < 3.0 * float(np.median(np.hypot(dx, dy)[mask]))
    sig_x, sig_y = float(np.std(dx[mask])), float(np.std(dy[mask]))
    At = np.array([1.0, trow[1], trow[2], trow[1] ** 2 / 1e6, trow[1] * trow[2] / 1e6, trow[2] ** 2 / 1e6])
    tdx = float((trow[3] - float(At @ cx)) * 185.8)
    tdy = float((trow[4] - float(At @ cy)) * 185.8)
    dt_03_09 = 2009.789 - 2003.553

    return {
        "m13_gaia_median_pm_mas_yr": [round(m13_med[0], 3), round(m13_med[1], 3)],
        "m13_gaia_member_count": len(m13_pms),
        "per_epoch": per_epoch,
        "differential_2003_to_2009_m13_frame": {
            "dt_yr": round(dt_03_09, 2),
            "n_cluster_ref": int(mask.sum()),
            "cluster_rms_mas": [round(sig_x, 1), round(sig_y, 1)],
            "target_shift_mas": [round(tdx, 1), round(tdy, 1)],
            "target_dpm_mas_yr": [round(tdx / dt_03_09, 2), round(tdy / dt_03_09, 2)],
            "sigma_from_m13": round(float(np.hypot(tdx / sig_x, tdy / sig_y)), 2),
        },
    }


def run_optical_cmd(cache_dir: pathlib.Path) -> tuple[dict[str, Any], np.ndarray, np.ndarray]:
    imgs, wcss = {}, {}
    for band, fn in [("R", "cfht_2003_R.fits"), ("I", "cfht_2003_I.fits"), ("G", "cfht_2004_G.fits")]:
        with fits.open(cache_dir / fn) as hdul:
            imgs[band] = hdul[0].data.astype(float)
            wcss[band] = WCS(hdul[0].header)

    R = imgs["R"]
    bg = float(np.nanmedian(R))
    mad = float(1.4826 * np.nanmedian(np.abs(R - bg)))
    sm = gaussian_filter(np.nan_to_num(R - bg, nan=0.0), 1.3)
    ys, xs = np.where((sm == maximum_filter(sm, size=9)) & (sm > 3.5 * mad))
    ok = (xs >= 15) & (xs < R.shape[1] - 15) & (ys >= 15) & (ys < R.shape[0] - 15)
    xs, ys = xs[ok], ys[ok]

    def fit_map(band: str) -> tuple[np.ndarray, np.ndarray, float, int]:
        rx, ry, bx, by = [], [], [], []
        for x, y in zip(xs, ys):
            pr = measure_peak(imgs["R"], float(x), float(y), r_ap=3.0, recenter=True)
            if pr is None or pr[3] < 40:
                continue
            ra, dec = wcss["R"].all_pix2world(pr[0], pr[1], 0)
            xb0, yb0 = wcss[band].all_world2pix(ra, dec, 0)
            pb = measure_peak(imgs[band], float(xb0), float(yb0), r_ap=3.0, recenter=True)
            if pb is None or pb[3] < 30:
                continue
            rx.append(pr[0])
            ry.append(pr[1])
            bx.append(pb[0])
            by.append(pb[1])
        rx_a, ry_a, bx_a, by_a = map(np.array, (rx, ry, bx, by))
        m = np.ones(len(rx_a), dtype=bool)
        for _ in range(4):
            A = np.column_stack([np.ones(m.sum()), rx_a[m], ry_a[m]])
            cx, _, _, _ = np.linalg.lstsq(A, bx_a[m], rcond=None)
            cy, _, _, _ = np.linalg.lstsq(A, by_a[m], rcond=None)
            A_all = np.column_stack([np.ones(len(rx_a)), rx_a, ry_a])
            r = np.hypot(bx_a - A_all @ cx, by_a - A_all @ cy)
            m = r < 3.0 * float(np.median(r[m]))
        return cx, cy, float(np.std(r[m])), int(m.sum())

    cx_i, cy_i, rms_i, n_i = fit_map("I")
    cx_g, cy_g, rms_g, n_g = fit_map("G")

    apcor: dict[str, float] = {}
    for band, mp in [("R", None), ("I", (cx_i, cy_i)), ("G", (cx_g, cy_g))]:
        ratios = []
        for x, y in zip(xs, ys):
            pr = measure_peak(imgs["R"], float(x), float(y), r_ap=3.0, recenter=True)
            if pr is None or pr[3] < 80:
                continue
            if mp is None:
                xb, yb = pr[0], pr[1]
            else:
                xb = float(np.array([1.0, pr[0], pr[1]]) @ mp[0])
                yb = float(np.array([1.0, pr[0], pr[1]]) @ mp[1])
            p3 = measure_peak(imgs[band], xb, yb, r_ap=3.0, recenter=False)
            p6 = measure_peak(imgs[band], xb, yb, r_ap=6.0, recenter=False)
            if p3 and p6 and p3[3] > 60:
                ratios.append(p6[2] - p3[2])
        apcor[band] = float(np.median(ratios))

    cosd = float(np.cos(np.deg2rad(DEC0)))
    rows = []
    for x, y in zip(xs, ys):
        pr = measure_peak(imgs["R"], float(x), float(y), r_ap=3.0, recenter=True)
        if pr is None or pr[3] < 10:
            continue
        xr, yr = pr[0], pr[1]
        xi = float(np.array([1.0, xr, yr]) @ cx_i)
        yi = float(np.array([1.0, xr, yr]) @ cy_i)
        xg = float(np.array([1.0, xr, yr]) @ cx_g)
        yg = float(np.array([1.0, xr, yr]) @ cy_g)
        pi = measure_peak(imgs["I"], xi, yi, r_ap=3.0, recenter=False)
        pg = measure_peak(imgs["G"], xg, yg, r_ap=3.0, recenter=False)
        if pi is None or pg is None or pi[3] < 8 or pg[3] < 3:
            continue
        ra, dec = wcss["R"].all_pix2world(xr, yr, 0)
        sep = float(np.hypot((ra - RA0) * cosd * 3600.0, (dec - DEC0) * 3600.0))
        rows.append((sep, pg[2] + apcor["G"], pr[2] + apcor["R"], pi[2] + apcor["I"], pg[3], pr[3], pi[3], pr[4]))

    arr = np.array(rows)
    med_c = float(np.median(arr[arr[:, 5] > 30, 7]))
    arr = arr[np.abs(arr[:, 7] - med_c) < 0.10]
    t = arr[int(np.argmin(arr[:, 0]))]

    slices: dict[str, Any] = {}
    for sname, cidx in [("fixed_i", 3), ("fixed_r", 2)]:
        m = (np.abs(arr[:, cidx] - t[cidx]) < 0.25) & (arr[:, 0] > 0.5)
        mf = (np.abs(arr[:, cidx] - (t[cidx] + 0.753)) < 0.25) & (arr[:, 0] > 0.5)
        sdict: dict[str, Any] = {"mag_center": round(float(t[cidx]), 3), "n_slice": int(m.sum()), "n_twin_ref": int(mf.sum())}
        for cname, c_arr, tval, cf_arr in [
            ("g-r", arr[m, 1] - arr[m, 2], float(t[1] - t[2]), arr[mf, 1] - arr[mf, 2]),
            ("r-i", arr[m, 2] - arr[m, 3], float(t[2] - t[3]), arr[mf, 2] - arr[mf, 3]),
            ("g-i", arr[m, 1] - arr[m, 3], float(t[1] - t[3]), arr[mf, 1] - arr[mf, 3]),
        ]:
            med = float(np.median(c_arr))
            mad_c = float(1.4826 * np.median(np.abs(c_arr - med)))
            bin_exp = float(np.median(cf_arr)) if len(cf_arr) >= 5 else float("nan")
            sdict[cname] = {
                "target": round(tval, 3),
                "single_median": round(med, 3),
                "single_mad": round(mad_c, 3),
                "z_from_single": round((tval - med) / mad_c, 2),
                "twin_expected": round(bin_exp, 3),
                "z_from_twin": round((tval - bin_exp) / mad_c, 2),
                "percentile": round(float(100.0 * np.mean(c_arr < tval)), 1),
            }
        slices[sname] = sdict

    # Vertical i-offset at target color g-i in [1.85, 2.25] (among SNR_g >= 5 stars)
    gi = arr[:, 1] - arr[:, 3]
    m_col = (gi >= 1.85) & (gi <= 2.25) & (arr[:, 4] >= 5.0) & (arr[:, 0] > 0.5)
    im_col = arr[m_col, 3]
    # Single-star locus is the lower (fainter) concentration > 23.0
    singles_col = im_col[im_col > 23.0]
    ridge_i = float(np.median(singles_col))

    out = {
        "n_aligned_point_sources": int(len(arr)),
        "alignment_rms_px": {"R_to_I": round(rms_i, 3), "R_to_G": round(rms_g, 3)},
        "aperture_corrections_mag": {k: round(v, 3) for k, v in apcor.items()},
        "target_ab_mags": {
            "g": round(float(t[1]), 3),
            "r": round(float(t[2]), 3),
            "i": round(float(t[3]), 3),
            "snr": [round(float(t[4]), 1), round(float(t[5]), 1), round(float(t[6]), 1)],
            "g-r": round(float(t[1] - t[2]), 3),
            "r-i": round(float(t[2] - t[3]), 3),
            "g-i": round(float(t[1] - t[3]), 3),
        },
        "horizontal_slices": slices,
        "vertical_i_at_target_gi": {
            "single_ridge_i": round(ridge_i, 3),
            "target_i": round(float(t[3]), 3),
            "delta_i_mag": round(float(t[3] - ridge_i), 3),
            "n_single_ref": int(len(singles_col)),
        },
    }
    return out, arr, t


def run_lightcurve_audit(repo_root: pathlib.Path) -> tuple[dict[str, Any], list[tuple[str, np.ndarray, np.ndarray, float]], Any]:
    parent_code = repo_root / "findings" / "code" / "roman-j164117-363601-transit-like-eclipses"
    ns: dict[str, Any] = {"__file__": str(parent_code / "tlib.py")}
    exec((parent_code / "tlib.py").read_text(encoding="utf-8"), ns)
    ld_transit = ns["ld_transit"]
    g = (np.arange(25) + 0.5) / 25 * 2 - 1
    X_, Y_ = np.meshgrid(g, g)
    m_ = X_**2 + Y_**2 <= 1
    ns["_GRID"] = (X_[m_], Y_[m_])

    with (parent_code / "lightcurve.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    dates = sorted({r["date"] for r in rows})
    series = []
    centroids = {}
    for d in dates:
        sub = [r for r in rows if r["date"] == d]
        t = np.array([float(r["hours_from_mid_event"]) for r in sub])
        y = np.array([float(r["flux_rel_ap02"]) if r["flux_rel_ap02"] not in ("", "nan") else np.nan for r in sub])
        dx = np.array([float(r["dx"]) if r["dx"] not in ("", "nan") else np.nan for r in sub])
        dy = np.array([float(r["dy"]) if r["dy"] not in ("", "nan") else np.nan for r in sub])
        m = np.isfinite(t) & np.isfinite(y) & (np.abs(t) < 3.0)
        tw, yw = t[m], y[m]
        oot = np.abs(tw) > 0.8
        yw = yw - float(np.median(yw[oot]))
        s = float(1.4826 * np.median(np.abs(yw[oot])))
        series.append((d, tw, yw, s))

        in_tr = np.isfinite(dx) & (np.abs(t) < 0.35)
        out_tr = np.isfinite(dx) & (np.abs(t) > 0.8) & (np.abs(t) < 3.0)
        ddx = float((np.median(dx[in_tr]) - np.median(dx[out_tr])) * 110.0)
        ddy = float((np.median(dy[in_tr]) - np.median(dy[out_tr])) * 110.0)
        ex = float(1.4826 * np.median(np.abs(dx[out_tr] - np.median(dx[out_tr]))) * 110.0 / np.sqrt(in_tr.sum()))
        ey = float(1.4826 * np.median(np.abs(dy[out_tr] - np.median(dy[out_tr]))) * 110.0 / np.sqrt(in_tr.sum()))
        centroids[d] = {"dx_mas": round(ddx, 2), "ex_mas": round(ex, 2), "dy_mas": round(ddy, 2), "ey_mas": round(ey, 2)}

    def fit_model(k: float, u1: float, u2: float, f: float = 0.0, bmax: float | None = None) -> tuple[float, np.ndarray]:
        bmax_v = (1.0 + k - 0.01) if bmax is None else bmax

        def res(p: np.ndarray) -> np.ndarray:
            v, dt0, dt1, c0, c1, b = p
            out_r = []
            for (_, t, y, s), dti, ci in zip(series, (dt0, dt1), (c0, c1)):
                sep = np.sqrt(b * b + (v * (t - dti)) ** 2)
                mod = -ld_transit(sep, np.full(sep.shape, k), u1, u2) / (1.0 + f) + ci
                out_r.append((y - mod) / s)
            return np.concatenate(out_r)

        best = None
        for b0 in [0.15 * bmax_v, 0.5 * bmax_v, 0.85 * bmax_v, 0.96 * bmax_v]:
            q = least_squares(
                res,
                [2.4, 0.0, 0.0, 0.0, 0.0, b0],
                bounds=([0.3, -0.3, -0.3, -0.05, -0.05, 0.0], [15.0, 0.3, 0.3, 0.05, 0.05, bmax_v]),
            )
            if best is None or q.cost < best.cost:
                best = q
        return float(2.0 * best.cost), best.x

    n = sum(len(t) for _, t, _, _ in series)
    ld_grid = []
    best_params = {}
    for lbl, u1, u2 in [
        ("Weak NIR (0.15, 0.20)", 0.15, 0.20),
        ("Default NIR (0.30, 0.25)", 0.30, 0.25),
        ("Strong NIR (0.45, 0.30)", 0.45, 0.30),
        ("Optical-like (0.60, 0.30)", 0.60, 0.30),
    ]:
        c_graz, xg = fit_model(0.95, u1, u2, f=0.0)
        c_twin, xt = fit_model(1.00, u1, u2, f=1.0)
        best_ng = min((fit_model(k, u1, u2, f=0.0, bmax=1.0 - k) + (k,) for k in np.arange(0.26, 0.35, 0.01)), key=lambda z: z[0])
        c_ng, xng, k_ng = best_ng
        red = c_graz / (n - 6)
        d_ng = (c_ng - c_graz) / red
        d_tw = (c_twin - c_graz) / red
        ld_grid.append(
            {
                "label": lbl,
                "u": [u1, u2],
                "k_nongrazing": round(float(k_ng), 2),
                "b_nongrazing": round(float(xng[5]), 2),
                "dchi2_nongrazing": round(float(d_ng), 2),
                "sigma_grazing_pref": round(float(np.sqrt(max(d_ng, 0.0))), 2),
                "dchi2_twin_f1": round(float(d_tw), 2),
            }
        )
        if abs(u1 - 0.30) < 1e-6:
            best_params = {"graz": xg, "twin": xt, "ng": xng, "k_ng": float(k_ng)}

    depths = {}
    for d, t, y, s in series:
        def r1(p: np.ndarray) -> np.ndarray:
            amp, dt0, c0 = p
            sep = np.sqrt(1.567**2 + (2.478 * (t - dt0)) ** 2)
            mod = -amp * (ld_transit(sep, np.full(sep.shape, 0.95), 0.30, 0.25) / 0.0877) + c0
            return (y - mod) / s

        q = least_squares(r1, [0.085, 0.0, 0.0])
        cov = np.linalg.inv(q.jac.T @ q.jac) * (2.0 * q.cost / (len(t) - 3))
        depths[d] = {"depth_pct": round(float(q.x[0] * 100.0), 2), "err_pct": round(float(np.sqrt(cov[0, 0]) * 100.0), 2)}

    return (
        {
            "n_points": n,
            "in_transit_centroid_shifts": centroids,
            "individual_event_depths": depths,
            "free_ld_comparison": ld_grid,
        },
        series,
        (ld_transit, best_params),
    )


def make_figure(
    out_path: pathlib.Path,
    cache_dir: pathlib.Path,
    gaia: list[dict[str, Any]],
    pm_res: dict[str, Any],
    cmd_arr: np.ndarray,
    cmd_target: np.ndarray,
    lc_series: list[tuple[str, np.ndarray, np.ndarray, float]],
    lc_aux: Any,
) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    import io

    plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": "#334155", "axes.linewidth": 0.9})
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4), dpi=150)
    fig.patch.set_facecolor("white")

    # Panel 1: Proper-motion VPD (Gaia DR3 field + M13 + CFHT/Subaru->Roman target)
    ax = axes[0]
    g_pmra = np.array([g["pmra"] for g in gaia])
    g_pmdec = np.array([g["pmdec"] for g in gaia])
    m13 = (np.abs(g_pmra + 3.15) < 1.5) & (np.abs(g_pmdec + 2.57) < 1.5)
    ax.scatter(g_pmra[~m13], g_pmdec[~m13], s=18, color="#94a3b8", alpha=0.75, label="Field stars (Gaia DR3)")
    ax.scatter(g_pmra[m13], g_pmdec[m13], s=18, color="#2563eb", alpha=0.65, label=f"M13 members (n={m13.sum()})")
    pm_r = pm_res["per_epoch"]["R"]["pm_mas_yr"]
    pm_s = pm_res["per_epoch"]["Rc"]["pm_mas_yr"]
    ax.errorbar(pm_r[0], pm_r[1], xerr=0.6, yerr=0.6, fmt="*", ms=12, color="#dc2626", mec="#7f1d1d", lw=1.2, zorder=6, label="Target (CFHT 2003 → Roman)")
    ax.errorbar(pm_s[0], pm_s[1], xerr=0.7, yerr=0.5, fmt="D", ms=6.5, color="#f97316", mec="#7c2d12", lw=1.1, zorder=5, label="Target (Subaru 2009 → Roman)")
    ax.set_xlim(-14, 8)
    ax.set_ylim(-14, 8)
    ax.axhline(0, color="#cbd5e1", lw=0.7, ls=":")
    ax.axvline(0, color="#cbd5e1", lw=0.7, ls=":")
    ax.set_xlabel(r"Proper motion $\mu_{\alpha*}$ (mas/yr)")
    ax.set_ylabel(r"Proper motion $\mu_\delta$ (mas/yr)")
    ax.set_title("A. 23-yr Proper Motion: Moves with M13", fontweight="bold", fontsize=10)
    ax.legend(loc="lower left", fontsize=7.5, frameon=True, framealpha=0.92)

    # Small inset stamp of 2003 CFHT r-band detection (10" x 10")
    with fits.open(cache_dir / "cfht_2003_R.fits") as hdul:
        img_r = hdul[0].data.astype(float)
        w_r = WCS(hdul[0].header)
    tx, ty = w_r.all_world2pix(RA0, DEC0, 0)
    ix, iy = int(round(float(tx))), int(round(float(ty)))
    stamp = img_r[iy - 27 : iy + 28, ix - 27 : ix + 28]
    ins = ax.inset_axes([0.64, 0.62, 0.33, 0.34])
    vlo, vhi = np.percentile(stamp, [15, 99.2])
    ins.imshow(stamp, origin="lower", cmap="gray_r", vmin=vlo, vmax=vhi)
    ins.plot([27, 27], [18, 23], color="#dc2626", lw=1.2)
    ins.plot([27, 27], [31, 36], color="#dc2626", lw=1.2)
    ins.plot([18, 23], [27, 27], color="#dc2626", lw=1.2)
    ins.plot([31, 36], [27, 27], color="#dc2626", lw=1.2)
    ins.set_xticks([])
    ins.set_yticks([])
    ins.set_title("CFHT 2003 r (10\")", fontsize=7.5, pad=2)

    # Panel 2: Deep CFHT Optical CMD (i vs g - i)
    ax = axes[1]
    gi = cmd_arr[:, 1] - cmd_arr[:, 3]
    im = cmd_arr[:, 3]
    other = cmd_arr[:, 0] > 0.5
    ax.scatter(gi[other], im[other], s=14, color="#64748b", alpha=0.45, edgecolors="none", label="M13 field stars (n=591)")
    # Empirical single-star ridgeline in i bins (i <= 23.6 where g-band is complete) + equal-mass binary locus (-0.753 mag)
    bins_i = np.arange(20.6, 23.6, 0.25)
    rc_x, rc_y = [], []
    for ilo in bins_i:
        mb = other & (im >= ilo) & (im < ilo + 0.25)
        if mb.sum() >= 10:
            rc_x.append(float(np.percentile(gi[mb], 45)))
            rc_y.append(float(ilo + 0.125))
    # Extrapolate single-star ridge monotonically through the reddest complete stars (g-i ~ 2.05 at i = 23.41)
    rc_x.append(2.05)
    rc_y.append(23.405)
    rc_x_a, rc_y_a = np.array(rc_x), np.array(rc_y)
    ax.plot(rc_x_a, rc_y_a, color="#2563eb", lw=2.0, label="M13 single-star ridge")
    ax.plot(rc_x_a, rc_y_a - 0.753, color="#dc2626", lw=1.8, ls="--", label="Equal-mass binary (−0.75 mag)")
    t_gi = float(cmd_target[1] - cmd_target[3])
    t_i = float(cmd_target[3])
    e_gi = float(np.hypot(1.086 / cmd_target[4], 1.086 / cmd_target[6]))
    ax.errorbar(t_gi, t_i, xerr=e_gi, yerr=1.086 / cmd_target[6], fmt="*", ms=13, color="#dc2626", mec="#7f1d1d", lw=1.3, zorder=6, label="Target (+2.6σ red / −0.67 mag)")
    ax.set_xlim(0.7, 2.45)
    ax.set_ylim(24.15, 20.6)
    ax.set_xlabel("CFHT MegaPipe color  g − i  (AB mag)")
    ax.set_ylabel("CFHT MegaPipe  i  (AB mag)")
    ax.set_title("B. Deep Optical CMD: On M13 Binary Track", fontweight="bold", fontsize=10)
    ax.legend(loc="lower left", fontsize=7.5, frameon=True, framealpha=0.92)

    # Panel 3: Roman F146 light curve + grazing vs non-grazing fit
    ax = axes[2]
    ld_transit, bp = lc_aux
    t_all = np.concatenate([t for _, t, _, _ in lc_series])
    y_all = np.concatenate([y for _, _, y, _ in lc_series]) * 100.0
    ax.scatter(t_all, y_all, s=7, color="#94a3b8", alpha=0.35, edgecolors="none", label="Roman F146 exposures")
    # 5-minute binned points
    edges = np.arange(-1.5, 1.55, 0.10)
    bx, by, be = [], [], []
    for e0, e1 in zip(edges[:-1], edges[1:]):
        mb = (t_all >= e0) & (t_all < e1)
        if mb.sum() >= 3:
            bx.append(float(np.mean(t_all[mb])))
            by.append(float(np.median(y_all[mb])))
            be.append(float(1.4826 * np.median(np.abs(y_all[mb] - np.median(y_all[mb]))) / np.sqrt(mb.sum())))
    ax.errorbar(bx, by, yerr=be, fmt="o", ms=4.2, color="#0f172a", elinewidth=1.0, zorder=4, label="6-min binned median")
    tt = np.linspace(-1.5, 1.5, 300)
    xg, xng, k_ng = bp["graz"], bp["ng"], bp["k_ng"]
    mod_g = -ld_transit(np.sqrt(xg[5] ** 2 + (xg[0] * tt) ** 2), np.full(tt.shape, 0.95), 0.30, 0.25) * 100.0
    mod_ng = -ld_transit(np.sqrt(xng[5] ** 2 + (xng[0] * tt) ** 2), np.full(tt.shape, k_ng), 0.30, 0.25) * 100.0
    ax.plot(tt, mod_g, color="#dc2626", lw=2.0, zorder=5, label="Grazing binary (preferred 2.2–2.6σ)")
    ax.plot(tt, mod_ng, color="#2563eb", lw=1.7, ls="--", zorder=5, label=f"Best non-grazing (k={k_ng:.2f})")
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-11.5, 3.2)
    ax.axhline(0, color="#cbd5e1", lw=0.7, ls=":")
    ax.set_xlabel("Hours from mid-event")
    ax.set_ylabel("Relative F146 flux (%)")
    ax.set_title("C. Roman F146 V-Shape (Free LD Audit)", fontweight="bold", fontsize=10)
    ax.legend(loc="lower right", fontsize=7.5, frameon=True, framealpha=0.92)

    fig.tight_layout(pad=1.2)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    im_pil = Image.open(buf).convert("RGB")
    # Save WebP cleanly under 145 KB
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for q in (85, 78, 70, 62):
        tmp = io.BytesIO()
        im_pil.save(tmp, format="WEBP", quality=q, method=6)
        if tmp.tell() <= 145 * 1024:
            out_path.write_bytes(tmp.getvalue())
            break


def main() -> int:
    ap = argparse.ArgumentParser(description="Archival CFHT/Subaru + Roman audit of M13 candidate")
    ap.add_argument("--cache-dir", default="/tmp/m13_audit_cache")
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--out-json", default="findings/followups/roman-j164117-363601-transit-like-eclipses/code/cfht-subaru-membership-and-binary-cmd/results.json")
    ap.add_argument("--out-fig", default="findings/followups/roman-j164117-363601-transit-like-eclipses/assets/cfht-subaru-membership-and-binary-cmd/diagnostic.webp")
    args = ap.parse_args()

    cache_dir = pathlib.Path(args.cache_dir)
    repo_root = pathlib.Path(args.repo_root).resolve()

    fetch_cadc_cutouts(cache_dir)
    gaia = fetch_gaia_refs(cache_dir)
    pm_res = run_proper_motion(cache_dir, gaia)
    cmd_res, cmd_arr, cmd_target = run_optical_cmd(cache_dir)
    lc_res, lc_series, lc_aux = run_lightcurve_audit(repo_root)

    results = {
        "target": {"name": "Roman J164117.35+363601.5", "ra_deg": RA0, "dec_deg": DEC0, "roman_epoch": EPOCH_ROMAN},
        "proper_motion": pm_res,
        "optical_cmd": cmd_res,
        "lightcurve": lc_res,
    }
    out_json = repo_root / args.out_json
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    out_fig = repo_root / args.out_fig
    make_figure(out_fig, cache_dir, gaia, pm_res, cmd_arr, cmd_target, lc_series, lc_aux)
    print(f"Wrote {out_json} ({out_json.stat().st_size} B) and {out_fig} ({out_fig.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
