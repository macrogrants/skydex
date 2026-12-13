#!/usr/bin/env python3
"""Cross-match merged radio master catalog (+ 4x displaced-sky null controls) against
Roman WFI L4 per-exposure catalogs across all extragalactic red-band programs.
Streams L4 parquets in memory (zero disk storage for raw catalogs).
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import io
import math
import pathlib
import subprocess
import time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from scipy.spatial import cKDTree

PROJECT_ROOT = pathlib.Path(".")
WORK_DIR = PROJECT_ROOT / "agy" / "radio_roman_ifrs" / "work"
VISIT_CSV = PROJECT_ROOT / "work" / "transients" / "followup" / "CT1_third_roman_visits.csv"
KEYS_TSV = PROJECT_ROOT / "data" / "index" / "keys.tsv"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-radio-ifrs/1.0"}

TARGET_FILTS = ("f062", "f087", "f158", "f184", "f213")
# Flagged Galactic/cluster fields at |b| > 15 deg (excluded from extragalactic IFRS claims)
GALACTIC_FIELDS = {"F46", "F49"}  # F46=Orion, F49=M13


def unit_xyz(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    ra = np.radians(ra_deg)
    dec = np.radians(dec_deg)
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def build_query_points(mdf: pd.DataFrame) -> pd.DataFrame:
    """Create 1x real + 4x displaced-sky null controls (+-30 arcsec in RA/Dec)."""
    pts = []
    shift_deg = 30.0 / 3600.0
    for r in mdf.itertuples():
        ra0, dec0 = float(r.ra), float(r.dec)
        cosd = max(0.05, math.cos(math.radians(dec0)))
        pts.append({
            "point_id": r.radio_id,
            "radio_id": r.radio_id,
            "is_null": False,
            "null_tag": "REAL",
            "ra": ra0,
            "dec": dec0,
            "field_id": r.field_id,
            "anchor_survey": r.anchor_survey,
            "S_ref_mJy": r.S_ref_mJy,
        })
        for tag, dra, ddec in (
            ("N1", shift_deg / cosd, 0.0),
            ("N2", -shift_deg / cosd, 0.0),
            ("N3", 0.0, shift_deg),
            ("N4", 0.0, -shift_deg),
        ):
            pts.append({
                "point_id": f"{r.radio_id}_{tag}",
                "radio_id": r.radio_id,
                "is_null": True,
                "null_tag": tag,
                "ra": (ra0 + dra) % 360.0,
                "dec": max(-89.99, min(89.99, dec0 + ddec)),
                "field_id": r.field_id,
                "anchor_survey": r.anchor_survey,
                "S_ref_mJy": r.S_ref_mJy,
            })
    return pd.DataFrame(pts)


def select_representative_exposures(mdf: pd.DataFrame) -> pd.DataFrame:
    """Select 1 deepest exposure per (prog, filt, 0.12-deg tile) within 0.48 deg of any radio source."""
    df = pd.read_csv(VISIT_CSV, low_memory=False)
    progs = set()
    for p in mdf["progs"].dropna().unique():
        for x in str(p).split(","):
            if x.strip().isdigit():
                progs.add(int(x.strip()))
    img = df[(df["exposure_type"] == "WFI_IMAGE") & (df["prog"].isin(progs))].drop_duplicates(subset=["exp"]).copy()
    img["filt_l"] = img["filt"].str.lower()
    img = img[img["filt_l"].isin(TARGET_FILTS)].copy()

    # Keep only exposures within 0.50 deg of at least one radio source
    r_xyz = unit_xyz(mdf["ra"].values, mdf["dec"].values)
    r_tree = cKDTree(r_xyz)
    e_xyz = unit_xyz(img["ra_ref"].values, img["dec_ref"].values)
    chord_05 = 2.0 * math.sin(math.radians(0.50) / 2.0)
    dists, _ = r_tree.query(e_xyz)
    img = img[dists <= chord_05].copy()

    # Deduplicate to 1 deepest exposure per (prog, filt_l, 0.28-deg sky tile; WFI FoV is ~0.8x0.5 deg)
    img["ra_bin"] = (img["ra_ref"] / 0.28).round().astype(int)
    img["dec_bin"] = (img["dec_ref"] / 0.28).round().astype(int)
    img = img.sort_values("exptime", ascending=False).drop_duplicates(subset=["prog", "filt_l", "ra_bin", "dec_bin"]).reset_index(drop=True)
    return img


def get_available_l4_keys(progs: set[int]) -> set[str]:
    """Fast grep of keys.tsv for available L4 _cat.parquet keys in target programs."""
    pat = r"roman/public/(" + "|".join(f"{p:04d}" for p in sorted(progs)) + r")/L4/.*_cat\.parquet"
    proc = subprocess.run(["grep", "-E", pat, str(KEYS_TSV)], capture_output=True, text=True)
    keys = set()
    for line in proc.stdout.splitlines():
        k = line.split("\t")[0].strip()
        if k:
            keys.add(k)
    return keys


def process_one_parquet(s3_key: str, prog: int, exp: str, det: int, filt: str,
                        pts_ra: np.ndarray, pts_dec: np.ndarray, pts_xyz: np.ndarray,
                        pts_id: np.ndarray, pts_radio: np.ndarray, pts_null: np.ndarray):
    url = BUCKET + s3_key
    for attempt in range(2):
        try:
            r = requests.get(url, headers=UA, timeout=30)
            if r.status_code == 404:
                return [], []
            r.raise_for_status()
            cols = [
                "ra", "dec", "x_centroid", "y_centroid", "kron_abmag", "kron_abmag_err",
                "kron_flux", "kron_flux_err", "psf_flux", "psf_flux_err",
                "det_significance", "fwhm", "ellipticity", "is_extended", "nn_distance",
                "warning_flags", "image_flags"
            ]
            t = pq.read_table(io.BytesIO(r.content), columns=cols).to_pandas()
            break
        except Exception:
            if attempt == 1:
                return [], []
            time.sleep(1.0)

    if len(t) < 20:
        return [], []
    ra_min, ra_max = float(t["ra"].quantile(0.002)), float(t["ra"].quantile(0.998))
    dec_min, dec_max = float(t["dec"].quantile(0.002)), float(t["dec"].quantile(0.998))
    # Skip RA-wraparound edge case safely
    if ra_max - ra_min > 180.0:
        return [], []
    margin = 0.0015  # ~5.4 arcsec interior margin
    in_box = (
        (pts_ra >= ra_min + margin) & (pts_ra <= ra_max - margin) &
        (pts_dec >= dec_min + margin) & (pts_dec <= dec_max - margin)
    )
    idxs = np.where(in_box)[0]
    if len(idxs) == 0:
        return [], []

    cov_rows = [(pts_id[i], pts_radio[i], bool(pts_null[i]), prog, exp, det, filt) for i in idxs]

    # Build KDTree on detector sources and match within 3.5 arcsec
    cat_xyz = unit_xyz(t["ra"].values, t["dec"].values)
    cat_tree = cKDTree(cat_xyz)
    chord_35 = 2.0 * math.sin(math.radians(3.5 / 3600.0) / 2.0)

    match_rows = []
    for i in idxs:
        nbrs = cat_tree.query_ball_point(pts_xyz[i], chord_35)
        for j in nbrs:
            # Exact angular sep in arcsec
            d_chord = np.linalg.norm(pts_xyz[i] - cat_xyz[j])
            sep_as = math.degrees(2.0 * math.asin(min(1.0, d_chord / 2.0))) * 3600.0
            row = t.iloc[j]
            match_rows.append({
                "point_id": pts_id[i],
                "radio_id": pts_radio[i],
                "is_null": bool(pts_null[i]),
                "prog": prog,
                "exp": exp,
                "det": det,
                "filt": filt,
                "sep_arcsec": round(sep_as, 4),
                "ra_rom": round(float(row["ra"]), 7),
                "dec_rom": round(float(row["dec"]), 7),
                "x_centroid": round(float(row["x_centroid"]), 2),
                "y_centroid": round(float(row["y_centroid"]), 2),
                "kron_abmag": round(float(row["kron_abmag"]), 3) if pd.notna(row["kron_abmag"]) else np.nan,
                "kron_abmag_err": round(float(row["kron_abmag_err"]), 3) if pd.notna(row["kron_abmag_err"]) else np.nan,
                "kron_flux": float(row["kron_flux"]) if pd.notna(row["kron_flux"]) else np.nan,
                "psf_flux": float(row["psf_flux"]) if pd.notna(row["psf_flux"]) else np.nan,
                "det_sig": round(float(row["det_significance"]), 2) if pd.notna(row["det_significance"]) else np.nan,
                "fwhm_px": round(float(row["fwhm"]), 2) if pd.notna(row["fwhm"]) else np.nan,
                "ellip": round(float(row["ellipticity"]), 3) if pd.notna(row["ellipticity"]) else np.nan,
                "is_extended": int(row["is_extended"]) if pd.notna(row["is_extended"]) else -1,
                "nn_dist_px": round(float(row["nn_distance"]), 2) if pd.notna(row["nn_distance"]) else np.nan,
                "warn_flags": int(row["warning_flags"]) if pd.notna(row["warning_flags"]) else 0,
            })
    return cov_rows, match_rows


def main():
    t0 = time.time()
    mdf = pd.read_csv(WORK_DIR / "radio_master_catalog.csv")
    # Exclude flagged Galactic/cluster fields from extragalactic search
    mdf = mdf[~mdf["field_id"].isin(GALACTIC_FIELDS)].copy().reset_index(drop=True)
    print(f"Loaded {len(mdf)} extragalactic compact radio sources (excluding {GALACTIC_FIELDS}).", flush=True)

    pts = build_query_points(mdf)
    pts_ra = pts["ra"].values
    pts_dec = pts["dec"].values
    pts_xyz = unit_xyz(pts_ra, pts_dec)
    pts_id = pts["point_id"].values
    pts_radio = pts["radio_id"].values
    pts_null = pts["is_null"].values

    exps = select_representative_exposures(mdf)
    progs = set(exps["prog"].astype(int).unique())
    print(f"Selected {len(exps)} representative tile-exposures across {len(progs)} programs ({TARGET_FILTS}).", flush=True)

    avail_keys = get_available_l4_keys(progs)
    print(f"Found {len(avail_keys)} available L4 _cat.parquet keys in keys.tsv.", flush=True)

    tasks = []
    for r in exps.itertuples():
        p = int(r.prog)
        e = str(r.exp)
        f = str(r.filt_l)
        for det in range(1, 19):
            k = f"roman/public/{p:04d}/L4/{e}_wfi{det:02d}_{f}_cat.parquet"
            if k in avail_keys:
                tasks.append((k, p, e, det, f))
    print(f"Streaming {len(tasks)} L4 detector parquets in memory (12 HTTP I/O threads)...", flush=True)

    all_cov, all_matches = [], []
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        futs = [
            ex.submit(process_one_parquet, k, p, e, d, f, pts_ra, pts_dec, pts_xyz, pts_id, pts_radio, pts_null)
            for (k, p, e, d, f) in tasks
        ]
        for fut in concurrent.futures.as_completed(futs):
            cov, mch = fut.result()
            if cov:
                all_cov.extend(cov)
            if mch:
                all_matches.extend(mch)
            done += 1
            if done % 500 == 0 or done == len(tasks):
                print(f"  Progress: {done}/{len(tasks)} ({time.time()-t0:.1f}s) | cov_hits={len(all_cov)} matches={len(all_matches)}", flush=True)

    cov_df = pd.DataFrame(all_cov, columns=["point_id", "radio_id", "is_null", "prog", "exp", "det", "filt"])
    mch_df = pd.DataFrame(all_matches)
    cov_df.to_csv(WORK_DIR / "roman_l4_coverage.csv", index=False)
    mch_df.to_csv(WORK_DIR / "roman_l4_matches.csv", index=False)

    # Summary stats
    n_real_cov = cov_df[~cov_df["is_null"]]["point_id"].nunique()
    n_null_cov = cov_df[cov_df["is_null"]]["point_id"].nunique()
    print(f"\n=== COVERAGE SUMMARY ({time.time()-t0:.1f}s) ===", flush=True)
    print(f"Real radio sources inside Roman L4 footprint: {n_real_cov}", flush=True)
    print(f"4x Displaced-sky null controls inside Roman L4 footprint: {n_null_cov}", flush=True)
    for f in TARGET_FILTS:
        nr = cov_df[(~cov_df["is_null"]) & (cov_df["filt"] == f)]["point_id"].nunique()
        nn = cov_df[(cov_df["is_null"]) & (cov_df["filt"] == f)]["point_id"].nunique()
        print(f"  {f}: real={nr}, null={nn}", flush=True)

    # Empirical P_chance vs radius in red bands (f158/f184/f213)
    red_cov_r = set(cov_df[(~cov_df["is_null"]) & (cov_df["filt"].isin(("f158", "f184", "f213")))]["point_id"])
    red_cov_n = set(cov_df[(cov_df["is_null"]) & (cov_df["filt"].isin(("f158", "f184", "f213")))]["point_id"])
    red_m = mch_df[mch_df["filt"].isin(("f158", "f184", "f213"))].copy()
    print("\n=== EMPIRICAL HIT RATE (RED NIR BANDS: F158/F184/F213) ===", flush=True)
    for rad in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
        rm = red_m[(~red_m["is_null"]) & (red_m["sep_arcsec"] <= rad)]["point_id"].nunique()
        nm = red_m[(red_m["is_null"]) & (red_m["sep_arcsec"] <= rad)]["point_id"].nunique()
        pr = rm / max(1, len(red_cov_r))
        pn = nm / max(1, len(red_cov_n))
        print(f"  r <= {rad:.1f}\": real={rm:4d}/{len(red_cov_r)} ({100*pr:5.1f}%) | null={nm:4d}/{len(red_cov_n)} ({100*pn:5.1f}%) | excess={pr-pn:+.3f}", flush=True)


if __name__ == "__main__":
    main()
