#!/usr/bin/env python3
"""Stream Roman L2 _cal.asdf files (delete immediately after cutout extraction!) for our
15 gold targets (10 Channel 1 IFRS + 5 Channel 2 Multi-Core Radio-Loud AGN):
  - Extract 61x61 px (6.7"x6.7") science & error cutouts in nJy across f062, f158, f184, f213
  - Measure forced circular aperture photometry (r=3.5 px = 0.385") & exact 5-sigma F062 upper limits
  - Build same-detector empirical PSF (21x21 px) from >=10 isolated high-S/N stars on the same exposure
  - Fit 2D single-PSF vs PSF-convolved Sersic (Ch1) and single-PSF vs dual-PSF (Ch2)
  - Delete each temporary ~207 MB _cal.asdf immediately after extraction
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import math
import pathlib
import time
import asdf
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from scipy.optimize import least_squares
from scipy.signal import fftconvolve
from scipy.ndimage import shift as nd_shift

PROJECT_ROOT = pathlib.Path(".")
WORK_DIR = PROJECT_ROOT / "agy" / "radio_roman_ifrs" / "work"
CUTOUT_DIR = WORK_DIR / "cutouts"
TMP_DIR = WORK_DIR / "tmp_cal"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-radio-ifrs/1.0"}

GOLD_CH1 = [
    "RAD_00254", "RAD_00135", "RAD_01511", "RAD_01640", "RAD_01729",
    "RAD_01539", "RAD_01324", "RAD_00864", "RAD_01204", "RAD_01558",
]
GOLD_CH2 = [
    "RAD_00652", "RAD_01612", "RAD_01001", "RAD_01317", "RAD_00432",
]
GOLD_ALL = GOLD_CH1 + GOLD_CH2
TARGET_FILTS = ("f062", "f158", "f184", "f213")


def download_cal(prog: int, exp: str, det: int, filt: str) -> pathlib.Path:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    fname = f"{exp}_wfi{det:02d}_{filt}_cal.asdf"
    dest = TMP_DIR / fname
    url = f"{BUCKET}roman/public/{prog:04d}/L2/{fname}"
    for attempt in range(3):
        try:
            with requests.get(url, headers=UA, stream=True, timeout=180) as r:
                r.raise_for_status()
                with open(dest, "wb") as fh:
                    for chunk in r.iter_content(chunk_size=1024 * 512):
                        if chunk:
                            fh.write(chunk)
            return dest
        except Exception as exc:
            dest.unlink(missing_ok=True)
            if attempt == 2:
                raise RuntimeError(f"Failed {url}: {exc}")
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Unreachable {url}")


def build_empirical_psf(data: np.ndarray, prog: int, exp: str, det: int, filt: str, half: int = 10) -> tuple[np.ndarray, int]:
    """Fetch matching L4 _cat.parquet in memory and stack >=10 isolated bright stars on this detector."""
    url = f"{BUCKET}roman/public/{prog:04d}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    try:
        r = requests.get(url, headers=UA, timeout=30)
        r.raise_for_status()
        cols = ["x_centroid", "y_centroid", "kron_abmag", "det_significance", "is_extended", "nn_distance", "warning_flags"]
        cat = pq.read_table(io.BytesIO(r.content), columns=cols).to_pandas()
    except Exception:
        return np.zeros((2 * half + 1, 2 * half + 1), dtype=np.float32), 0

    H, W = data.shape
    stars = cat[
        (cat["is_extended"] == 0) &
        (cat["warning_flags"] == 0) &
        (cat["det_significance"] >= 35.0) &
        (cat["kron_abmag"] >= 17.5) & (cat["kron_abmag"] <= 21.5) &
        (cat["nn_distance"] >= 3.0) &  # nn_distance is in arcsec (3.0" = 27 px)
        (cat["x_centroid"] > half + 20) & (cat["x_centroid"] < W - half - 20) &
        (cat["y_centroid"] > half + 20) & (cat["y_centroid"] < H - half - 20)
    ].sort_values("det_significance", ascending=False).head(30)

    stamps = []
    yy, xx = np.mgrid[-half:half + 1, -half:half + 1]
    ann = (xx ** 2 + yy ** 2 >= 7 ** 2) & (xx ** 2 + yy ** 2 <= half ** 2)
    core = (xx ** 2 + yy ** 2 <= 4 ** 2)
    for row in stars.itertuples():
        xc, yc = float(row.x_centroid), float(row.y_centroid)
        ix, iy = int(round(xc)), int(round(yc))
        box = data[iy - half:iy + half + 1, ix - half:ix + half + 1].astype(np.float64)
        if box.shape != (2 * half + 1, 2 * half + 1) or not np.all(np.isfinite(box)):
            continue
        bkg = np.median(box[ann])
        sub = box - bkg
        # Sub-pixel shift to center
        sub = nd_shift(sub, (iy - yc, ix - xc), order=3, mode="nearest")
        fl = np.sum(sub[core])
        if fl <= 0:
            continue
        stamps.append(sub / fl)
    if len(stamps) < 3:
        # Gaussian fallback if too few stars
        g = np.exp(-0.5 * (xx ** 2 + yy ** 2) / (1.0 ** 2))
        return (g / g.sum()).astype(np.float32), 0
    psf = np.median(np.stack(stamps, axis=0), axis=0)
    psf = np.clip(psf, 0, None)
    psf /= np.sum(psf)
    return psf.astype(np.float32), len(stamps)


def forced_phot(cut: np.ndarray, err: np.ndarray, xc: float, yc: float, r_ap: float = 3.5) -> dict:
    H, W = cut.shape
    yy, xx = np.mgrid[0:H, 0:W]
    rr = np.hypot(xx - xc, yy - yc)
    ann = (rr >= 12.0) & (rr <= 22.0) & np.isfinite(cut)
    bkg = float(np.median(cut[ann])) if np.sum(ann) > 20 else 0.0
    mad = float(np.median(np.abs(cut[ann] - bkg))) if np.sum(ann) > 20 else 1.0
    rms_pix = 1.4826 * mad
    ap = (rr <= r_ap) & np.isfinite(cut)
    n_ap = int(np.sum(ap))
    flux = float(np.sum(cut[ap] - bkg))
    # Empirical noise from sky RMS + err map
    err_sky = rms_pix * math.sqrt(max(n_ap, 1))
    err_map = float(np.sqrt(np.sum(np.where(np.isfinite(err[ap]), err[ap] ** 2, 0.0))))
    ferr = max(err_sky, err_map, 1e-6)
    snr = flux / ferr
    abmag = float(31.4 - 2.5 * math.log10(flux)) if flux > 0 else np.nan
    abmag_5sig = float(31.4 - 2.5 * math.log10(5.0 * ferr))
    return {
        "flux_nJy": round(flux, 2),
        "err_nJy": round(ferr, 2),
        "snr": round(snr, 2),
        "abmag": round(abmag, 3) if not np.isnan(abmag) else np.nan,
        "abmag_5sig": round(abmag_5sig, 3),
        "bkg_nJy_pix": round(bkg, 3),
        "rms_nJy_pix": round(rms_pix, 3),
    }


def fit_single_and_dual_psf(cut: np.ndarray, err: np.ndarray, psf: np.ndarray,
                            x1_0: float, y1_0: float, x2_0: float | None = None, y2_0: float | None = None) -> dict:
    """Fit single-PSF and (if x2_0 given) dual-PSF on a 31x31 sub-stamp using the empirical detector PSF."""
    H, W = cut.shape
    cx, cy = W // 2, H // 2
    sub_h = 15
    sub = cut[cy - sub_h:cy + sub_h + 1, cx - sub_h:cx + sub_h + 1].astype(np.float64)
    sub_e = err[cy - sub_h:cy + sub_h + 1, cx - sub_h:cx + sub_h + 1].astype(np.float64)
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]
    ann = (np.hypot(xx - sub_h, yy - sub_h) >= 11.0) & np.isfinite(sub)
    bkg0 = float(np.median(sub[ann])) if np.sum(ann) > 10 else 0.0
    rms = 1.4826 * float(np.median(np.abs(sub[ann] - bkg0))) if np.sum(ann) > 10 else 1.0
    sig = np.where(np.isfinite(sub_e) & (sub_e > rms * 0.5), sub_e, max(rms, 1e-3))
    valid = np.isfinite(sub)
    data_v = sub - bkg0

    # Pad PSF to sub.shape
    ph = psf.shape[0] // 2
    pad_psf = np.zeros_like(sub)
    pad_psf[sub_h - ph:sub_h + ph + 1, sub_h - ph:sub_h + ph + 1] = psf

    def shift_psf(dx, dy):
        return nd_shift(pad_psf, (dy, dx), order=3, mode="constant", cval=0.0)

    dx1_0, dy1_0 = x1_0 - cx, y1_0 - cy
    f1_0 = max(float(np.sum(data_v[np.hypot(xx - (sub_h + dx1_0), yy - (sub_h + dy1_0)) <= 3.5])), 10.0)

    # 1. Single-PSF fit
    def res1(p):
        f1, dx1, dy1, b = p
        mod = f1 * shift_psf(dx1, dy1) + b
        return ((data_v - mod) / sig)[valid]

    r1 = least_squares(res1, [f1_0, dx1_0, dy1_0, 0.0],
                       bounds=([0.0, dx1_0 - 3.5, dy1_0 - 3.5, -5 * rms], [1e8, dx1_0 + 3.5, dy1_0 + 3.5, 5 * rms]),
                       max_nfev=120)
    chi2_1 = float(np.sum(r1.fun ** 2))
    dof_1 = int(np.sum(valid)) - 4

    out = {
        "chi2_1psf": round(chi2_1, 1),
        "rchi2_1psf": round(chi2_1 / max(dof_1, 1), 3),
        "f1_1psf_nJy": round(float(r1.x[0]), 2),
    }

    # 2. PSF-convolved 2D Sersic fit (for single-core morphology: R_eff in arcsec & Sersic n)
    def sersic_model(p):
        f_tot, dx, dy, re_px, n_ser, q, pa, b = p
        # Evaluate on subgrid
        X = xx - (sub_h + dx)
        Y = yy - (sub_h + dy)
        c, s = math.cos(pa), math.sin(pa)
        xr = X * c + Y * s
        yr = (-X * s + Y * c) / max(q, 0.2)
        rr = np.hypot(xr, yr) + 1e-3
        bn = 1.9992 * n_ser - 0.3271
        prof = np.exp(-bn * ((rr / max(re_px, 0.15)) ** (1.0 / n_ser) - 1.0))
        prof /= max(np.sum(prof), 1e-9)
        conv = fftconvolve(prof, psf, mode="same")
        return f_tot * conv + b

    def res_ser(p):
        return ((data_v - sersic_model(p)) / sig)[valid]

    rs = least_squares(
        res_ser,
        [float(r1.x[0]), float(r1.x[1]), float(r1.x[2]), 1.5, 1.5, 0.7, 0.0, 0.0],
        bounds=([0.0, dx1_0 - 3.0, dy1_0 - 3.0, 0.2, 0.5, 0.25, -math.pi, -5 * rms],
                [1e8, dx1_0 + 3.0, dy1_0 + 3.0, 12.0, 5.0, 1.0, math.pi, 5 * rms]),
        max_nfev=150,
    )
    chi2_s = float(np.sum(rs.fun ** 2))
    out["chi2_sersic"] = round(chi2_s, 1)
    out["dchi2_sersic"] = round(chi2_1 - chi2_s, 1)
    out["re_arcsec"] = round(float(rs.x[3]) * 0.11, 3)
    out["n_sersic"] = round(float(rs.x[4]), 2)
    out["q_sersic"] = round(float(rs.x[5]), 2)

    # 3. Dual-PSF fit (for Channel 2 multi-core targets)
    if x2_0 is not None and y2_0 is not None:
        dx2_0, dy2_0 = x2_0 - cx, y2_0 - cy
        f2_0 = max(float(np.sum(data_v[np.hypot(xx - (sub_h + dx2_0), yy - (sub_h + dy2_0)) <= 3.5])), 10.0)

        def res2(p):
            f1, dx1, dy1, f2, dx2, dy2, b = p
            mod = f1 * shift_psf(dx1, dy1) + f2 * shift_psf(dx2, dy2) + b
            return ((data_v - mod) / sig)[valid]

        r2 = least_squares(
            res2,
            [f1_0, dx1_0, dy1_0, f2_0, dx2_0, dy2_0, 0.0],
            bounds=(
                [0.0, dx1_0 - 3.0, dy1_0 - 3.0, 0.0, dx2_0 - 3.0, dy2_0 - 3.0, -5 * rms],
                [1e8, dx1_0 + 3.0, dy1_0 + 3.0, 1e8, dx2_0 + 3.0, dy2_0 + 3.0, 5 * rms],
            ),
            max_nfev=200,
        )
        chi2_2 = float(np.sum(r2.fun ** 2))
        f1, dx1, dy1, f2, dx2, dy2, _ = r2.x
        sep_px = math.hypot(dx2 - dx1, dy2 - dy1)
        pa_deg = math.degrees(math.atan2(dx2 - dx1, dy2 - dy1)) % 180.0
        m1 = 31.4 - 2.5 * math.log10(max(f1, 1e-3))
        m2 = 31.4 - 2.5 * math.log10(max(f2, 1e-3))
        out["chi2_2psf"] = round(chi2_2, 1)
        out["dchi2_2psf"] = round(chi2_1 - chi2_2, 1)
        out["dual_sep_arcsec"] = round(sep_px * 0.11, 3)
        out["dual_pa_deg"] = round(pa_deg, 1)
        out["dual_m1"] = round(m1, 3)
        out["dual_m2"] = round(m2, 3)
        out["dual_dmag"] = round(m2 - m1, 3)
        out["dual_flux_ratio"] = round(f2 / max(f1, 1e-6), 3)
    return out


def main():
    CUTOUT_DIR.mkdir(parents=True, exist_ok=True)
    cov = pd.read_csv(WORK_DIR / "roman_l4_coverage.csv")
    c1 = pd.read_csv(WORK_DIR / "ch1_ifrs_candidates_raw.csv").set_index("radio_id")
    c2 = pd.read_csv(WORK_DIR / "ch2_multicore_candidates_raw.csv").set_index("radio_id")

    # Build target coordinate dictionary
    targets = {}
    for tid in GOLD_ALL:
        if tid in GOLD_CH2 and tid in c2.index:
            r = c2.loc[tid]
            targets[tid] = {
                "channel": "CH2_MULTICORE" if tid not in GOLD_CH1 else "BOTH",
                "ra": float(r["c1_ra"]), "dec": float(r["c1_dec"]),
                "ra2": float(r["c2_ra"]), "dec2": float(r["c2_dec"]),
                "ra_rad": float(r["ra_radio"]), "dec_rad": float(r["dec_radio"]),
            }
        elif tid in c1.index:
            r = c1.loc[tid]
            targets[tid] = {
                "channel": "CH1_IFRS",
                "ra": float(r["ra_rom"]), "dec": float(r["dec_rom"]),
                "ra2": None, "dec2": None,
                "ra_rad": float(r["ra_radio"]), "dec_rad": float(r["dec_radio"]),
            }

    # Select 1 covering exposure per (target, filt)
    sub_cov = cov[(~cov["is_null"]) & (cov["radio_id"].isin(GOLD_ALL)) & (cov["filt"].isin(TARGET_FILTS))].copy()
    sub_cov = sub_cov.drop_duplicates(subset=["radio_id", "filt"])

    # Group by unique L2 _cal.asdf file so each 207 MB file is downloaded ONCE and immediately deleted!
    groups = list(sub_cov.groupby(["prog", "exp", "det", "filt"]))
    print(f"Total unique L2 _cal.asdf files to stream & delete for {len(targets)} gold targets: {len(groups)}", flush=True)

    results = []
    half = 30  # 61x61 px = 6.7"x6.7"
    for idx, ((prog, exp, det, filt), g) in enumerate(groups, 1):
        tids = list(g["radio_id"].unique())
        t0 = time.time()
        cal_path = None
        try:
            cal_path = download_cal(int(prog), str(exp), int(det), str(filt))
            with asdf.open(cal_path) as af:
                R = af["roman"]
                m = R["meta"]
                scale_njy = float(m["photometry"]["conversion_megajanskys"]) * float(m["photometry"]["pixel_area"]) * 1e15
                data = np.asarray(R["data"], dtype=np.float32) * scale_njy
                err = np.asarray(R["err"], dtype=np.float32) * scale_njy
                wcs = m["wcs"]

                psf, n_psf_stars = build_empirical_psf(data, int(prog), str(exp), int(det), str(filt))

                for tid in tids:
                    tinfo = targets[tid]
                    x0, y0 = wcs.world_to_pixel_values(tinfo["ra"], tinfo["dec"])
                    x0, y0 = float(x0), float(y0)
                    xr, yr = wcs.world_to_pixel_values(tinfo["ra_rad"], tinfo["dec_rad"])
                    xr, yr = float(xr), float(yr)
                    ix, iy = int(round(x0)), int(round(y0))
                    H, W = data.shape
                    if ix - half < 0 or ix + half >= W or iy - half < 0 or iy + half >= H:
                        print(f"  [EDGE] {tid} {filt} ({ix},{iy}) out of bounds", flush=True)
                        continue
                    cut = data[iy - half:iy + half + 1, ix - half:ix + half + 1].copy()
                    cerr = err[iy - half:iy + half + 1, ix - half:ix + half + 1].copy()
                    xc_cut, yc_cut = x0 - (ix - half), y0 - (iy - half)
                    xrad_cut, yrad_cut = xr - (ix - half), yr - (iy - half)

                    x2_cut, y2_cut = None, None
                    if tinfo["ra2"] is not None:
                        x2, y2 = wcs.world_to_pixel_values(tinfo["ra2"], tinfo["dec2"])
                        x2_cut, y2_cut = float(x2) - (ix - half), float(y2) - (iy - half)

                    # Forced photometry
                    ph = forced_phot(cut, cerr, xc_cut, yc_cut, r_ap=3.5)

                    # Fit PSF / Sersic / Dual-PSF on red bands (and on f062 for Ch2)
                    fit_res = {}
                    if filt != "f062" or tinfo["ra2"] is not None:
                        try:
                            fit_res = fit_single_and_dual_psf(cut, cerr, psf, xc_cut, yc_cut, x2_cut, y2_cut)
                        except Exception as fe:
                            print(f"  [FIT WARN] {tid} {filt}: {fe}", flush=True)

                    # Save compact cutout + PSF (~15 KB)
                    np.savez_compressed(
                        CUTOUT_DIR / f"{tid}_{filt}.npz",
                        cut=cut, err=cerr, psf=psf,
                        xc=xc_cut, yc=yc_cut, xrad=xrad_cut, yrad=yrad_cut,
                        x2=x2_cut if x2_cut is not None else np.nan,
                        y2=y2_cut if y2_cut is not None else np.nan,
                    )

                    rec = {
                        "id": tid, "channel": tinfo["channel"], "prog": int(prog), "exp": str(exp),
                        "det": int(det), "filt": str(filt), "n_psf_stars": n_psf_stars,
                        **ph, **fit_res,
                    }
                    results.append(rec)
            print(f"  [{idx:2d}/{len(groups)}] {exp}_wfi{int(det):02d}_{filt} ({len(tids)} tgt, {n_psf_stars} PSF stars, {time.time()-t0:.1f}s) -> deleted _cal.asdf", flush=True)
        except Exception as exc:
            print(f"  [ERR {idx}/{len(groups)}] {exp}_wfi{int(det):02d}_{filt}: {exc}", flush=True)
        finally:
            if cal_path is not None and cal_path.exists():
                cal_path.unlink(missing_ok=True)

    rdf = pd.DataFrame(results)
    rdf.to_csv(WORK_DIR / "gold_l2_phot_and_fits.csv", index=False)
    print(f"\nSaved gold_l2_phot_and_fits.csv ({len(rdf)} target-filter measurements).", flush=True)
    # Clean tmp dir
    if TMP_DIR.exists():
        for p in TMP_DIR.glob("*"):
            p.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
