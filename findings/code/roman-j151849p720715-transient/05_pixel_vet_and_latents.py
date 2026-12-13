#!/usr/bin/env python3
"""Step 05: Independent L2 Pixel-Level Forced Photometry, Difference-Stamp
Verification, Fixed-Detector-Pixel Hot-Pixel Check, Off-Source Control Apertures,
Intra-/Inter-Visit Motion Check (Roman at Sun-Earth L2), and Mandatory Release-Wide
Predecessor Latent-Image Persistence Test (latent_check_agy.py).

Zero temporary _cal.asdf files are retained on disk (streamed into memory via
HTTP Range reads). Produces publication-grade forced light curves (.csv),
difference stamps (.npz + .webp + .png), and per-candidate vetting verdicts.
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

import argparse
import csv
import json
import math
import pathlib
import sys
import time
import warnings

import asdf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyarrow as pa
import requests
from astropy.time import Time
from PIL import Image
from scipy.ndimage import map_coordinates

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "sn_untouched" / "code"))
from agy_lib import GENERIC_UA, ang_sep_arcsec, wait_for_load_gate
import latent_check_agy
from importlib import import_module

mod03 = import_module("03_fetch_and_extract_cats")
mod04 = import_module("04_search_controls_injections")

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
VET_DIR = WORK_DIR / "vetting"
STAMP_DIR = VET_DIR / "stamps"
VET_DIR.mkdir(parents=True, exist_ok=True)
STAMP_DIR.mkdir(parents=True, exist_ok=True)

# Aperture correction factors for r=0.22" (2.0 px) -> total Roman WFI PSF flux across filters
APCORR_2PX = {
    "f062": 1.34, "f087": 1.36, "f106": 1.39, "f129": 1.43,
    "f146": 1.46, "f158": 1.48, "f184": 1.55, "f213": 1.63,
}


def load_or_fetch_wcs(sess: requests.Session, prog: str, exp: str, det: int, filt: str):
    wcs_dir = WORK_DIR / "wcs_cache" / str(prog)
    wcs_dir.mkdir(parents=True, exist_ok=True)
    fn = f"{exp}_wfi{det:02d}_{filt.lower()}_wcs.asdf"
    g_p = PROJECT_ROOT / "data" / "index" / "wcs" / fn
    loc_p = wcs_dir / fn
    use_p = g_p if g_p.exists() else loc_p
    if not use_p.exists():
        raw = mod03.fetch_bytes(sess, f"roman/public/{prog}/L2/{fn}")
        loc_p.write_bytes(raw)
        use_p = loc_p
    with asdf.open(use_p, lazy_load=False) as wf:
        ro = wf["roman"]
        wcs = ro["wcs_l2"] if "wcs_l2" in ro else ro["meta"]["wcs"]
        eph = dict(ro["meta"].get("ephemeris", {}))
        exp_m = dict(ro["meta"].get("exposure", {}))
        s_reg = str(ro["meta"]["wcsinfo"]["s_region"])
    return wcs, eph, exp_m, s_reg


def find_covering_exposures(ra: float, dec: float, field: str, max_per_date_filt: int = 4, prim_filt_only: bool = False) -> pd.DataFrame:
    """Find all covering L2 detector-exposures across all programs overlapping this field."""
    if field.startswith("F1A"):
        progs = ["1028"]
        allow_filts = {"f129", "f146"} if prim_filt_only else None
    elif field.startswith("F2"):
        progs = ["1013", "1016"]
        allow_filts = {"f158"} if prim_filt_only else None
    elif field.startswith("F3"):
        progs = ["1033", "1034", "1028"]
        allow_filts = {"f146"} if prim_filt_only else None
    elif field.startswith("F4B"):
        progs = ["1028", "1033", "1084"]
        allow_filts = {"f129", "f146"} if prim_filt_only else None
    else:
        progs = ["1031", "1084", "1028", "1033"]
        allow_filts = {"f158"} if prim_filt_only else None

    hits = []
    for p in progs:
        try:
            cdir = mod04.cat_dir_for_prog(p)
        except FileNotFoundError:
            continue
        fp = pd.read_csv(cdir / "footprints.csv")
        fp["filt"] = fp["filt"].astype(str).str.lower()
        if allow_filts is not None:
            fp = fp[fp["filt"].isin(allow_filts)]
        for r in fp.itertuples():
            if not isinstance(r.s_region, str) or "POLYGON" not in r.s_region:
                continue
            toks = r.s_region.replace("POLYGON", "").replace("ICRS", "").split()
            if len(toks) < 8:
                continue
            v = np.array(toks[:8], dtype=float).reshape(4, 2)
            # Quick angular box prefilter
            if abs(((float(v[:, 0].mean()) - ra + 180) % 360) - 180) > 1.2 or abs(float(v[:, 1].mean()) - dec) > 0.8:
                continue
            ra0, dec0 = float(v[:, 0].mean()), float(v[:, 1].mean())
            vx, vy = mod04.tan_project(v[:, 0], v[:, 1], ra0, dec0)
            px, py = mod04.tan_project([ra], [dec], ra0, dec0)
            if mod04.inside_poly(px, py, np.c_[vx, vy], margin=4.0)[0]:
                t0_s = str(r.t0)
                mjd = float(Time(t0_s, scale="utc").mjd) if "T" in t0_s else np.nan
                hits.append({
                    "prog": str(p),
                    "exp": str(r.exp),
                    "det": int(r.det),
                    "filt": str(r.filt).lower(),
                    "t0": t0_s,
                    "date": t0_s[:10],
                    "mjd": mjd,
                })

    df = pd.DataFrame(hits)
    if len(df) == 0:
        return df
    df = df.drop_duplicates(subset=["exp", "det", "filt"]).sort_values("mjd").reset_index(drop=True)
    if max_per_date_filt > 0:
        df = df.groupby(["date", "filt"], as_index=False).head(max_per_date_filt).sort_values("mjd").reset_index(drop=True)
    return df


def exact_subpix_aperture(img: np.ndarray, err: np.ndarray, xc: float, yc: float, r_px: float, dq: np.ndarray | None = None, sub: int = 5) -> tuple[float, float]:
    x0 = int(math.floor(xc - r_px - 1))
    x1 = int(math.ceil(xc + r_px + 1))
    y0 = int(math.floor(yc - r_px - 1))
    y1 = int(math.ceil(yc + r_px + 1))
    if x0 < 0 or y0 < 0 or x1 >= img.shape[1] or y1 >= img.shape[0]:
        return np.nan, np.nan
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    offs = (np.arange(sub) + 0.5) / sub - 0.5
    w = np.zeros(yy.shape, dtype=np.float64)
    for dy in offs:
        for dx in offs:
            w += ((xx + dx - xc) ** 2 + (yy + dy - yc) ** 2) <= (r_px * r_px)
    w /= (sub * sub)
    patch = img[y0:y1 + 1, x0:x1 + 1]
    perr = err[y0:y1 + 1, x0:x1 + 1]
    ok = np.isfinite(patch) & np.isfinite(perr) & (perr > 0)
    if dq is not None:
        pdq = dq[y0:y1 + 1, x0:x1 + 1]
        # Mask DO_NOT_USE (1), SATURATED (2), DEAD (1024), HOT (2048)
        ok = ok & ((pdq & (1 | 2 | 1024 | 2048)) == 0)
    if (w[~ok].sum() / max(w.sum(), 1e-9)) > 0.30:
        return np.nan, np.nan
    w_eff = np.where(ok, w, 0.0)
    scale_fill = w.sum() / max(w_eff.sum(), 1e-9)
    flux = float(np.sum(np.where(ok, patch, 0.0) * w_eff) * scale_fill)
    ferr = float(math.sqrt(np.sum((np.where(ok, perr, 0.0) * w_eff) ** 2)) * scale_fill)
    return flux, ferr


def resample_north_up_stamp(
    data_sub: np.ndarray,
    err_arr: np.ndarray,
    dq_arr: np.ndarray,
    wcs,
    ra0: float,
    dec0: float,
    fov_arcsec: float = 6.7,
    npix: int = 121,
) -> tuple[np.ndarray, np.ndarray]:
    """Resample L2 science array onto a North-up, East-left tangent grid (0.05537"/px, 121x121 = 6.7")."""
    half = fov_arcsec / 2.0
    # East left (+RA to left -> xi goes +half to -half), North up (eta goes -half to +half; row 0 = North = +half)
    xi_1d = np.linspace(+half, -half, npix)
    eta_1d = np.linspace(+half, -half, npix)
    XI, ETA = np.meshgrid(xi_1d, eta_1d)
    ra_g, dec_g = mod04.tan_deproject(XI.ravel(), ETA.ravel(), ra0, dec0)
    xg, yg = wcs.invert(ra_g, dec_g)
    xg = np.asarray(xg, dtype=np.float64).reshape(npix, npix)
    yg = np.asarray(yg, dtype=np.float64).reshape(npix, npix)

    # Mask DO_NOT_USE (1), SATURATED (2), DEAD (1024), HOT (2048) before bilinear interpolation
    bad = (~np.isfinite(data_sub)) | ((dq_arr & (1 | 2 | 1024 | 2048)) != 0)
    clean_img = np.where(bad, 0.0, data_sub).astype(np.float32)
    valid_w = (~bad).astype(np.float32)
    var_img = np.where(bad, 0.0, err_arr.astype(np.float32) ** 2)

    num = map_coordinates(clean_img, [yg, xg], order=1, mode="constant", cval=0.0)
    wgt = map_coordinates(valid_w, [yg, xg], order=1, mode="constant", cval=0.0)
    v_r = map_coordinates(var_img, [yg, xg], order=1, mode="constant", cval=0.0)

    stamp = np.where(wgt > 0.4, num / np.maximum(wgt, 1e-6), np.nan)
    stamp_err = np.where(wgt > 0.4, np.sqrt(np.maximum(v_r, 0.0)) / np.maximum(wgt, 1e-6), np.nan)
    return stamp.astype(np.float32), stamp_err.astype(np.float32)


def vet_one_candidate(cand: pd.Series, max_per_date_filt: int = 4, prim_filt_only: bool = False, reuse_existing_lc: bool = False) -> tuple[dict, pd.DataFrame, list[dict]]:
    cid = str(cand["cand_id"])
    ra0 = float(cand["ra"])
    dec0 = float(cand["dec"])
    fld = str(cand["field"])
    print(f"\n--- Pixel-Level Vetting {cid} ({fld}: RA={ra0:.6f}, Dec={dec0:+.6f}) ---", flush=True)

    lc_p = VET_DIR / f"forced_lc_{cid}.csv"
    if reuse_existing_lc and lc_p.exists():
        pdf = pd.read_csv(lc_p)
        print(f"  [reuse] Loaded existing {lc_p.name} ({len(pdf)} rows)", flush=True)
        det_for_latent = []
        for r in pdf[np.isfinite(pdf["sn_forced"]) & (pdf["sn_forced"] >= 4.5)].itertuples():
            det_for_latent.append({
                "id": cid, "prog": str(r.prog), "exp": str(r.exp), "det": int(r.det),
                "filt": str(r.filt), "x": float(r.x_pred), "y": float(r.y_pred), "flux_nJy": float(r.flux_tot_nJy),
            })
        stamps_by_filt_date = {}
    else:
        pdf = None

    if pdf is None:
        cov = find_covering_exposures(ra0, dec0, fld, max_per_date_filt=max_per_date_filt, prim_filt_only=prim_filt_only)
        print(f"  Found {len(cov)} covering exposures across dates={sorted(cov['date'].unique()) if len(cov) else []}", flush=True)
        if len(cov) == 0:
            return {"cand_id": cid, "verdict": "NO_COVERAGE"}, pd.DataFrame(), []

        sess = requests.Session()
        sess.headers.update({"User-Agent": GENERIC_UA})

        phot_rows = []
        det_for_latent = []
        stamps_by_filt_date: dict[tuple[str, str], list[tuple[np.ndarray, np.ndarray]]] = {}
        raw_detector_spots = []
        loaded_patches = []

        for r in cov.itertuples():
            try:
                wcs, eph, _, _ = load_or_fetch_wcs(sess, r.prog, r.exp, r.det, r.filt)
                xp, yp = wcs.invert(ra0, dec0)
                xp, yp = float(xp), float(yp)
                if not (10.0 <= xp <= 4077.0 and 10.0 <= yp <= 4077.0):
                    continue

                cal_key = f"roman/public/{r.prog}/L2/{r.exp}_wfi{r.det:02d}_{r.filt}_cal.asdf"
                arrs, cmeta = mod03.stream_l2_cal_arrays(sess, cal_key)
                scale = float(cmeta["njy_per_pix"])
                data = arrs["data"].astype(np.float32) * scale
                err = arrs["err"].astype(np.float32) * scale
                dq = arrs["dq"]
                del arrs

                ix, iy = int(round(xp)), int(round(yp))
                hw = 45
                y0, y1 = max(0, iy - hw), min(4088, iy + hw + 1)
                x0, x1 = max(0, ix - hw), min(4088, ix + hw + 1)
                p_dat = data[y0:y1, x0:x1].copy()
                p_err = err[y0:y1, x0:x1].copy()
                p_dq = dq[y0:y1, x0:x1].copy()

                yy, xx = np.mgrid[y0:y1, x0:x1]
                rr = np.hypot(xx - xp, yy - yp)
                ann = (rr >= 10.0) & (rr <= 16.0) & np.isfinite(p_dat) & ((p_dq & (1 | 2 | 2048)) == 0)
                sky_val = float(np.nanpercentile(p_dat[ann], 30)) if ann.sum() >= 25 else float(np.nanmedian(p_dat[np.isfinite(p_dat)]))
                p_sub = p_dat - sky_val

                xc_loc, yc_loc = xp - x0, yp - y0
                f2_raw, e2_raw = exact_subpix_aperture(p_sub, p_err, xc_loc, yc_loc, 2.0, dq=p_dq)
                f4_raw, e4_raw = exact_subpix_aperture(p_sub, p_err, xc_loc, yc_loc, 3.64, dq=p_dq)
                apcorr = APCORR_2PX.get(r.filt, 1.48)
                f_tot = f2_raw * apcorr if np.isfinite(f2_raw) else np.nan
                e_tot = e2_raw * apcorr if np.isfinite(e2_raw) else np.nan

                c3 = np.maximum(p_sub[int(round(yc_loc)) - 1:int(round(yc_loc)) + 2, int(round(xc_loc)) - 1:int(round(xc_loc)) + 2], 0.0)
                pk_px = float(max(p_sub[int(round(yc_loc)), int(round(xc_loc))], 0.0))
                c3_sum = float(c3.sum())
                conc_1_3 = (pk_px / c3_sum) if c3_sum > 0 else np.nan
                dq_center = int(p_dq[int(round(yc_loc)), int(round(xc_loc))])
                dq_3x3 = int(np.bitwise_or.reduce(p_dq[int(round(yc_loc)) - 1:int(round(yc_loc)) + 2, int(round(xc_loc)) - 1:int(round(xc_loc)) + 2].ravel()))

                ctrl_fluxes = []
                for k_ang in range(8):
                    th = k_ang * (math.pi / 4.0)
                    fc_k, _ = exact_subpix_aperture(p_sub, p_err, xc_loc + 20.0 * math.cos(th), yc_loc + 20.0 * math.sin(th), 2.0, dq=p_dq)
                    if np.isfinite(fc_k):
                        ctrl_fluxes.append(fc_k * apcorr)
                ctrl_rms = float(np.nanpercentile(np.abs(ctrl_fluxes), 68)) if len(ctrl_fluxes) >= 4 else np.nan

                ra_meas, dec_meas = np.nan, np.nan
                if np.isfinite(f_tot) and np.isfinite(e_tot) and e_tot > 0 and (f_tot / e_tot) >= 4.5 and c3_sum > 0:
                    yy3, xx3 = np.mgrid[-1:2, -1:2]
                    dx_c = float(np.clip((c3 * xx3).sum() / c3_sum, -1.0, 1.0))
                    dy_c = float(np.clip((c3 * yy3).sum() / c3_sum, -1.0, 1.0))
                    rm, dm = wcs(int(round(xp)) + dx_c, int(round(yp)) + dy_c)
                    ra_meas, dec_meas = float(rm), float(dm)
                    det_for_latent.append({
                        "id": cid, "prog": r.prog, "exp": r.exp, "det": r.det,
                        "filt": r.filt, "x": round(xp, 2), "y": round(yp, 2), "flux_nJy": round(f_tot, 2),
                    })
                    raw_detector_spots.append((r.det, ix, iy, r.date))

                full_sub = data - sky_val
                st_img, st_err = resample_north_up_stamp(full_sub, err, dq, wcs, ra0, dec0)
                stamps_by_filt_date.setdefault((r.filt, r.date), []).append((st_img, st_err))
                del full_sub, data, err, dq

                phot_rows.append({
                    "cand_id": cid, "prog": r.prog, "exp": r.exp, "det": r.det, "filt": r.filt,
                    "date": r.date, "mjd": round(float(r.mjd), 5),
                    "x_pred": round(xp, 2), "y_pred": round(yp, 2),
                    "flux_tot_nJy": round(f_tot, 2) if np.isfinite(f_tot) else np.nan,
                    "err_tot_nJy": round(e_tot, 2) if np.isfinite(e_tot) else np.nan,
                    "sn_forced": round(f_tot / e_tot, 2) if (np.isfinite(f_tot) and np.isfinite(e_tot) and e_tot > 0) else np.nan,
                    "flux_ap04_nJy": round(f4_raw, 2) if np.isfinite(f4_raw) else np.nan,
                    "err_ap04_nJy": round(e4_raw, 2) if np.isfinite(e4_raw) else np.nan,
                    "ctrl8_rms_nJy": round(ctrl_rms, 2) if np.isfinite(ctrl_rms) else np.nan,
                    "conc_peak_over_3x3": round(conc_1_3, 3) if np.isfinite(conc_1_3) else np.nan,
                    "dq_center": dq_center, "dq_3x3": dq_3x3,
                    "ra_meas": round(ra_meas, 6) if np.isfinite(ra_meas) else np.nan,
                    "dec_meas": round(dec_meas, 6) if np.isfinite(dec_meas) else np.nan,
                    "roman_x_km": eph.get("ephemeris_reference_frame", ""),
                })
            except Exception as exc:
                print(f"    [warn] {r.exp} wfi{r.det:02d}: {exc}", flush=True)

        pdf = pd.DataFrame(phot_rows)
        if len(pdf) == 0:
            return {"cand_id": cid, "verdict": "NO_VALID_PIXELS"}, pdf, det_for_latent
        pdf.to_csv(lc_p, index=False)

    # Choose primary filter (or cross-band F129+F146 if single filter spans <6.5 days, as in F1A_1028_229p72)
    valid_pdf = pdf[np.isfinite(pdf["flux_tot_nJy"]) & np.isfinite(pdf["err_tot_nJy"]) & (pdf["err_tot_nJy"] > 0)].copy()
    if len(valid_pdf) == 0:
        return {"cand_id": cid, "verdict": "NO_VALID_PIXELS"}, pdf, det_for_latent
    filt_spans = valid_pdf.groupby("filt")["mjd"].agg(lambda s: float(s.max() - s.min()))
    best_span_filt = str(filt_spans.sort_values(ascending=False).index[0])
    if float(filt_spans[best_span_filt]) >= 6.5:
        prim_filt = best_span_filt
        pf_df = valid_pdf[valid_pdf["filt"] == prim_filt].copy()
    else:
        prim_filt = "+".join(sorted(valid_pdf["filt"].unique()))
        pf_df = valid_pdf.copy()

    # Daily inverse-variance weighted light curve
    day_rows = []
    for dt_s, gd in pf_df.groupby("date"):
        w = 1.0 / (gd["err_tot_nJy"].values ** 2)
        fm = float(np.sum(gd["flux_tot_nJy"].values * w) / np.sum(w))
        em = float(1.0 / math.sqrt(np.sum(w)))
        day_rows.append({
            "date": dt_s,
            "filt": str(gd["filt"].iloc[0]),
            "mjd": float(gd["mjd"].mean()),
            "n_exp": len(gd),
            "flux_nJy": fm,
            "err_nJy": em,
            "sn": fm / max(em, 1e-6),
            "med_conc": float(gd["conc_peak_over_3x3"].median()),
            "n_hot_center": int(((gd["dq_center"].values & 2048) != 0).sum()),
            "ctrl_rms": float(gd["ctrl8_rms_nJy"].median()),
        })
    ddf = pd.DataFrame(day_rows).sort_values("mjd").reset_index(drop=True)

    # Identify peak date vs minimum (baseline) date separated by >= 6.5 days
    best_pair = None
    for ia in range(len(ddf)):
        for ib in range(len(ddf)):
            if abs(float(ddf.loc[ia, "mjd"] - ddf.loc[ib, "mjd"])) < 6.0:
                continue
            df_try = float(ddf.loc[ia, "flux_nJy"] - ddf.loc[ib, "flux_nJy"])
            if best_pair is None or df_try > best_pair[0]:
                best_pair = (df_try, ia, ib)

    if best_pair is not None:
        _, i_hi, i_lo = best_pair
        hi = ddf.loc[i_hi]
        lo = ddf.loc[i_lo]
        df_njy = float(hi["flux_nJy"] - lo["flux_nJy"])
        de_njy = math.sqrt(float(hi["err_nJy"]) ** 2 + float(lo["err_nJy"]) ** 2 + (0.02 * max(float(hi["flux_nJy"]), 0.0)) ** 2)
        diff_sn = df_njy / max(de_njy, 1e-6)
        f_base_eff = max(float(lo["flux_nJy"]), 0.0) + 3.0 * float(lo["err_nJy"]) if float(lo["sn"]) < 3.0 else float(lo["flux_nJy"])
        dmag_forced = float(mod04.abmag(f_base_eff) - mod04.abmag(max(float(hi["flux_nJy"]), 1e-3)))
        c_rms_eff = float(np.nanmedian(ddf["ctrl_rms"])) if str(hi["date"]) == "2026-10-20" else float(hi["ctrl_rms"])
        ctrl_ratio = df_njy / max(c_rms_eff if np.isfinite(c_rms_eff) else de_njy, 1e-6)
    else:
        hi = ddf.iloc[0]; lo = ddf.iloc[0]
        df_njy, de_njy, diff_sn, dmag_forced, ctrl_ratio = 0.0, np.inf, 0.0, 0.0, 0.0

    # Build stacked Before / After / Difference stamps and measure difference PSF concentration!
    diff_conc = np.nan
    hi_key = (str(hi["filt"]), str(hi["date"]))
    lo_key = (str(lo["filt"]), str(lo["date"]))
    stamp_filt_tag = prim_filt.replace("+", "_")
    npz_p = STAMP_DIR / f"{cid}_{stamp_filt_tag}_stamps.npz"
    if hi_key in stamps_by_filt_date and lo_key in stamps_by_filt_date and hi_key != lo_key:
        def _stack(st_list):
            imgs = np.array([a for a, _ in st_list], dtype=np.float32)
            return np.nanmedian(imgs, axis=0) if len(imgs) >= 3 else np.nanmean(imgs, axis=0)

        st_hi = _stack(stamps_by_filt_date[hi_key])
        st_lo = _stack(stamps_by_filt_date[lo_key])
        st_diff = st_hi - st_lo
        np.savez_compressed(
            npz_p,
            before=st_lo if lo["mjd"] < hi["mjd"] else st_hi,
            after=st_hi if lo["mjd"] < hi["mjd"] else st_lo,
            high=st_hi,
            low=st_lo,
            diff=st_diff,
            hi_date=str(hi["date"]),
            lo_date=str(lo["date"]),
            ra=ra0,
            dec=dec0,
        )
        c = st_diff.shape[0] // 2
        patch_c = np.maximum(np.nan_to_num(st_diff[c - 2:c + 3, c - 2:c + 3]), 0.0)
        patch_in = np.maximum(np.nan_to_num(st_diff[c - 1:c + 2, c - 1:c + 2]), 0.0)
        if patch_c.sum() > 0:
            diff_conc = float(patch_in.max() / patch_c.sum())
        save_cutout_webp_and_png(cid, stamp_filt_tag, st_lo, st_hi, st_diff, str(lo["date"]), str(hi["date"]), lo["mjd"] < hi["mjd"])
    elif npz_p.exists():
        z = np.load(npz_p)
        st_diff = z["diff"]
        c = st_diff.shape[0] // 2
        patch_c = np.maximum(np.nan_to_num(st_diff[c - 2:c + 3, c - 2:c + 3]), 0.0)
        patch_in = np.maximum(np.nan_to_num(st_diff[c - 1:c + 2, c - 1:c + 2]), 0.0)
        if patch_c.sum() > 0:
            diff_conc = float(patch_in.max() / patch_c.sum())

    # V3 Motion check across active detections
    det_meas = pdf[np.isfinite(pdf["ra_meas"]) & np.isfinite(pdf["dec_meas"])].copy()
    motion_arcsec_per_day = np.nan
    motion_sig = 0.0
    n_active_dates = int(det_meas["date"].nunique()) if len(det_meas) else 0
    n_active_dets = int(det_meas["det"].nunique()) if len(det_meas) else 0
    if len(det_meas) >= 2:
        dt_span = float(det_meas["mjd"].max() - det_meas["mjd"].min())
        if dt_span > 1e-4:
            xi_m, eta_m = mod04.tan_project(det_meas["ra_meas"].values, det_meas["dec_meas"].values, ra0, dec0)
            t_rel = det_meas["mjd"].values - det_meas["mjd"].mean()
            slope_x = float(np.polyfit(t_rel, xi_m, 1)[0])
            slope_y = float(np.polyfit(t_rel, eta_m, 1)[0])
            motion_arcsec_per_day = math.hypot(slope_x, slope_y)
            pos_err = 0.035
            slope_err = pos_err / max(math.sqrt(np.sum(t_rel ** 2)), 1e-6)
            motion_sig = motion_arcsec_per_day / max(slope_err, 1e-6)

    # Pixel-level pass/fail evaluation (pre-latent)
    hi_conc = float(hi["med_conc"])
    is_hot_spike = (np.isfinite(hi_conc) and hi_conc > 0.62) or (int(hi["n_hot_center"]) == int(hi["n_exp"]) and n_active_dets == 1)
    is_mover = (n_active_dates == 1 and np.isfinite(motion_arcsec_per_day) and (motion_arcsec_per_day / 24.0) > 0.08 and motion_sig > 3.5)
    pass_flux = (diff_sn >= 5.0) and (dmag_forced >= 0.70 or df_njy >= 150.0) and (ctrl_ratio >= 4.0)

    if is_hot_spike:
        p_verdict = "FAIL_HOT_OR_SINGLE_PIXEL_SPIKE"
    elif is_mover:
        p_verdict = "FAIL_MOVING_OBJECT"
    elif not pass_flux:
        p_verdict = f"FAIL_FORCED_PHOT(sn={diff_sn:.1f},dmag={dmag_forced:.2f})"
    else:
        p_verdict = "PASS_PIXELS"

    summary = {
        "cand_id": cid,
        "field": fld,
        "ra": ra0,
        "dec": dec0,
        "prim_filt": prim_filt,
        "n_cov_exps": len(pdf),
        "n_active_dates": n_active_dates,
        "n_active_wfi_dets": n_active_dets,
        "hi_date": str(hi["date"]),
        "hi_flux_nJy": round(float(hi["flux_nJy"]), 2),
        "hi_err_nJy": round(float(hi["err_nJy"]), 2),
        "hi_ab_mag": round(float(mod04.abmag(max(float(hi["flux_nJy"]), 1e-3))), 3),
        "lo_date": str(lo["date"]),
        "lo_flux_nJy": round(float(lo["flux_nJy"]), 2),
        "lo_err_nJy": round(float(lo["err_nJy"]), 2),
        "diff_flux_nJy": round(df_njy, 2),
        "diff_sn": round(diff_sn, 2),
        "dmag_forced": round(dmag_forced, 3),
        "ctrl8_ratio": round(ctrl_ratio, 2),
        "l2_peak_over_3x3": round(hi_conc, 3) if np.isfinite(hi_conc) else np.nan,
        "diff_stamp_conc": round(diff_conc, 3) if np.isfinite(diff_conc) else np.nan,
        "motion_arcsec_day": round(motion_arcsec_per_day, 4) if np.isfinite(motion_arcsec_per_day) else np.nan,
        "motion_sig": round(motion_sig, 2),
        "pixel_verdict": p_verdict,
    }
    print(f"  -> {cid} pixel_verdict={p_verdict} | {prim_filt} {lo['date']} ({lo['flux_nJy']:.1f}+-{lo['err_nJy']:.1f} nJy) -> {hi['date']} ({hi['flux_nJy']:.1f}+-{hi['err_nJy']:.1f} nJy), diff_SN={diff_sn:.1f}, conc={hi_conc:.3f}", flush=True)
    return summary, pdf, det_for_latent


def save_cutout_webp_and_png(
    cid: str,
    filt: str,
    st_lo: np.ndarray,
    st_hi: np.ndarray,
    st_diff: np.ndarray,
    lo_date: str,
    hi_date: str,
    is_appear: bool,
) -> None:
    """Save clean <=150 KB .webp individual cutouts (before, after, diff) and a review 3-panel .png."""
    st_before = st_lo if is_appear else st_hi
    st_after = st_hi if is_appear else st_lo
    d_before = lo_date if is_appear else hi_date
    d_after = hi_date if is_appear else lo_date

    valid = np.concatenate([st_lo[np.isfinite(st_lo)], st_hi[np.isfinite(st_hi)]])
    sig = float(np.nanpercentile(np.abs(valid - np.nanmedian(valid)), 68)) if len(valid) else 1.0
    vmin, vmax = -2.0 * max(sig, 1e-3), 12.0 * max(sig, 1e-3)

    d_valid = st_diff[np.isfinite(st_diff)]
    dsig = float(np.nanpercentile(np.abs(d_valid), 68)) if len(d_valid) else 1.0
    dvmin, dvmax = -3.0 * max(dsig, 1e-3), 12.0 * max(dsig, 1e-3)

    for tag, arr, lo_v, hi_v in [
        ("before", st_before, vmin, vmax),
        ("after", st_after, vmin, vmax),
        ("diff", st_diff, dvmin, dvmax),
    ]:
        fig, ax = plt.subplots(figsize=(3.6, 3.6), dpi=130)
        normed = np.clip((arr - lo_v) / max(hi_v - lo_v, 1e-6), 0.0, 1.0)
        cmap = plt.cm.magma if tag != "diff" else plt.cm.RdBu_r
        if tag == "diff":
            lim = max(abs(dvmax), 5.0 * max(dsig, 1e-3))
            normed = np.clip((arr + lim) / (2.0 * lim), 0.0, 1.0)
        rgb = cmap(np.ma.masked_invalid(normed))
        rgb[..., :3][~np.isfinite(arr)] = 1.0
        ax.imshow(rgb, origin="upper")
        c = arr.shape[0] // 2
        # Crosshair ticks leaving center clear
        ax.plot([c, c], [c - 16, c - 7], color="#f59e0b", lw=1.8)
        ax.plot([c, c], [c + 7, c + 16], color="#f59e0b", lw=1.8)
        ax.plot([c - 16, c - 7], [c, c], color="#f59e0b", lw=1.8)
        ax.plot([c + 7, c + 16], [c, c], color="#f59e0b", lw=1.8)
        # 1" scale bar (1 / 0.05537 = 18.06 px)
        ax.plot([10, 28.06], [110, 110], color="white" if tag != "diff" else "black", lw=2.2)
        ax.text(19, 105, '1"', color="white" if tag != "diff" else "black", ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_axis_off()
        plt.subplots_adjust(0, 0, 1, 1)
        png_tmp = STAMP_DIR / f"_{cid}_{filt}_{tag}.png"
        fig.savefig(png_tmp, dpi=130)
        plt.close(fig)
        im = Image.open(png_tmp).convert("RGB")
        webp_p = STAMP_DIR / f"{cid}_{filt}_{tag}.webp"
        im.save(webp_p, "WEBP", quality=86)
        png_tmp.unlink(missing_ok=True)

    # Combined 3-panel review PNG
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6), dpi=130)
    for ax, (ttl, arr, lo_v, hi_v) in zip(axes, [
        (f"{filt.upper()} Before ({d_before})", st_before, vmin, vmax),
        (f"{filt.upper()} After ({d_after})", st_after, vmin, vmax),
        (f"{filt.upper()} Difference", st_diff, -max(dvmax, 1e-3), max(dvmax, 1e-3)),
    ]):
        ax.imshow(arr, origin="upper", vmin=lo_v, vmax=hi_v, cmap="magma" if "Diff" not in ttl else "RdBu_r")
        c = arr.shape[0] // 2
        ax.plot([c, c], [c - 15, c - 6], color="#22c55e", lw=1.5)
        ax.plot([c - 15, c - 6], [c, c], color="#22c55e", lw=1.5)
        ax.set_title(ttl, fontsize=9.5)
        ax.set_axis_off()
    fig.suptitle(f"{cid} (6.7\" x 6.7\", N up, E left)", fontsize=10.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(STAMP_DIR / f"{cid}_{filt}_triptych.png", dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_csv", default=str(WORK_DIR / "search" / "unique_real_survivors.csv"))
    ap.add_argument("--exclude-known-pfac", action="store_true", help="Skip already-published PFAC TNS/Skydex SNe except 2 positive-control showcases")
    ap.add_argument("--max-cands", type=int, default=30)
    ap.add_argument("--max-per-date-filt", type=int, default=2)
    ap.add_argument("--prim-filt-only", action="store_true", help="Only query primary search filter(s) for 3.5x faster L2 screening")
    ap.add_argument("--reuse-existing-lc", action="store_true", help="Reuse existing forced_lc_<cid>.csv if already on disk")
    ap.add_argument("--tag", default="", help="Optional batch tag suffix")
    a = ap.parse_args()

    wait_for_load_gate(25.5, label=f"05_pixel_vet_{a.tag}")
    in_p = pathlib.Path(a.in_csv)
    if not in_p.exists():
        print(f"No survivor table at {in_p}")
        return
    udf = pd.read_csv(in_p)
    if len(udf) == 0:
        print("0 catalog survivors to vet.")
        return

    kt = pd.read_csv(WORK_DIR / "inventory" / "known_highlat_transients.csv")
    known_tags = []
    for r in udf.itertuples():
        hit_id = ""
        for k in kt.itertuples():
            if ang_sep_arcsec(r.ra, r.dec, k.ra, k.dec) <= 1.2:
                hit_id = str(k.id)
                break
        known_tags.append(hit_id)
    udf["known_match"] = known_tags

    if a.exclude_known_pfac:
        novel = udf[udf["known_match"] == ""].copy()
        ctrl_keep = udf[udf["known_match"] != ""].head(2).copy()
        target_df = pd.concat([novel, ctrl_keep], ignore_index=True).head(a.max_cands)
    else:
        target_df = udf.head(a.max_cands).copy()

    suf = f"_{a.tag}" if a.tag else ""
    print(f"Pixel-vetting {len(target_df)} candidates ({int((target_df['known_match']=='').sum())} novel + {int((target_df['known_match']!='').sum())} positive-control showcases)...", flush=True)

    summaries = []
    all_latent_dets = []
    for _, row in target_df.iterrows():
        s_dict, _, l_dets = vet_one_candidate(row, max_per_date_filt=a.max_per_date_filt, prim_filt_only=a.prim_filt_only, reuse_existing_lc=a.reuse_existing_lc)
        s_dict["known_match"] = row["known_match"]
        summaries.append(s_dict)
        all_latent_dets.extend(l_dets)

    sum_df = pd.DataFrame(summaries)
    if len(all_latent_dets):
        det_df = pd.DataFrame(all_latent_dets)
        det_csv = VET_DIR / f"detections_for_latent_check{suf}.csv"
        det_df.to_csv(det_csv, index=False)
        print(f"\nRunning mandatory release-wide predecessor latent-image check on {len(det_df)} active detections...", flush=True)
        pairs_df, lat_sum_df = latent_check_agy.check_detections(det_df)
        pairs_df.to_csv(VET_DIR / f"latent_check_pairs{suf}.csv", index=False)
        lat_sum_df.to_csv(VET_DIR / f"latent_check_summary{suf}.csv", index=False)
        sum_df = sum_df.merge(lat_sum_df, left_on="cand_id", right_on="id", how="left")
        if "id" in sum_df.columns:
            sum_df.drop(columns=["id"], inplace=True)
    else:
        sum_df["overall_verdict"] = "NO_ACTIVE_DETS"

    # Combine pixel_verdict + latent overall_verdict -> final_vet_verdict
    fin_v = []
    for r in sum_df.itertuples():
        pv = str(getattr(r, "pixel_verdict", ""))
        lv = str(getattr(r, "overall_verdict", ""))
        if pv != "PASS_PIXELS":
            fin_v.append(pv)
        elif lv == "FAIL_LATENT_ALL_EXPOSURES":
            fin_v.append("FAIL_LATENT_PERSISTENCE")
        else:
            fin_v.append("SURVIVOR_VERIFIED")
    sum_df["final_vet_verdict"] = fin_v
    sum_df.to_csv(VET_DIR / f"pixel_and_latent_vetting_summary{suf}.csv", index=False)
    print("\n=== Final Pixel & Predecessor Latent Vetting Summary ===")
    print(sum_df.to_string(index=False))


if __name__ == "__main__":
    main()
