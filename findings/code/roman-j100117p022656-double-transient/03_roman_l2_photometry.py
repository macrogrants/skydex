#!/usr/bin/env python3
"""Roman WFI L2 Pixel-Level Forced Photometry, Displaced Sky Controls (±30"),
Empirical PSF Synthetic Injections, and North-Up `.webp` Cutout Generator.

Strict compliance:
- Single-threaded numeric env set BEFORE numpy/scipy imports.
- Zero 207 MB `_cal.asdf` files stored on disk (direct HTTP range reads via `read_cal_arrays`).
- All outputs strictly inside `./agy/hop_rubin_roman/work/`.
- Validates blind positive controls (PR 544, PR 551, AT 2026akgk) through the exact same code.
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
import json
import math
import pathlib
import sys
import time
from typing import Any

import numpy as np
import pandas as pd
from scipy.ndimage import map_coordinates
from PIL import Image

PROJECT_ROOT = pathlib.Path(".")
WORK_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "work"
CODE_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "code"
sys.path.insert(0, str(CODE_DIR))

from roman_wfi_lib import (
    BADBITS,
    PIX_SCALE,
    fetch_l4_catalog,
    find_roman_coverage,
    read_cal_arrays,
    sky2pix_and_jac,
)

HALF = 60  # 121x121 px (~13.3"x13.3") stamp
R2 = 0.20 / PIX_SCALE  # 1.818 px
R4 = 0.40 / PIX_SCALE  # 3.636 px

_YY_ANN, _XX_ANN = np.mgrid[-18:19, -18:19]
_ANN_MASK = (np.hypot(_XX_ANN, _YY_ANN) >= 9.0) & (np.hypot(_XX_ANN, _YY_ANN) <= 18.0)


def ap_weights(x: float, y: float, r: float, shape: tuple[int, int]) -> np.ndarray:
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]
    sub = (np.arange(5) + 0.5) / 5.0 - 0.5
    w = np.zeros(shape, dtype=float)
    for dy in sub:
        for dx in sub:
            w += ((xs + dx - x) ** 2 + (ys + dy - y) ** 2) <= (r * r)
    return w / 25.0


def annulus_bkg(img: np.ndarray, x: float, y: float) -> float:
    x0, y0 = int(round(x)), int(round(y))
    if y0 - 18 < 0 or y0 + 19 > img.shape[0] or x0 - 18 < 0 or x0 + 19 > img.shape[1]:
        return np.nan
    v = img[y0 - 18:y0 + 19, x0 - 18:x0 + 19][_ANN_MASK]
    v = v[np.isfinite(v)]
    for _ in range(3):
        if len(v) < 10:
            break
        m = np.median(v)
        s = 1.4826 * np.median(np.abs(v - m))
        v = v[np.abs(v - m) < 3.0 * s + 1e-12]
    return float(np.median(v)) if len(v) else np.nan


def ap_sum(img: np.ndarray, x: float, y: float, r: float) -> tuple[float, np.ndarray, tuple[int, int, int, int]]:
    x0, y0 = int(round(x)), int(round(y))
    k = int(math.ceil(r)) + 1
    ya, yb = y0 - k, y0 + k + 1
    xa, xb = x0 - k, x0 + k + 1
    st = img[ya:yb, xa:xb]
    w = ap_weights(x - xa, y - ya, r, st.shape)
    return float((st * w).sum()), w, (ya, yb, xa, xb)


def measure_stamp(data_njy: np.ndarray, dq: np.ndarray, x_loc: float, y_loc: float) -> dict[str, Any] | None:
    """Measure calibrated 0.2" and 0.4" aperture fluxes, empirical sky zero-level, MAD noise,
    DQ flags, and local centroid on a stamp in nJy/pixel units."""
    img = data_njy.astype(float)
    bad = ((dq & BADBITS) > 0) | ~np.isfinite(img)
    good = img[~bad]
    if good.size < 200:
        return None
    med = float(np.median(good))
    imf = np.where(bad, med, img)
    bkg = annulus_bkg(imf, x_loc, y_loc)
    out: dict[str, Any] = {"bkg": bkg, "xc": x_loc, "yc": y_loc}

    ny, nx = img.shape
    for nm, r in (("ap02", R2), ("ap04", R4)):
        s, w, (ya, yb, xa, xb) = ap_sum(imf, x_loc, y_loc, r)
        out[f"f_{nm}"] = s - bkg * float(w.sum())
        out[f"nbad_{nm}"] = int(bad[ya:yb, xa:xb][w > 0].sum())
        out[f"dqor_{nm}"] = int(np.bitwise_or.reduce(dq[ya:yb, xa:xb][w > 0]))
        out[f"jump_{nm}"] = int(((dq[ya:yb, xa:xb][w > 0] & 4) > 0).sum())
        yy_, xx_ = np.mgrid[ya:yb, xa:xb]
        out[f"ncore_{nm}"] = int((bad[ya:yb, xa:xb] & (np.hypot(xx_ - x_loc, yy_ - y_loc) < 1.3)).sum())

        # Blank-sky grid empirical noise & zero-level bias
        vals = []
        for py in np.arange(20.0, ny - 19.0, 5.0):
            for px in np.arange(20.0, nx - 19.0, 5.0):
                if math.hypot(px - x_loc, py - y_loc) < 10.0:
                    continue
                s2, w2, (y2a, y2b, x2a, x2b) = ap_sum(imf, px, py, r)
                if bad[y2a:y2b, x2a:x2b][w2 > 0].any():
                    continue
                b2 = annulus_bkg(imf, px, py)
                if np.isfinite(b2):
                    vals.append(s2 - b2 * float(w2.sum()))
        v = np.asarray(vals, float)
        v = v[np.isfinite(v)]
        for _ in range(4):
            if len(v) < 8:
                break
            m = np.median(v)
            mad = 1.4826 * np.median(np.abs(v - m))
            v = v[np.abs(v - m) < 3.0 * mad + 1e-12]
        out[f"e_{nm}"] = float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) >= 8 else np.nan
        out[f"sky_{nm}"] = float(np.median(v)) if len(v) >= 8 else 0.0
        out[f"nsky_{nm}"] = int(len(v))

    # Centroid within 2.5 px
    x0, y0 = int(round(x_loc)), int(round(y_loc))
    st = imf[y0 - 3:y0 + 4, x0 - 3:x0 + 4] - bkg
    yy, xx = np.mgrid[y0 - 3:y0 + 4, x0 - 3:x0 + 4]
    m = (np.hypot(xx - x_loc, yy - y_loc) <= 2.5) & (st > 0)
    if m.sum() >= 3 and st[m].sum() > 0:
        out["cdx"] = float((st[m] * (xx[m] - x_loc)).sum() / st[m].sum())
        out["cdy"] = float((st[m] * (yy[m] - y_loc)).sum() / st[m].sum())
    else:
        out["cdx"] = np.nan
        out["cdy"] = np.nan
    return out


def calibrate_aperture_correction(
    data_njy: np.ndarray, dq: np.ndarray, prog: str, name: str
) -> tuple[float, float, int, np.ndarray | None]:
    """Measure per-exposure median stellar aperture corrections (apc02, apc04) and build
    a normalized 21x21 empirical PSF template from clean L4 stars on this detector-exposure."""
    cat = fetch_l4_catalog(prog, name)
    if cat is None or not len(cat):
        return np.nan, np.nan, 0, None
    xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
    yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
    if "psf_flux" not in cat.columns or xc not in cat.columns:
        return np.nan, np.nan, 0, None

    s = cat.copy()
    s = s[
        (s["psf_flux"].astype(float) > 3000.0)
        & (s["psf_flux"].astype(float) < 3e6)
        & (s[xc].astype(float) > 40) & (s[xc].astype(float) < 4048)
        & (s[yc].astype(float) > 40) & (s[yc].astype(float) < 4048)
    ]
    if "sharpness" in s.columns:
        sh = s["sharpness"].astype(float)
        s = s[(sh > 0.35) & (sh < 1.15)]
    if "psf_flags" in s.columns:
        s = s[s["psf_flags"].astype(int) == 0]
    if "is_extended" in s.columns:
        s = s[~s["is_extended"].astype(bool)]
    if not len(s):
        return np.nan, np.nan, 0, None

    # Take up to 40 brightest clean stars
    s = s.sort_values("psf_flux", ascending=False).head(40)
    ny, nx = data_njy.shape
    bad_full = ((dq & BADBITS) > 0) | ~np.isfinite(data_njy)
    r2_list, r4_list, psf_stamps = [], [], []
    for r in s.itertuples():
        xs, ys = float(getattr(r, xc)), float(getattr(r, yc))
        pf = float(r.psf_flux)
        ix, iy = int(round(xs)), int(round(ys))
        if ix < 25 or ix >= nx - 25 or iy < 25 or iy >= ny - 25:
            continue
        sub_im = data_njy[iy - 20:iy + 21, ix - 20:ix + 21].astype(float)
        sub_dq = dq[iy - 20:iy + 21, ix - 20:ix + 21]
        sub_bad = bad_full[iy - 20:iy + 21, ix - 20:ix + 21]
        lx, ly = 20.0 + (xs - ix), 20.0 + (ys - iy)
        bkg = annulus_bkg(np.where(sub_bad, np.nanmedian(sub_im[~sub_bad]) if (~sub_bad).any() else 0.0, sub_im), lx, ly)
        if not np.isfinite(bkg):
            continue
        s2, w2, (ya, yb, xa, xb) = ap_sum(sub_im, lx, ly, R2)
        if sub_bad[ya:yb, xa:xb][w2 > 0].any():
            continue
        s4, w4, (ya4, yb4, xa4, xb4) = ap_sum(sub_im, lx, ly, R4)
        if sub_bad[ya4:yb4, xa4:xb4][w4 > 0].any():
            continue
        f2 = s2 - bkg * float(w2.sum())
        f4 = s4 - bkg * float(w4.sum())
        if f2 > 500.0 and f4 > 500.0:
            r2_list.append(pf / f2)
            r4_list.append(pf / f4)
            # Build 21x21 sub-pixel-centered empirical PSF normalized to unit total PSF flux
            yy, xx = np.mgrid[-10:11, -10:11]
            st21 = map_coordinates(sub_im - bkg, [ly + yy, lx + xx], order=1, mode="nearest")
            psf_stamps.append(st21 / pf)

    if len(r2_list) < 3:
        return np.nan, np.nan, len(r2_list), None
    apc02 = float(np.median(r2_list))
    apc04 = float(np.median(r4_list))
    psf_med = np.median(np.stack(psf_stamps, axis=0), axis=0) if len(psf_stamps) >= 3 else None
    return apc02, apc04, len(r2_list), psf_med


def run_synthetic_injections(
    cutout_data: np.ndarray,
    cutout_dq: np.ndarray,
    psf21: np.ndarray,
    apc02: float,
    filt: str,
    exptime: float,
    rng: np.random.Generator,
    mags: tuple[float, ...] = (21.5, 22.5, 23.0, 23.5, 24.0, 24.5, 25.0, 25.5, 26.0, 26.5),
    n_trials: int = 25,
) -> list[dict[str, Any]]:
    """Inject empirical PSF point sources into real blank-sky positions of a Roman L2 stamp
    and measure recovery rate and photometric bias through the exact forced-photometry function."""
    rows = []
    ny, nx = cutout_data.shape
    bad = ((cutout_dq & BADBITS) > 0) | ~np.isfinite(cutout_data)
    # Candidate blank-sky injection positions safely inside stamp
    cand_pts = []
    for py in range(25, ny - 25, 10):
        for px in range(25, nx - 25, 10):
            if math.hypot(px - HALF, py - HALF) < 12.0:
                continue
            if bad[py - 5:py + 6, px - 5:px + 6].any():
                continue
            cand_pts.append((float(px), float(py)))
    if not cand_pts:
        return rows
    # Compute empirical blank-sky zero-level & noise ONCE on the clean cutout!
    base_m = measure_stamp(cutout_data, cutout_dq, float(HALF), float(HALF))
    if base_m is None or not np.isfinite(base_m["e_ap02"]) or base_m["e_ap02"] <= 0:
        return rows
    sky0 = float(base_m["sky_ap02"])
    e_cal = float(base_m["e_ap02"]) * apc02
    med_fill = float(np.median(cutout_data[~bad]))

    for mag in mags:
        true_flux = 10.0 ** ((31.4 - mag) / 2.5)
        n_rec5, n_rec3, n_tot = 0, 0, 0
        ratios = []
        for t in range(n_trials):
            px, py = cand_pts[int(rng.integers(0, len(cand_pts)))]
            dx_sub = float(rng.uniform(-0.4, 0.4))
            dy_sub = float(rng.uniform(-0.4, 0.4))
            ix, iy = int(round(px)), int(round(py))
            inj_im = np.where(bad, med_fill, cutout_data.astype(float))
            yy, xx = np.mgrid[0:21, 0:21]
            psf_sh = map_coordinates(psf21, [yy - dy_sub, xx - dx_sub], order=1, mode="constant", cval=0.0)
            inj_im[iy - 10:iy + 11, ix - 10:ix + 11] += true_flux * psf_sh
            bkg_i = annulus_bkg(inj_im, px + dx_sub, py + dy_sub)
            if not np.isfinite(bkg_i):
                continue
            s_i, w_i, _ = ap_sum(inj_im, px + dx_sub, py + dy_sub, R2)
            f_cal = ((s_i - bkg_i * float(w_i.sum())) - sky0) * apc02
            sn = f_cal / e_cal
            n_tot += 1
            if sn >= 5.0:
                n_rec5 += 1
            if sn >= 3.0:
                n_rec3 += 1
            ratios.append(f_cal / true_flux)
        if n_tot:
            rows.append({
                "filt": filt,
                "exptime_s": round(exptime, 1),
                "inj_ab": mag,
                "true_flux_nJy": round(true_flux, 2),
                "n_trials": n_tot,
                "eff_sn5": round(n_rec5 / n_tot, 3),
                "eff_sn3": round(n_rec3 / n_tot, 3),
                "med_flux_ratio": round(float(np.median(ratios)), 3),
                "mad_flux_ratio": round(float(1.4826 * np.median(np.abs(np.asarray(ratios) - np.median(ratios)))), 3),
            })
    return rows


def resample_north_up(data_njy: np.ndarray, dq: np.ndarray, xy_sub: tuple[float, float], J: np.ndarray, size: int = 61, scale: float = 0.11) -> np.ndarray:
    """Resample cutout north-up, east-left on a `size x size` grid (default 61x61 @ 0.11"/px = 6.7" FoV)."""
    img = data_njy.astype(float)
    bad = ((dq & (BADBITS | 4)) > 0) | ~np.isfinite(img)
    fill = float(np.nanmedian(img[~bad])) if (~bad).any() else 0.0
    imf = np.where(bad, fill, img)
    Ji = np.linalg.inv(J)
    h = size // 2
    jj, ii = np.mgrid[-h:h + 1, -h:h + 1]
    E = -ii * scale  # East to the left
    N = jj * scale   # North up
    dx = Ji[0, 0] * E + Ji[0, 1] * N
    dy = Ji[1, 0] * E + Ji[1, 1] * N
    xc, yc = HALF + xy_sub[0], HALF + xy_sub[1]
    return map_coordinates(imf, [yc + dy, xc + dx], order=1, mode="nearest")


def save_cutout_webp(arr: np.ndarray, dest: pathlib.Path, vmin: float, vmax: float, out_px: int = 366, crosshair: bool = True) -> None:
    """Render an inverted-grayscale (dark sources on white sky) north-up cutout as <=150 KB WebP."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Flip vertically because image row 0 is top (North = high row index in array)
    im = np.flipud(arr)
    norm = np.clip((im - vmin) / max(vmax - vmin, 1e-9), 0.0, 1.0)
    # Inverted grayscale (astronomy standard: bright = dark)
    gray = np.round((1.0 - norm) * 255.0).astype(np.uint8)
    rgb = np.stack([gray, gray, gray], axis=-1)
    pil = Image.fromarray(rgb, mode="RGB").resize((out_px, out_px), resample=Image.NEAREST)
    if crosshair:
        arr_rgb = np.array(pil)
        c = out_px // 2
        g1, g2 = int(out_px * 0.06), int(out_px * 0.15)
        # Subtle red ticks marking center without obscuring PSF
        arr_rgb[c - 1:c + 2, c - g2:c - g1] = [220, 38, 38]
        arr_rgb[c - 1:c + 2, c + g1:c + g2] = [220, 38, 38]
        arr_rgb[c - g2:c - g1, c - 1:c + 2] = [220, 38, 38]
        arr_rgb[c + g1:c + g2, c - 1:c + 2] = [220, 38, 38]
        pil = Image.fromarray(arr_rgb, mode="RGB")
    pil.save(str(dest), format="WEBP", quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets-csv", required=True, help="CSV with columns id,ra,dec,role")
    ap.add_argument("--out-dir", default=str(WORK_DIR / "l2_phot"))
    ap.add_argument("--max-exp-per-target", type=int, default=40)
    a = ap.parse_args()

    out_dir = pathlib.Path(a.out_dir)
    cut_dir = out_dir / "cutouts"
    cut_dir.mkdir(parents=True, exist_ok=True)

    targets = pd.read_csv(a.targets_csv, dtype={"id": str})
    print(f"=== Roman L2 Forced Photometry for {len(targets)} targets ===", flush=True)

    plan = find_roman_coverage(targets[["id", "ra", "dec"]], edge=20.0, radius_deg=1.3, verbose=True)
    if not len(plan):
        print("No detector exposures found!", flush=True)
        return
    plan = plan.merge(targets[["id", "role"]], on="id", how="left")
    plan.to_csv(out_dir / "exposure_plan.csv", index=False)

    # Group by unique L2 file `key` so each `_cal.asdf` is range-read AT MOST ONCE!
    unique_keys = plan["key"].unique().tolist()
    print(f"Total target-exposures: {len(plan)} across {len(unique_keys)} unique L2 _cal.asdf files", flush=True)

    meas_rows = []
    ctrl_rows = []
    inj_rows = []
    calib_rows = []
    inj_done_filt: set[tuple[str, int]] = set()
    rng = np.random.default_rng(20261212)

    t0 = time.time()
    for k_idx, key in enumerate(unique_keys, 1):
        sub_p = plan[plan["key"] == key]
        r0 = sub_p.iloc[0]
        prog, name, filt, exptime = str(r0["prog"]), str(r0["name"]), str(r0["filt"]), float(r0["exptime"])
        t_k = time.time()
        try:
            arrays, meta = read_cal_arrays(key, names=("data", "dq"))
        except Exception as exc:
            print(f"  [{k_idx}/{len(unique_keys)}] FAIL read {name}: {str(exc)[:80]}", flush=True)
            continue
        scale = float(meta["njy_per_pix"])
        data_njy = arrays["data"].astype(np.float32) * scale
        dq = arrays["dq"]
        ny, nx = data_njy.shape

        apc02, apc04, n_st, psf21 = calibrate_aperture_correction(data_njy, dq, prog, name)
        calib_rows.append({"name": name, "prog": prog, "filt": filt, "n_cal_stars": n_st, "apc02": apc02, "apc04": apc04, "njy_per_pix": scale})

        for row in sub_p.itertuples():
            cid = str(row.id)
            x0, y0, J = sky2pix_and_jac(prog, name, float(row.ra), float(row.dec))
            ix, iy = int(round(x0)), int(round(y0))
            if ix < HALF + 2 or ix >= nx - HALF - 2 or iy < HALF + 2 or iy >= ny - HALF - 2:
                continue
            st_data = data_njy[iy - HALF:iy + HALF + 1, ix - HALF:ix + HALF + 1].copy()
            st_dq = dq[iy - HALF:iy + HALF + 1, ix - HALF:ix + HALF + 1].copy()
            x_loc = HALF + (x0 - ix)
            y_loc = HALF + (y0 - iy)

            # Save compact npz stamp for cutout generation & reproducibility
            npz_p = cut_dir / cid / f"{name}.npz"
            npz_p.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(
                str(npz_p),
                data=st_data.astype(np.float32),
                dq=st_dq.astype(np.uint32),
                xy=np.array([x0, y0], dtype=float),
                x0y0=np.array([ix, iy], dtype=float),
                J=J,
                mjd=float(row.mjd),
            )

            m = measure_stamp(st_data, st_dq, x_loc, y_loc)
            if m is not None:
                # Convert local centroid offset to sky (dE, dN) in arcsec
                if np.isfinite(m["cdx"]) and np.isfinite(m["cdy"]):
                    dEN = J @ np.array([m["cdx"], m["cdy"]])
                    m["dE_arcsec"] = float(dEN[0])
                    m["dN_arcsec"] = float(dEN[1])
                else:
                    m["dE_arcsec"] = np.nan
                    m["dN_arcsec"] = np.nan
                m.update({
                    "id": cid, "role": row.role, "ra": row.ra, "dec": row.dec,
                    "prog": prog, "visit": row.visit, "exp": row.exp, "det": int(row.det),
                    "filt": filt, "epoch": row.epoch, "mjd": float(row.mjd),
                    "exptime": exptime, "x": round(x0, 3), "y": round(y0, 3), "name": name,
                    "apc02_own": apc02, "apc04_own": apc04, "n_cal_stars": n_st,
                })
                meas_rows.append(m)

            # Synthetic point-source injections (once per unique (filt, round(exptime)))
            inj_key = (filt, int(round(exptime)))
            if psf21 is not None and np.isfinite(apc02) and inj_key not in inj_done_filt:
                inj_done_filt.add(inj_key)
                inj_rows.extend(run_synthetic_injections(st_data, st_dq, psf21, apc02, filt, exptime, rng))

            # 4 Displaced Sky Controls (±30" E/W/N/S in the exact same exposure!)
            Ji = np.linalg.inv(J)
            for tag, (dE_c, dN_c) in (("E30", (30.0, 0.0)), ("W30", (-30.0, 0.0)), ("N30", (0.0, 30.0)), ("S30", (0.0, -30.0))):
                dxy = Ji @ np.array([dE_c, dN_c])
                cx, cy = x0 + float(dxy[0]), y0 + float(dxy[1])
                cix, ciy = int(round(cx)), int(round(cy))
                if cix < HALF + 2 or cix >= nx - HALF - 2 or ciy < HALF + 2 or ciy >= ny - HALF - 2:
                    continue
                cst_d = data_njy[ciy - HALF:ciy + HALF + 1, cix - HALF:cix + HALF + 1]
                cst_q = dq[ciy - HALF:ciy + HALF + 1, cix - HALF:cix + HALF + 1]
                cm = measure_stamp(cst_d, cst_q, HALF + (cx - cix), HALF + (cy - ciy))
                if cm is not None:
                    cm.update({
                        "id": f"{cid}_CTRL_{tag}", "parent_id": cid, "ctrl_dir": tag, "role": "displaced_control",
                        "prog": prog, "exp": row.exp, "det": int(row.det), "filt": filt,
                        "epoch": row.epoch, "mjd": float(row.mjd), "exptime": exptime,
                        "x": round(cx, 3), "y": round(cy, 3), "name": name,
                        "apc02_own": apc02, "apc04_own": apc04,
                    })
                    ctrl_rows.append(cm)

        # Free large arrays immediately
        del data_njy, dq, arrays
        print(f"  [{k_idx}/{len(unique_keys)}] {name} ({len(sub_p)} tgts, {n_st} stars, apc02={apc02:.3f}) in {time.time()-t_k:.1f}s", flush=True)

    df_cal = pd.DataFrame(calib_rows)
    df_cal.to_csv(out_dir / "calib_per_exposure.csv", index=False)

    # Apply fallback filter-median aperture corrections when own < 3 stars
    def _finalize(df: pd.DataFrame) -> pd.DataFrame:
        if not len(df):
            return df
        med02 = df.groupby("filt")["apc02_own"].transform("median")
        med04 = df.groupby("filt")["apc04_own"].transform("median")
        # Default physical Roman WFI aperture corrections if filter has no stars at all
        default02 = {"f062": 1.24, "f087": 1.26, "f106": 1.29, "f129": 1.33, "f146": 1.35, "f158": 1.38, "f184": 1.44, "f213": 1.52}
        default04 = {"f062": 1.09, "f087": 1.10, "f106": 1.11, "f129": 1.12, "f146": 1.13, "f158": 1.14, "f184": 1.16, "f213": 1.18}
        df["apc02"] = df["apc02_own"].fillna(med02).fillna(df["filt"].map(default02).fillna(1.30))
        df["apc04"] = df["apc04_own"].fillna(med04).fillna(df["filt"].map(default04).fillna(1.12))
        for nm in ("ap02", "ap04"):
            df[f"eg_{nm}"] = df.groupby(["id", "filt", "epoch", df["exptime"].round()])["e_" + nm].transform("median")
            df[f"F_{nm}"] = (df[f"f_{nm}"] - df[f"sky_{nm}"].fillna(0.0)) * df["apc" + nm[2:]]
            df[f"E_{nm}"] = df[f"eg_{nm}"] * df["apc" + nm[2:]]
            df[f"SN_{nm}"] = df[f"F_{nm}"] / df[f"E_{nm}"]
        return df

    df_m = _finalize(pd.DataFrame(meas_rows))
    df_c = _finalize(pd.DataFrame(ctrl_rows))
    df_m.to_csv(out_dir / "forced_exposures.csv", index=False)
    df_c.to_csv(out_dir / "displaced_controls_exposures.csv", index=False)

    df_inj = pd.DataFrame(inj_rows)
    df_inj.to_csv(out_dir / "synthetic_injections.csv", index=False)

    # Summarize per (id, filt, epoch) for both real targets and displaced controls
    def _summarize(df: pd.DataFrame) -> pd.DataFrame:
        if not len(df):
            return pd.DataFrame()
        # Apply pre-registered DQ cut: ncore_ap02 == 0 and nbad_ap02 <= 2
        good = df[(df["ncore_ap02"] == 0) & (df["nbad_ap02"] <= 2) & np.isfinite(df["F_ap02"]) & np.isfinite(df["E_ap02"]) & (df["E_ap02"] > 0)].copy()
        # Exclude single-exposure CR jumps (jump_ap02 > 0) when >=2 exposures exist for that (id, filt, epoch)
        srows = []
        for (cid, filt, ep), g in good.groupby(["id", "filt", "epoch"]):
            g_nojump = g[g["jump_ap02"] == 0]
            if len(g_nojump) >= 1 and len(g_nojump) < len(g):
                g_use = g_nojump
                n_jump_rej = len(g) - len(g_nojump)
            else:
                g_use = g
                n_jump_rej = 0
            w = 1.0 / (g_use["E_ap02"] ** 2)
            f2 = float((g_use["F_ap02"] * w).sum() / w.sum())
            e2 = float(w.sum() ** -0.5)
            chi2 = float((((g_use["F_ap02"] - f2) / g_use["E_ap02"]) ** 2).sum())
            w4 = 1.0 / (g_use["E_ap04"] ** 2)
            f4 = float((g_use["F_ap04"] * w4).sum() / w4.sum())
            e4 = float(w4.sum() ** -0.5)
            sn2 = f2 / e2
            ab = 31.4 - 2.5 * math.log10(f2) if f2 > 3.0 * e2 else np.nan
            ab_err = 1.0857 * e2 / f2 if f2 > 3.0 * e2 else np.nan
            lim3 = 31.4 - 2.5 * math.log10(3.0 * e2)
            srows.append({
                "id": cid,
                "role": str(g_use["role"].iloc[0]),
                "prog": ",".join(sorted(set(g_use["prog"].astype(str)))),
                "filt": filt,
                "epoch": ep,
                "mjd": round(float(g_use["mjd"].mean()), 5),
                "n_exp": len(g_use),
                "n_jump_rej": n_jump_rej,
                "dets": ",".join(str(x) for x in sorted(set(g_use["det"]))),
                "flux02_nJy": round(f2, 2),
                "err02_nJy": round(e2, 2),
                "sn02": round(sn2, 2),
                "ab02": round(ab, 3) if np.isfinite(ab) else np.nan,
                "ab02_err": round(ab_err, 3) if np.isfinite(ab_err) else np.nan,
                "ab_3sig_lim": round(lim3, 3),
                "flux04_nJy": round(f4, 2),
                "err04_nJy": round(e4, 2),
                "ratio04_02": round(f4 / f2, 3) if f2 > 3.0 * e2 else np.nan,
                "chi2": round(chi2, 2),
                "dof": len(g_use) - 1,
            })
        out = pd.DataFrame(srows)
        if not len(out):
            return out
        out = out.sort_values(["id", "filt", "mjd"]).reset_index(drop=True)
        # Compute gained flux relative to minimum-flux epoch for multi-epoch targets
        out["ref_epoch"] = ""
        out["dflux_nJy"] = np.nan
        out["derr_nJy"] = np.nan
        out["dsn"] = np.nan
        for (cid, filt), g in out.groupby(["id", "filt"]):
            if len(g) < 2:
                continue
            ref_idx = g["flux02_nJy"].idxmin()
            ref_f = float(out.loc[ref_idx, "flux02_nJy"])
            ref_e = float(out.loc[ref_idx, "err02_nJy"])
            ref_ep = str(out.loc[ref_idx, "epoch"])
            out.loc[g.index, "ref_epoch"] = ref_ep
            df_vals = g["flux02_nJy"] - ref_f
            de_vals = np.where(g.index == ref_idx, 0.0, np.hypot(g["err02_nJy"], ref_e))
            out.loc[g.index, "dflux_nJy"] = np.round(df_vals, 2)
            out.loc[g.index, "derr_nJy"] = np.round(de_vals, 2)
            out.loc[g.index, "dsn"] = np.where(de_vals > 0, np.round(df_vals / de_vals, 2), 0.0)
        return out

    sum_m = _summarize(df_m)
    sum_c = _summarize(df_c)
    sum_m.to_csv(out_dir / "forced_summary.csv", index=False)
    sum_c.to_csv(out_dir / "displaced_controls_summary.csv", index=False)

    print(f"\nCompleted L2 forced photometry in {time.time()-t0:.1f}s!", flush=True)
    if len(sum_m):
        print("\n--- REAL TARGETS & POSITIVE CONTROLS SUMMARY ---")
        print(sum_m[["id", "role", "prog", "filt", "epoch", "n_exp", "flux02_nJy", "err02_nJy", "sn02", "ab02", "dflux_nJy", "dsn", "ratio04_02"]].to_string(index=False), flush=True)
    if len(sum_c):
        print("\n--- DISPLACED SKY CONTROLS (±30\") SIGNIFICANCE CALIBRATION ---")
        for thr in (3.0, 5.0, 8.0, 10.0):
            n_c_tot = len(sum_c)
            n_c_sn = int((sum_c["sn02"] >= thr).sum())
            c_multi = sum_c[sum_c["dsn"].notna() & (sum_c["dsn"] != 0)]
            n_c_dsn = int((c_multi["dsn"].abs() >= thr).sum())
            print(f"  Threshold >= {thr:4.1f} sigma: direct S/N pass = {n_c_sn}/{n_c_tot} ({100*n_c_sn/max(n_c_tot,1):.1f}%) | multi-epoch |dSN| pass = {n_c_dsn}/{len(c_multi)} ({100*n_c_dsn/max(len(c_multi),1):.1f}%)", flush=True)


if __name__ == "__main__":
    main()
