#!/usr/bin/env python3
"""04_psf_convolved_pixel_check.py: Direct pixel-level verification & PSF-matched forward-model
subtraction (C7) comparing Roman L3 0.055"/px stamps (converted from MJy/sr to physical nJy/arcsec^2)
against archival Legacy Survey DR10 FITS science + Tractor residual cutouts (0.262"/px, 3630.78 nJy/nmgy)
and Pan-STARRS1 stack FITS cutouts (for Dec > -30 deg).

Two-phase exact execution:
  Phase 4A: Download calibrated 65x65 Legacy DR10 science + Tractor residual FITS cutouts for ALL
            Track-O Stage-2 survivors (plus 1023 2-attitude-dithered Track-O supplement and bright/varying
            Track-IR candidates), rejecting pre-existing >=3-sigma archival residual knots and candidates
            below 5-sigma counterfactual archival detectability.
  Phase 4B: For every Phase-4A survivor, download the covering Roman L3 _coadd.asdf (immediately unlinked
            after slicing the 17"x17" stamp!), convolve Roman (galaxy + source) to the exact measured
            archival Legacy PSF FWHM, resample onto the Legacy WCS pixel grid, and measure exact forced-PSF
            difference significance S/N_diff >= 5.0!
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import io
import json
import math
import pathlib
import sys
import threading
import time
import asdf
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import requests
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates

pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
STAMP_DIR = WORK_DIR / "stamps_npz"
STAMP_DIR.mkdir(parents=True, exist_ok=True)
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}

NJY_PER_ARCSEC2_FROM_MJY_SR = 1.0e15 / (206264.806247 ** 2)
NJY_FROM_NMGY = 3630.7805477
LEGACY_PIX_AS = 0.262
ROMAN_PIX_AS = 0.055
ROMAN_FWHM_AS = {"f062": 0.11, "f087": 0.12, "f106": 0.13, "f129": 0.14, "f146": 0.15, "f158": 0.16, "f184": 0.18, "f213": 0.20}
_tls = threading.local()
_leg_lock = threading.Lock()
_last_leg = [0.0]


def get_sess() -> requests.Session:
    if not hasattr(_tls, "sess"):
        s = requests.Session()
        s.headers.update(UA)
        _tls.sess = s
    return _tls.sess


def tan_xy(ra: np.ndarray | float, dec: np.ndarray | float, ra0: float, dec0: float):
    a, d = np.radians(ra), np.radians(dec)
    a0, d0 = math.radians(ra0), math.radians(dec0)
    c = math.sin(d0) * np.sin(d) + math.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.degrees(np.cos(d) * np.sin(a - a0) / c)
    eta = np.degrees((math.cos(d0) * np.sin(d) - math.sin(d0) * np.cos(d) * np.cos(a - a0)) / c)
    return xi, eta


def extract_roman_l3_stamp(l3_key: str, sc_meta: dict, ra_c: float, dec_c: float, half_as: float = 8.5) -> dict | None:
    """Download L3 _coadd.asdf into temporary file, slice 17"x17" stamp around (ra_c, dec_c), and immediately unlink!"""
    tmp_p = WORK_DIR / f"_tmp_{os.getpid()}_{threading.get_ident()}_{pathlib.Path(l3_key).name}"
    try:
        with get_sess().get(BUCKET + l3_key, stream=True, timeout=120) as r:
            if r.status_code != 200:
                return None
            with open(tmp_p, "wb") as fh:
                for chunk in r.iter_content(chunk_size=1024 * 512):
                    if chunk:
                        fh.write(chunk)

        npix = int(round(2.0 * half_as / ROMAN_PIX_AS)) | 1
        half_i = npix // 2
        grid_1d = (np.arange(npix) - half_i) * ROMAN_PIX_AS
        d_east_as, d_north_as = np.meshgrid(-grid_1d, grid_1d)
        cos_d = max(0.1, math.cos(math.radians(dec_c)))
        ra_grid = (ra_c + (d_east_as / 3600.0) / cos_d) % 360.0
        dec_grid = np.clip(dec_c + (d_north_as / 3600.0), -89.99, 89.99)

        sc_deg = sc_meta["scale"]
        xi_g, eta_g = tan_xy(ra_grid, dec_grid, sc_meta["ra0"], sc_meta["dec0"])
        px_g = (sc_meta["x0_proj"] - xi_g / sc_deg) if sc_meta["par_x"] == -1 else (sc_meta["x0_proj"] + xi_g / sc_deg)
        py_g = sc_meta["y0_proj"] + eta_g / sc_deg

        x_lo = max(0, int(np.floor(px_g.min())) - 3)
        x_hi = min(sc_meta["nx"], int(np.ceil(px_g.max())) + 4)
        y_lo = max(0, int(np.floor(py_g.min())) - 3)
        y_hi = min(sc_meta["ny"], int(np.ceil(py_g.max())) + 4)
        if x_hi - x_lo < 20 or y_hi - y_lo < 20:
            return None

        with asdf.open(tmp_p) as af:
            sub_data = np.asarray(af["roman"]["data"][y_lo:y_hi, x_lo:x_hi], dtype=np.float64)
            sub_err = np.asarray(af["roman"]["err"][y_lo:y_hi, x_lo:x_hi], dtype=np.float64)

        bad = ~np.isfinite(sub_data)
        sub_clean = np.where(bad, 0.0, sub_data)
        err_clean = np.where(~np.isfinite(sub_err) | (sub_err <= 0), np.nanmedian(sub_err[sub_err > 0]) if np.any(sub_err > 0) else 1.0, sub_err)

        coords = np.array([py_g - y_lo, px_g - x_lo])
        stamp_mjy = map_coordinates(sub_clean, coords, order=1, mode="nearest")
        stamp_err_mjy = map_coordinates(err_clean, coords, order=1, mode="nearest")
        stamp_bad = map_coordinates(bad.astype(float), coords, order=0, mode="constant", cval=1.0) > 0.5

        sb_njy_as2 = stamp_mjy * NJY_PER_ARCSEC2_FROM_MJY_SR
        sb_err_as2 = stamp_err_mjy * NJY_PER_ARCSEC2_FROM_MJY_SR
        sb_njy_as2[stamp_bad] = np.nan
        if float(np.mean(np.isfinite(sb_njy_as2))) < 0.65:
            return None
        return {
            "sb_njy_as2": sb_njy_as2.astype(np.float32),
            "sb_err_as2": sb_err_as2.astype(np.float32),
            "ra_grid": ra_grid.astype(np.float64),
            "dec_grid": dec_grid.astype(np.float64),
            "pix_as": ROMAN_PIX_AS,
        }
    finally:
        if tmp_p.exists():
            tmp_p.unlink(missing_ok=True)


def find_and_extract_covering_l3_stamp(cand_scs: list[dict], want_f: str, ra_c: float, dec_c: float, half_as: float = 8.5) -> dict | None:
    cos_d = max(0.1, math.cos(math.radians(dec_c)))
    for rec in cand_scs:
        entries = rec["l4_by_filter"].get(want_f, [])
        for pr_i, vis_i, l4_k in reversed(entries):
            try:
                r = get_sess().get(BUCKET + l4_k, timeout=30)
                if r.status_code != 200:
                    continue
                df_c = pq.read_table(io.BytesIO(r.content), columns=["ra", "dec"], use_threads=False).to_pandas()
                if len(df_c) == 0:
                    continue
                d_as = np.hypot((df_c["ra"].to_numpy(float) - ra_c) * cos_d, df_c["dec"].to_numpy(float) - dec_c) * 3600.0
                if np.min(d_as) > 35.0:
                    continue
            except Exception:
                continue
            l3_k = l4_k.replace("/L4/", "/L3/").replace("_cat.parquet", "_coadd.asdf")
            st = extract_roman_l3_stamp(l3_k, rec, ra_c, dec_c, half_as=half_as)
            if st is not None:
                return st
    return None


def fetch_legacy_cutouts(ra_c: float, dec_c: float, npix: int = 65) -> dict | None:
    out = {}
    for tag, layer in (("sci", "ls-dr10"), ("resid", "ls-dr10-resid")):
        raw = None
        for attempt in range(3):
            with _leg_lock:
                dt = 0.12 - (time.time() - _last_leg[0])
                if dt > 0:
                    time.sleep(dt)
                _last_leg[0] = time.time()
            try:
                r = get_sess().get(
                    "https://www.legacysurvey.org/viewer/fits-cutout",
                    params={"ra": ra_c, "dec": dec_c, "size": npix, "layer": layer, "pixscale": LEGACY_PIX_AS},
                    timeout=45,
                )
                if r.status_code == 200 and r.content[:6] == b"SIMPLE":
                    raw = r.content
                    break
            except Exception:
                pass
            time.sleep(0.8 * (attempt + 1))
        if raw is None:
            return None
        with fits.open(io.BytesIO(raw)) as h:
            hdr = h[0].header
            cube = np.asarray(h[0].data, dtype=np.float64)
            bands = [hdr.get(f"BAND{i}") for i in range(cube.shape[0])]
            w = WCS(hdr).celestial
            out[tag] = {b: cube[i] for i, b in enumerate(bands) if b}
            out["wcs"] = w
            out["shape"] = cube.shape[1:]
    return out


def fetch_ps1_cutout(ra_c: float, dec_c: float, filt: str = "r", size_px: int = 68) -> np.ndarray | None:
    if dec_c < -30.0:
        return None
    try:
        r = get_sess().get(
            "https://ps1images.stsci.edu/cgi-bin/ps1filenames.py",
            params={"ra": ra_c, "dec": dec_c, "filters": filt, "type": "stack"},
            timeout=30,
        )
        lines = [ln.split() for ln in r.text.strip().splitlines() if ln.strip()]
        if len(lines) < 2:
            return None
        fn = dict(zip(lines[0], lines[1])).get("filename")
        if not fn:
            return None
        r2 = get_sess().get(
            "https://ps1images.stsci.edu/cgi-bin/fitscut.cgi",
            params={"ra": ra_c, "dec": dec_c, "size": size_px, "format": "fits", "red": fn},
            timeout=45,
        )
        if r2.status_code == 200 and r2.content[:6] == b"SIMPLE":
            with fits.open(io.BytesIO(r2.content)) as h:
                return np.asarray(h[0].data, dtype=np.float32)
    except Exception:
        pass
    return None


def archival_resid_prescreen(ra_c: float, dec_c: float, leg_cut: dict, leg_band: str, fwhm_leg_as: float, cand_flux_njy: float) -> dict:
    """Measure forced-PSF archival science & residual flux at (ra_c, dec_c) directly from Legacy FITS cutouts."""
    ny_l, nx_l = leg_cut["shape"]
    yy_l, xx_l = np.mgrid[0:ny_l, 0:nx_l]
    sc_leg = leg_cut["wcs"].pixel_to_world(xx_l, yy_l)
    cos_d = max(0.1, math.cos(math.radians(dec_c)))
    dra_as = ((sc_leg.ra.deg - ra_c + 180.0) % 360.0 - 180.0) * cos_d * 3600.0
    ddec_as = (sc_leg.dec.deg - dec_c) * 3600.0
    r_as = np.hypot(dra_as, ddec_as)

    fwhm_leg = max(float(fwhm_leg_as) if np.isfinite(fwhm_leg_as) and fwhm_leg_as > 0.5 else 1.25, 0.7)
    sig_as = fwhm_leg / 2.35482
    psf = np.exp(-0.5 * (r_as / sig_as) ** 2)
    psf /= np.sum(psf)
    denom = float(np.sum(psf ** 2))

    sci_njy = np.asarray(leg_cut["sci"][leg_band], dtype=np.float64) * NJY_FROM_NMGY
    res_njy = np.asarray(leg_cut["resid"][leg_band], dtype=np.float64) * NJY_FROM_NMGY
    sky_m = (r_as >= 5.5) & (r_as <= 8.2)
    if np.sum(sky_m) >= 20:
        sci_njy = sci_njy - np.nanmedian(sci_njy[sky_m])

    forced_sci = float(np.sum(sci_njy * psf) / denom)
    forced_res = float(np.sum(res_njy * psf) / denom)
    ring = res_njy[(r_as >= 2.2) & (r_as <= 7.8)]
    mad_pix = float(np.median(np.abs(ring - np.median(ring)))) * 1.4826 if len(ring) >= 20 else 100.0
    sig_res = max(mad_pix / math.sqrt(denom), 1.0)
    return {
        "forced_arch_sci_njy": round(forced_sci, 1),
        "forced_arch_res_njy": round(forced_res, 1),
        "sigma_arch_res_njy": round(sig_res, 1),
        "arch_res_snr": round(forced_res / sig_res, 2),
        "counterfactual_hii_snr": round(cand_flux_njy / sig_res, 2),
    }


def psf_match_and_subtract(
    rom_stamp: dict,
    leg_cut: dict,
    rom_filt: str,
    leg_band: str,
    fwhm_leg_as: float,
    cand_flux_njy: float,
    host_offset_as: float,
) -> dict:
    sb_rom = np.asarray(rom_stamp["sb_njy_as2"], dtype=np.float64)
    med_fill = float(np.nanmedian(sb_rom)) if np.any(np.isfinite(sb_rom)) else 0.0
    sb_clean = np.where(np.isfinite(sb_rom), sb_rom, med_fill)

    fwhm_rom = ROMAN_FWHM_AS.get(rom_filt, 0.14)
    fwhm_leg = max(float(fwhm_leg_as) if np.isfinite(fwhm_leg_as) and fwhm_leg_as > 0.5 else 1.25, fwhm_rom + 0.2)
    fwhm_kern_as = math.sqrt(max(fwhm_leg ** 2 - fwhm_rom ** 2, 0.05))
    sigma_rom_px = (fwhm_kern_as / 2.35482) / ROMAN_PIX_AS
    sb_conv = gaussian_filter(sb_clean, sigma=sigma_rom_px, mode="nearest")

    ny_l, nx_l = leg_cut["shape"]
    yy_l, xx_l = np.mgrid[0:ny_l, 0:nx_l]
    sc_leg = leg_cut["wcs"].pixel_to_world(xx_l, yy_l)
    ra_l = sc_leg.ra.deg
    dec_l = sc_leg.dec.deg

    ny_r, nx_r = sb_conv.shape
    half_r = ny_r // 2
    ra_c = float(rom_stamp["ra_grid"][half_r, half_r])
    dec_c = float(rom_stamp["dec_grid"][half_r, half_r])
    cos_d = max(0.1, math.cos(math.radians(dec_c)))
    dra_as = ((ra_l - ra_c + 180.0) % 360.0 - 180.0) * cos_d * 3600.0
    ddec_as = (dec_l - dec_c) * 3600.0

    col_r = half_r - dra_as / ROMAN_PIX_AS
    row_r = half_r + ddec_as / ROMAN_PIX_AS
    sb_rom_on_leg = map_coordinates(sb_conv, np.array([row_r, col_r]), order=1, mode="nearest")

    rom_njy_px = sb_rom_on_leg * (LEGACY_PIX_AS ** 2)
    leg_sci_njy_px = np.asarray(leg_cut["sci"][leg_band], dtype=np.float64) * NJY_FROM_NMGY
    leg_res_njy_px = np.asarray(leg_cut["resid"][leg_band], dtype=np.float64) * NJY_FROM_NMGY

    r_from_cand = np.hypot(dra_as, ddec_as)
    sky_mask = (r_from_cand >= 5.5) & (r_from_cand <= 8.0)
    if np.sum(sky_mask) >= 20:
        rom_njy_px = rom_njy_px - np.nanmedian(rom_njy_px[sky_mask])
        leg_sci_njy_px = leg_sci_njy_px - np.nanmedian(leg_sci_njy_px[sky_mask])

    diff_njy_px = rom_njy_px - leg_sci_njy_px

    sig_leg_as = fwhm_leg / 2.35482
    psf_tpl = np.exp(-0.5 * (r_from_cand / sig_leg_as) ** 2)
    psf_tpl /= np.sum(psf_tpl)
    denom = float(np.sum(psf_tpl ** 2))
    forced_diff_flux_njy = float(np.sum(diff_njy_px * psf_tpl) / denom)
    forced_resid_arch_njy = float(np.sum(leg_res_njy_px * psf_tpl) / denom)

    ring_pts = []
    for ang_deg in np.linspace(0, 345, 24):
        for rad_test in (max(2.4, min(host_offset_as, 5.5)), 4.5, 6.5):
            da = rad_test * math.sin(math.radians(ang_deg))
            dd = rad_test * math.cos(math.radians(ang_deg))
            rr = np.hypot(dra_as - da, ddec_as - dd)
            if np.min(rr) > 0.4:
                continue
            p_off = np.exp(-0.5 * (rr / sig_leg_as) ** 2)
            p_off /= np.sum(p_off)
            ring_pts.append(float(np.sum(diff_njy_px * p_off) / np.sum(p_off ** 2)))

    if len(ring_pts) >= 10:
        mad_diff = float(np.median(np.abs(np.array(ring_pts) - np.median(ring_pts)))) * 1.4826
    else:
        pix_rms = float(np.nanstd(diff_njy_px[sky_mask])) if np.any(sky_mask) else 100.0
        mad_diff = pix_rms / math.sqrt(denom)

    res_ring = leg_res_njy_px[(r_from_cand >= 2.2) & (r_from_cand <= 7.5)]
    pix_mad_res = float(np.median(np.abs(res_ring - np.median(res_ring)))) * 1.4826 if len(res_ring) >= 20 else 100.0
    sigma_arch_resid_njy = max(pix_mad_res / math.sqrt(denom), 1.0)
    sigma_diff_njy = max(mad_diff, sigma_arch_resid_njy, 1.0)

    snr_diff = forced_diff_flux_njy / sigma_diff_njy
    snr_counterfactual_hii = cand_flux_njy / sigma_arch_resid_njy

    return {
        "rom_filt": rom_filt,
        "leg_band": leg_band,
        "fwhm_leg_as": round(fwhm_leg, 3),
        "forced_diff_flux_njy": round(forced_diff_flux_njy, 1),
        "sigma_diff_njy": round(sigma_diff_njy, 1),
        "snr_psf_diff": round(snr_diff, 2),
        "archival_resid_forced_njy": round(forced_resid_arch_njy, 1),
        "sigma_arch_resid_njy": round(sigma_arch_resid_njy, 1),
        "counterfactual_hii_snr_in_legacy": round(snr_counterfactual_hii, 2),
        "rom_njy_on_leg": rom_njy_px.astype(np.float32),
        "leg_sci_njy": leg_sci_njy_px.astype(np.float32),
        "leg_res_njy": leg_res_njy_px.astype(np.float32),
        "diff_njy": diff_njy_px.astype(np.float32),
    }


def main():
    wait_for_load_gate(25.5, label="04_psf_convolved_pixel_check")
    t0 = time.time()
    s2 = pd.read_parquet(WORK_DIR / "stage2_survivors_post_dither_latent.parquet")
    s2["dither_tier"] = "PRIMARY_GE3_PIXPOS"

    # Also check the 1023 2-attitude-dithered (2,500-px step, 16+16 exposures) Track-O supplement!
    s2_all = pd.read_parquet(WORK_DIR / "stage2_all_checked.parquet")
    sc_records = json.loads((WORK_DIR / "skycells_multiband.json").read_text())
    sc_map = {r["skycell"]: r for r in sc_records}

    supp_1023 = s2_all[
        (s2_all["sample_role"] == "REAL")
        & (s2_all["field"].isin(["F4_1023_CVn", "F5_1023_Boo"]))
        & (s2_all["pass_Track_O"])
        & (s2_all["n_exp_snr5"] >= 6)
    ].copy()
    if len(supp_1023):
        keep_2att = []
        v_cache = {}
        for _, r in supp_1023.iterrows():
            rec = sc_map.get(str(r["skycell"]))
            if not rec:
                keep_2att.append(False)
                continue
            fl = "f158" if "f158" in rec["l4_by_filter"] else sorted(rec["l4_by_filter"])[0]
            elist = sorted(rec["l4_by_filter"][fl])
            ok_earlier = False
            for _, _, k in elist[:-1]:
                if k not in v_cache:
                    resp = get_sess().get(BUCKET + k, timeout=30)
                    v_cache[k] = pq.read_table(io.BytesIO(resp.content), columns=["ra", "dec", "psf_flux", "psf_flux_err"], use_threads=False).to_pandas() if resp.status_code == 200 else pd.DataFrame()
                dfc = v_cache[k]
                if len(dfc):
                    d = np.hypot((dfc["ra"] - r["ra"]) * math.cos(math.radians(r["dec"])), dfc["dec"] - r["dec"]) * 3600.0
                    if np.any((d <= 0.35) & (dfc["psf_flux"] / dfc["psf_flux_err"] >= 5.0)):
                        ok_earlier = True
                        break
            keep_2att.append(ok_earlier)
        supp_1023 = supp_1023[keep_2att].copy()
        supp_1023["dither_tier"] = "SUPP_1023_2ATTITUDE_2500PX"
        print(f"Included {len(supp_1023)} Program-1023 Track-O candidates confirmed across both 2,500-px dithered attitudes!", flush=True)

    # Focus Phase 4A archival FITS cutout screen on ALL Track-O candidates + bright Track-IR candidates (F158/F184/F213 <= 21.2 AB, where unWISE/PS1-y/VHS/Legacy-z constrain static red galaxies, or F8_Her multi-epoch!)
    s2_comb = pd.concat([s2, supp_1023], ignore_index=True)
    min_nir = s2_comb[["mag_f129", "mag_f146", "mag_f158", "mag_f184", "mag_f213"]].min(axis=1)
    test_mask = s2_comb["pass_Track_O"] | (min_nir <= 21.2) | (s2_comb["field"].isin(["F1_1060_Fornax", "F2_1009_South"]))
    pool_c7 = s2_comb[test_mask].copy().reset_index(drop=True)
    print(f"Phase 4A: Screening {len(pool_c7)} candidates (Track O={int(pool_c7['pass_Track_O'].sum())}, bright/South Track IR-only={int((~pool_c7['pass_Track_O']).sum())}) on calibrated Legacy DR10 FITS science + residual cutouts...", flush=True)

    hosts_a = pd.read_parquet(WORK_DIR / "hosts_tierA.parquet")
    host_psf_r = dict(zip(hosts_a["ls_uid"].astype(str), hosts_a["psfsize_r"].astype(float)))
    host_psf_z = dict(zip(hosts_a["ls_uid"].astype(str), hosts_a["psfsize_z"].astype(float)))

    def _run_4a(idx_row: tuple[int, pd.Series]):
        idx_i, r = idx_row
        ra_c, dec_c = float(r["ra"]), float(r["dec"])
        hid = str(r["host_id"])
        leg_cut = fetch_legacy_cutouts(ra_c, dec_c, npix=65)
        if leg_cut is None:
            return idx_i, None, None
        if np.isfinite(r["mag_f062"]) and "r" in leg_cut["sci"]:
            rf, lb, fw, flx = "f062", "r", host_psf_r.get(hid, 1.25), float(r["flux_f062"])
        elif np.isfinite(r["mag_f087"]) and "z" in leg_cut["sci"]:
            rf, lb, fw, flx = "f087", "z", host_psf_z.get(hid, 1.20), float(r["flux_f087"])
        elif np.isfinite(r["mag_f106"]) and "z" in leg_cut["sci"]:
            rf, lb, fw, flx = "f106", "z", host_psf_z.get(hid, 1.20), float(r["flux_f106"])
        else:
            lb = "z" if "z" in leg_cut["sci"] else sorted(leg_cut["sci"].keys())[-1]
            rf, fw, flx = "NIR_only", host_psf_z.get(hid, 1.20), float(np.nanmax([r.get(f"flux_{b}", 0) for b in ("f129", "f146", "f158", "f184", "f213")]))
        pre = archival_resid_prescreen(ra_c, dec_c, leg_cut, lb, fw, flx)
        pre["rf"] = rf
        pre["lb"] = lb
        pre["fw"] = fw
        pre["flx"] = flx
        return idx_i, leg_cut, pre

    leg_cuts_cache: dict[int, dict] = {}
    pre_results: dict[int, dict] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for done_n, (idx_i, lcut, pre) in enumerate(ex.map(_run_4a, list(pool_c7.iterrows())), 1):
            if lcut is not None and pre is not None:
                leg_cuts_cache[idx_i] = lcut
                pre_results[idx_i] = pre
            if done_n % 60 == 0 or done_n == len(pool_c7):
                print(f"  Phase 4A cutouts: {done_n}/{len(pool_c7)} ({time.time()-t0:.1f}s)...", flush=True)

    # Identify candidates advancing to Phase 4B (full Roman L3 _coadd.asdf 2D PSF-matching convolution!):
    # Must NOT have a pre-existing >=3.0-sigma unmodeled knot in Legacy ls-dr10-resid,
    # AND for Track O must have counterfactual_hii_snr >= 5.0 AND (if inner <1.2" of host core, cand_flux_njy >= 0.35 * forced_arch_sci_njy so tiny 5% bulge deblend splinters aren't chased across 100 ASDFs; wait: test ALL r >= 0.8" plus inner < 0.8" where cand_flux_njy >= 0.25 * forced_arch_sci_njy!)
    adv_indices = []
    phase4a_rows = []
    for idx_i, r in pool_c7.iterrows():
        d = r.to_dict()
        pre = pre_results.get(idx_i)
        if pre is None:
            d["p4a_status"] = "CUTOUT_FETCH_FAIL"
            phase4a_rows.append(d)
            continue
        d.update({f"p4a_{k}": v for k, v in pre.items()})
        has_preexisting_knot = (pre["arch_res_snr"] >= 3.0) or (pre["forced_arch_res_njy"] >= 0.35 * pre["flx"] and pre["arch_res_snr"] >= 2.2)
        if has_preexisting_knot:
            d["p4a_status"] = "REJECT_PREEXISTING_ARCHIVAL_KNOT"
        elif pre["rf"] != "NIR_only":
            if pre["counterfactual_hii_snr"] < 5.0:
                d["p4a_status"] = "REJECT_BELOW_5SIG_ARCHIVAL_DEPTH"
            elif float(r["host_sep_as"]) < 0.85 and pre["flx"] < 0.35 * max(pre["forced_arch_sci_njy"], 1.0):
                d["p4a_status"] = "REJECT_STATIC_INNER_BULGE_DEBLEND"
            else:
                d["p4a_status"] = "ADVANCE_TO_4B_ROMAN_PSF_CONV"
                adv_indices.append(idx_i)
        else:
            # NIR-only candidate: check if optical z archival residual already shows >=2.2 sigma source, else advance bright ones (min_nir <= 20.8 or F1_1060_Fornax)!
            m_nir_best = min(float(r.get(f"mag_{b}", 99.0)) for b in ("f129", "f146", "f158", "f184", "f213") if np.isfinite(r.get(f"mag_{b}", np.nan)))
            if pre["arch_res_snr"] >= 2.2:
                d["p4a_status"] = "REJECT_ARCHIVAL_Z_EXCESS"
            elif m_nir_best <= 20.8 or str(r["field"]) == "F1_1060_Fornax":
                d["p4a_status"] = "ADVANCE_TO_4B_NIR_STAMP"
                adv_indices.append(idx_i)
            else:
                d["p4a_status"] = "FAINT_NIR_ONLY_NO_DEEP_ARCHIVAL_JHK"
        phase4a_rows.append(d)

    df_4a = pd.DataFrame(phase4a_rows)
    df_4a.to_parquet(WORK_DIR / "stage3_phase4a_prescreen.parquet", index=False)
    print("\nPhase 4A Pre-screen breakdown:")
    print(df_4a["p4a_status"].value_counts().to_string(), flush=True)
    print(f"\nAdvancing {len(adv_indices)} candidates to Phase 4B (full 2D Roman L3 ASDF stamp extraction & PSF-matching convolution)...", flush=True)

    out_rows = []
    for rank_i, idx_i in enumerate(adv_indices, 1):
        r = pool_c7.iloc[idx_i]
        pre = pre_results[idx_i]
        leg_cut = leg_cuts_cache[idx_i]
        cid = str(r["cand_id"])
        ra_c, dec_c = float(r["ra"]), float(r["dec"])
        sc_name = str(r["skycell"])

        cand_scs = [rec for rec in sc_records if rec["field"] == r["field"]
                    and rec["ra_min"] - 0.002 <= ra_c <= rec["ra_max"] + 0.002
                    and rec["dec_min"] - 0.002 <= dec_c <= rec["dec_max"] + 0.002]
        if sc_name in sc_map and sc_map[sc_name] not in cand_scs:
            cand_scs.insert(0, sc_map[sc_name])

        row_d = df_4a.iloc[idx_i].to_dict()
        rf = pre["rf"]
        stamps_by_filt = {}

        if rf != "NIR_only":
            st_opt = find_and_extract_covering_l3_stamp(cand_scs, rf, ra_c, dec_c, half_as=8.5)
            if st_opt is None and rf != "f087" and np.isfinite(r["mag_f087"]) and "z" in leg_cut["sci"]:
                rf = "f087"
                pre["lb"] = "z"
                st_opt = find_and_extract_covering_l3_stamp(cand_scs, "f087", ra_c, dec_c, half_as=8.5)

            if st_opt is not None:
                stamps_by_filt[rf] = st_opt
                res = psf_match_and_subtract(st_opt, leg_cut, rf, pre["lb"], pre["fw"], pre["flx"], float(r["host_sep_as"]))
                row_d["c7_rom_filt"] = res["rom_filt"]
                row_d["c7_leg_band"] = res["leg_band"]
                row_d["c7_fwhm_leg_as"] = res["fwhm_leg_as"]
                row_d["c7_forced_diff_njy"] = res["forced_diff_flux_njy"]
                row_d["c7_sigma_diff_njy"] = res["sigma_diff_njy"]
                row_d["c7_snr_psf_diff"] = res["snr_psf_diff"]
                row_d["c7_arch_resid_njy"] = res["archival_resid_forced_njy"]
                row_d["c7_counterfactual_hii_snr"] = res["counterfactual_hii_snr_in_legacy"]
                # Require BOTH forced-PSF difference >= 5.0 sigma AND that difference flux recovers at least 45% of Roman point-source flux
                # (if forced_diff_flux_njy << cand_flux_njy, the light was ALREADY present in archival Legacy galaxy pixels!)
                flux_new_frac = res["forced_diff_flux_njy"] / max(pre["flx"], 1.0)
                row_d["c7_new_flux_frac"] = round(flux_new_frac, 3)
                pass_c7 = (
                    (res["snr_psf_diff"] >= 5.0)
                    & (res["counterfactual_hii_snr_in_legacy"] >= 5.0)
                    & (flux_new_frac >= 0.45)
                    & ((res["archival_resid_forced_njy"] / max(res["sigma_arch_resid_njy"], 1.0)) < 3.0)
                )
                row_d["pass_C7_pixel"] = bool(pass_c7)
                if pass_c7:
                    # Fetch 1 NIR stamp too for multi-band cutout panel!
                    for nf in ("f158", "f146", "f129", "f213"):
                        st_n = find_and_extract_covering_l3_stamp(cand_scs, nf, ra_c, dec_c, half_as=8.5)
                        if st_n is not None:
                            stamps_by_filt[nf] = st_n
                            break
                    ps1_r = fetch_ps1_cutout(ra_c, dec_c, filt="r", size_px=68)
                    save_dict = {f"roman_{k}": v["sb_njy_as2"] for k, v in stamps_by_filt.items()}
                    save_dict["rom_conv_on_leg"] = res["rom_njy_on_leg"]
                    save_dict["leg_sci"] = res["leg_sci_njy"]
                    save_dict["leg_resid"] = res["leg_res_njy"]
                    save_dict["psf_matched_diff"] = res["diff_njy"]
                    if ps1_r is not None:
                        save_dict["ps1_r"] = ps1_r
                    np.savez_compressed(STAMP_DIR / f"{cid}_stamps.npz", **save_dict)
            else:
                row_d["pass_C7_pixel"] = False
                row_d["c7_snr_psf_diff"] = np.nan
                row_d["c7_new_flux_frac"] = np.nan
        else:
            # NIR-only stamp check
            st_n = None
            nf_used = ""
            for nf in ("f158", "f146", "f184", "f129", "f213"):
                st_n = find_and_extract_covering_l3_stamp(cand_scs, nf, ra_c, dec_c, half_as=8.5)
                if st_n is not None:
                    nf_used = nf
                    stamps_by_filt[nf] = st_n
                    break
            row_d["c7_rom_filt"] = nf_used or "NIR_only"
            row_d["c7_leg_band"] = pre["lb"]
            row_d["c7_fwhm_leg_as"] = pre["fw"]
            row_d["c7_forced_diff_njy"] = np.nan
            row_d["c7_sigma_diff_njy"] = np.nan
            row_d["c7_arch_resid_njy"] = pre["forced_arch_res_njy"]
            row_d["c7_counterfactual_hii_snr"] = np.nan
            row_d["c7_new_flux_frac"] = np.nan
            if st_n is not None:
                sb_n = st_n["sb_njy_as2"]
                c_i = sb_n.shape[0] // 2
                peak = float(np.nanmean(sb_n[c_i-1:c_i+2, c_i-1:c_i+2]))
                ann = float(np.nanmedian(sb_n[c_i-15:c_i+16, c_i-15:c_i+16]))
                ann_rms = float(np.nanstd(sb_n[c_i-20:c_i+21, c_i-20:c_i+21]))
                snr_n = (peak - ann) / max(ann_rms, 1.0)
                row_d["c7_snr_psf_diff"] = round(snr_n, 2)
                row_d["pass_C7_pixel"] = bool(snr_n >= 6.0)
                if row_d["pass_C7_pixel"]:
                    st_o = find_and_extract_covering_l3_stamp(cand_scs, "f062", ra_c, dec_c, half_as=8.5)
                    if st_o is not None:
                        stamps_by_filt["f062"] = st_o
                    save_dict = {f"roman_{k}": v["sb_njy_as2"] for k, v in stamps_by_filt.items()}
                    save_dict["leg_sci"] = (np.asarray(leg_cut["sci"][pre["lb"]], dtype=np.float32) * NJY_FROM_NMGY)
                    save_dict["leg_resid"] = (np.asarray(leg_cut["resid"][pre["lb"]], dtype=np.float32) * NJY_FROM_NMGY)
                    np.savez_compressed(STAMP_DIR / f"{cid}_stamps.npz", **save_dict)
            else:
                row_d["c7_snr_psf_diff"] = np.nan
                row_d["pass_C7_pixel"] = False

        out_rows.append(row_d)
        print(
            f"  [{rank_i}/{len(adv_indices)}] {cid} ({r['field']}, r_host={r['host_sep_as']:.2f}\", {row_d.get('c7_rom_filt')}): "
            f"SNR_diff={row_d.get('c7_snr_psf_diff')}, new_frac={row_d.get('c7_new_flux_frac')}, "
            f"HII_SNR_Leg={row_d.get('c7_counterfactual_hii_snr')} -> pass_C7={row_d.get('pass_C7_pixel')}",
            flush=True,
        )

    df_all_c7 = pd.DataFrame(out_rows)
    df_all_c7.to_parquet(WORK_DIR / "stage3_all_c7_checked.parquet", index=False)
    df_fin = df_all_c7[df_all_c7["pass_C7_pixel"].astype(bool)].reset_index(drop=True) if len(df_all_c7) else pd.DataFrame()
    df_fin.to_parquet(WORK_DIR / "final_survivors_c7.parquet", index=False)
    print(f"\nC7 Pixel Verification Complete in {time.time()-t0:.1f}s: {len(df_fin)} / {len(df_all_c7)} Phase-4B candidates pass C7!", flush=True)


if __name__ == "__main__":
    main()
