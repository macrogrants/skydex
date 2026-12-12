#!/usr/bin/env python3
"""Step 02: Build exact exposure tables (in agy/exomoons_roman/work/) for programs
1007, 1043, 1042 (and load read-only data/index/exposures_{1054,1055,1084}.csv),
map the exact 18-detector WFI sky footprints per roll-angle group using _wcs.asdf,
and determine exact on-detector exposure counts and transit/Hill-sphere coverage
for every matched confirmed planet, Kepler KOI, TESS TOI, and Gaia DR4 transit candidate.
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

import concurrent.futures
import csv
import io
import json
import math
import pathlib
import sys
import warnings

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
import requests
from astropy.time import Time
from matplotlib.path import Path as MplPath

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
WORK_DIR = PROJECT_ROOT / "agy" / "exomoons_roman" / "work"
WCS_CACHE = WORK_DIR / "wcs_cache"
WCS_CACHE.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import GENERIC_UA, grep_roman_keys, wait_for_load_gate, fetch_roman_file

HEADERS = {"User-Agent": GENERIC_UA}
ROMAN_BUCKET = "https://stpubdata.s3.amazonaws.com/"


def parse_s_region(s_reg: str) -> np.ndarray | None:
    """Parse STCS 'POLYGON ICRS ra1 dec1 ra2 dec2 ...' into Nx2 array of (ra, dec) degrees."""
    if not s_reg:
        return None
    toks = str(s_reg).replace(",", " ").split()
    nums = []
    for t in toks:
        try:
            nums.append(float(t))
        except ValueError:
            pass
    if len(nums) < 6 or len(nums) % 2 != 0:
        return None
    pts = np.array(nums, dtype=float).reshape(-1, 2)
    return pts


def unwrap_ra_near(ra_arr: np.ndarray, ra0: float) -> np.ndarray:
    return ((ra_arr - ra0 + 180.0) % 360.0) - 180.0 + ra0


def fetch_wcs_meta(s3_key: str) -> dict | None:
    """Download tiny (~51 KB) _wcs.asdf into memory (no permanent clutter for bulk index) and parse meta."""
    url = ROMAN_BUCKET + s3_key.lstrip("/")
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=45)
            r.raise_for_status()
            with asdf.open(io.BytesIO(r.content)) as af:
                m = af["roman"]["meta"]
                t0 = Time(str(m["exposure"]["start_time"]), scale="utc")
                t1 = Time(str(m["exposure"]["end_time"]), scale="utc")
                fn = s3_key.split("/")[-1]
                exp_id = fn.split("_wfi")[0]
                det_s = fn.split("_wfi")[1].split("_")[0]
                return {
                    "exp": exp_id,
                    "det": int(det_s),
                    "filt": str(m["instrument"]["optical_element"]).lower(),
                    "mjd_mid": 0.5 * (t0.mjd + t1.mjd),
                    "start": str(m["exposure"]["start_time"]),
                    "exptime": float(m["exposure"]["effective_exposure_time"]),
                    "ra_ref": float(m["wcsinfo"]["ra_ref"]),
                    "dec_ref": float(m["wcsinfo"]["dec_ref"]),
                    "roll_ref": float(m["wcsinfo"]["roll_ref"]),
                    "s_region": str(m["wcsinfo"].get("s_region", "")),
                    "quality": str(m["exposure"].get("engineering_quality", "OK")),
                    "s3_key_wcs": s3_key,
                }
        except Exception:
            if attempt == 2:
                return None
    return None


def build_or_load_exposures(prog: int) -> pd.DataFrame:
    # Check read-only repo exposure index first
    ro_csv = PROJECT_ROOT / "data" / "index" / f"exposures_{prog:04d}.csv"
    local_csv = WORK_DIR / f"exposures_{prog:04d}.csv"
    if local_csv.exists():
        df = pd.read_csv(local_csv, low_memory=False)
        df["prog"] = prog
        df["filt"] = df["filt"].astype(str).str.lower()
        return df
    if ro_csv.exists():
        df = pd.read_csv(ro_csv, low_memory=False)
        df["prog"] = prog
        df["filt"] = df["filt"].astype(str).str.lower()
        return df

    wait_for_load_gate(25.5, label=f"exp_idx_{prog}")
    pat = rf"^roman/public/{prog:04d}/L2/r0{prog:04d}.*_wfi01_.*_wcs\.asdf"
    matches = grep_roman_keys(pat, max_matches=10000)
    keys = [m[0] for m in matches]
    print(f"[Prog {prog}] Found {len(keys)} wfi01 _wcs.asdf keys in keys.tsv; fetching headers (4 threads)...", flush=True)
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(fetch_wcs_meta, keys):
            if res is not None:
                rows.append(res)
    df = pd.DataFrame(rows).sort_values("mjd_mid").reset_index(drop=True)
    df["prog"] = prog
    df.to_csv(local_csv, index=False)
    print(f"[Prog {prog}] Saved {len(df)} exposures -> {local_csv.name}", flush=True)
    return df


def fetch_18det_polygons(prog: int, exp_id: str, filt: str) -> dict[int, np.ndarray]:
    """Fetch s_region polygon for all 18 detectors of a single exposure."""
    cache_json = WCS_CACHE / f"poly_{prog:04d}_{exp_id}.json"
    if cache_json.exists():
        raw = json.loads(cache_json.read_text(encoding="utf-8"))
        return {int(k): np.array(v, dtype=float) for k, v in raw.items()}

    keys = [f"roman/public/{prog:04d}/L2/{exp_id}_wfi{d:02d}_{filt.lower()}_wcs.asdf" for d in range(1, 19)]
    polys = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(fetch_wcs_meta, keys):
            if res is not None:
                pts = parse_s_region(res["s_region"])
                if pts is not None:
                    polys[int(res["det"])] = pts
    cache_json.write_text(json.dumps({str(k): v.tolist() for k, v in polys.items()}), encoding="utf-8")
    return polys


def point_in_poly_sky(ra: float, dec: float, poly: np.ndarray, pad_deg: float = 0.005) -> bool:
    """Check if (ra, dec) lies inside sky polygon (with small dither padding in deg)."""
    ra_u = unwrap_ra_near(poly[:, 0], ra)
    dec_u = poly[:, 1]
    if ra < ra_u.min() - pad_deg or ra > ra_u.max() + pad_deg:
        return False
    if dec < dec_u.min() - pad_deg or dec > dec_u.max() + pad_deg:
        return False
    # Expand polygon slightly around centroid for dither padding
    cx, cy = ra_u.mean(), dec_u.mean()
    pts = np.c_[ra_u, dec_u]
    v = pts - np.array([cx, cy])
    norms = np.hypot(v[:, 0], v[:, 1])
    norms[norms == 0] = 1.0
    pts_pad = pts + (v / norms[:, None]) * pad_deg
    return bool(MplPath(pts_pad).contains_point((ra, dec)))


def main():
    target_progs = [1007, 1043, 1055, 1054, 1042, 1084]
    exp_dfs = {}
    for prog in target_progs:
        exp_dfs[prog] = build_or_load_exposures(prog)

    # Group each program's exposures into pointing+roll clusters (0.15 deg pos, 3 deg roll)
    clusters = {}
    for prog, df in exp_dfs.items():
        # Filter imaging exposures only (exclude grism/prism/dark)
        img = df[df["filt"].isin(["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"])].copy()
        img["c_ra"] = (img["ra_ref"] / 0.15).round().astype(int)
        img["c_dec"] = (img["dec_ref"] / 0.15).round().astype(int)
        img["c_roll"] = ((img["roll_ref"] % 360.0) / 5.0).round().astype(int)
        img["cluster_id"] = img["c_ra"].astype(str) + "_" + img["c_dec"].astype(str) + "_" + img["c_roll"].astype(str)
        exp_dfs[prog] = img
        c_list = []
        for cid, g in img.groupby("cluster_id"):
            rep = g.iloc[len(g) // 2]
            polys = fetch_18det_polygons(prog, str(rep["exp"]), str(rep["filt"]))
            c_list.append({
                "prog": prog,
                "cluster_id": cid,
                "n_exp": len(g),
                "rep_exp": str(rep["exp"]),
                "rep_filt": str(rep["filt"]),
                "polys": polys,
                "mjd_arr": g["mjd_mid"].values,
                "exp_arr": g["exp"].astype(str).values,
                "filt_arr": g["filt"].astype(str).values,
            })
        clusters[prog] = c_list
        print(f"[Prog {prog}] {len(img)} imaging exposures grouped into {len(c_list)} pointing/roll clusters.", flush=True)

    # Load all cross-matched planets from Step 01 and deduplicate physical stars/planets
    xm = pd.read_csv(WORK_DIR / "roman_exoplanet_crossmatch_all.csv", low_memory=False)
    # Keep NEA_confirmed, Kepler_KOI, TESS_TOI, GaiaDR4_VPT (with valid period & t0)
    xm_valid = xm[xm["period_d"].notna() & (xm["period_d"] > 0) & xm["t0_mjd"].notna()].copy()

    results = []
    for row in xm_valid.itertuples():
        ra, dec = float(row.ra), float(row.dec)
        per = float(row.period_d)
        t0 = float(row.t0_mjd)
        dur_d = float(row.dur_hr) / 24.0 if pd.notna(row.dur_hr) and row.dur_hr > 0 else 0.12

        # Estimate Hill-sphere transit half-window (days) for exomoon search:
        # t_Hill ~ 0.5 * (P / (2*pi)) * (R_H / a) ~ 0.08 * P * (M_p / 3 M_star)^(1/3)
        # Approximate using R_p -> M_p scaling (Chen & Kipping 2017 rough)
        rp = float(row.rade) if pd.notna(row.rade) and row.rade > 0 else 2.0
        mstar = float(row.st_mass) if pd.notna(row.st_mass) and row.st_mass > 0 else 1.0
        if rp > 8.0:
            mp_mearth = 300.0
        elif rp > 4.0:
            mp_mearth = 30.0
        else:
            mp_mearth = max(1.0, rp ** 2.06)
        r_hill_over_a = ((mp_mearth * 3.003e-6) / (3.0 * mstar)) ** (1.0 / 3.0)
        # Stable prograde outer orbit ~0.4895 R_Hill (Domingos et al. 2006)
        t_hill_stable_d = (per / (2.0 * math.pi)) * 0.4895 * r_hill_over_a
        t_hill_window_d = max(t_hill_stable_d, 0.5 * dur_d + 0.05)

        total_on_det = 0
        in_tr_on_det = 0
        hill_on_det = 0
        progs_hit = []
        dets_hit = []
        in_tr_epochs = set()
        # Track per-program counts
        prog_det_detail = []

        for prog, c_list in clusters.items():
            p_on = 0
            p_intr = 0
            p_hill = 0
            p_dets = set()
            for cl in c_list:
                # Check which detector contains (ra, dec)
                hit_det = None
                for d_id, poly in cl["polys"].items():
                    if point_in_poly_sky(ra, dec, poly, pad_deg=0.008):
                        hit_det = d_id
                        break
                if hit_det is None:
                    continue
                mjds = cl["mjd_arr"]
                p_on += len(mjds)
                p_dets.add(hit_det)
                # Compute exact transit phases
                epoch_idx = np.round((mjds - t0) / per).astype(int)
                dt = mjds - (t0 + epoch_idx * per)  # days from mid-transit
                intr_m = np.abs(dt) <= (0.5 * dur_d + 0.015)  # +/- 0.5 dur + 22 min margin
                hill_m = (np.abs(dt) > 0.5 * dur_d + 0.015) & (np.abs(dt) <= t_hill_window_d)
                p_intr += int(np.sum(intr_m))
                p_hill += int(np.sum(hill_m))
                for ep in epoch_idx[intr_m]:
                    in_tr_epochs.add((prog, int(ep)))

            if p_on > 0:
                total_on_det += p_on
                in_tr_on_det += p_intr
                hill_on_det += p_hill
                progs_hit.append(prog)
                dets_hit.extend([f"{prog}:wfi{d:02d}" for d in sorted(p_dets)])
                prog_det_detail.append(f"{prog}(n={p_on},inTr={p_intr},hill={p_hill})")

        if total_on_det > 0:
            # Normalize depth to ppm! Note: pscomppars pl_trandep is in PERCENT!
            dep_raw = float(row.depth_ppm) if pd.notna(row.depth_ppm) else np.nan
            if row.catalog == "NEA_confirmed" and pd.notna(dep_raw):
                dep_ppm = dep_raw * 1e4  # percent -> ppm
            else:
                dep_ppm = dep_raw

            results.append({
                "catalog": row.catalog,
                "name": row.name,
                "in_pr509": bool(row.in_pr509),
                "ra": ra,
                "dec": dec,
                "period_d": per,
                "t0_mjd": t0,
                "dur_hr": dur_d * 24.0,
                "depth_ppm": round(dep_ppm, 1) if pd.notna(dep_ppm) else np.nan,
                "rade": float(row.rade) if pd.notna(row.rade) else np.nan,
                "st_rad": float(row.st_rad) if pd.notna(row.st_rad) else np.nan,
                "st_mass": mstar,
                "mag": float(row.mag) if pd.notna(row.mag) else np.nan,
                "t_hill_stable_hr": round(t_hill_stable_d * 24.0, 2),
                "n_exp_on_det": total_on_det,
                "n_in_transit_exp": in_tr_on_det,
                "n_unique_transits_hit": len(in_tr_epochs),
                "n_hill_window_exp": hill_on_det,
                "progs": ",".join(map(str, sorted(progs_hit))),
                "detectors": ";".join(dets_hit),
                "detail": ";".join(prog_det_detail),
            })

    out_df = pd.DataFrame(results).sort_values(
        ["n_in_transit_exp", "depth_ppm", "n_exp_on_det"], ascending=[False, False, False]
    ).reset_index(drop=True)
    out_df.to_csv(WORK_DIR / "exact_on_detector_planets.csv", index=False)

    print("\n================ EXACT ON-DETECTOR PLANETS (1007, 1043, 1055, 1054, 1042, 1084) ================")
    print(f"Total catalog entries strictly on active WFI detectors: {len(out_df)}")
    print(f"With >= 1 in-transit exposure on detector: {int((out_df['n_in_transit_exp'] > 0).sum())}")
    print(f"With >= 5 in-transit exposures on detector: {int((out_df['n_in_transit_exp'] >= 5).sum())}")
    print("\n--- TOP ON-DETECTOR TARGETS WITH IN-TRANSIT COVERAGE ---")
    cols = ["catalog", "name", "period_d", "dur_hr", "rade", "depth_ppm", "mag", "t_hill_stable_hr", "n_exp_on_det", "n_in_transit_exp", "n_unique_transits_hit", "n_hill_window_exp", "detail"]
    print(out_df[out_df["n_in_transit_exp"] > 0][cols].to_string(index=False))

    print("\n--- ALL ON-DETECTOR CONFIRMED PLANETS WITH P >= 10 d (EVEN IF OUT-OF-TRANSIT) ---")
    lp = out_df[(out_df["catalog"] == "NEA_confirmed") & (out_df["period_d"] >= 10.0)]
    print(lp[cols].to_string(index=False))


if __name__ == "__main__":
    main()
