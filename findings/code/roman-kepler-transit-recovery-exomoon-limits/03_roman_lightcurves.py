#!/usr/bin/env python3
"""Step 03: Extract precision Roman WFI L4 differential light curves for all 12
pre-registered Channel A exoplanet systems (plus sibling Kepler-1321 b on the
same star) and 5 independent quiet comparison-star controls per target.

Memory & disk hygiene:
- Streams L4 `_cat.parquet` files directly in memory (column projection), never
  storing raw parquet files on disk.
- Single-threaded numpy/scipy/pyarrow, max 4 concurrent HTTPS streams from S3,
  gated on 1-min /proc/loadavg < 25.5.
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
import io
import json
import math
import pathlib
import sys
import time
import warnings

warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from matplotlib.path import Path as MplPath
from scipy.spatial import cKDTree

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
WORK_DIR = PROJECT_ROOT / "agy" / "exomoons_roman" / "work"
WCS_CACHE = WORK_DIR / "wcs_cache"
LC_DIR = WORK_DIR / "roman_lcs"
LC_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import GENERIC_UA, wait_for_load_gate

HEADERS = {"User-Agent": GENERIC_UA}
ROMAN_BUCKET = "https://stpubdata.s3.amazonaws.com/"

NEEDED_COLS = [
    "ra_psf", "dec_psf", "ra", "dec",
    "x_psf", "y_psf", "x_centroid", "y_centroid",
    "fwhm", "sharpness", "roundness1", "aper_bkg_flux",
    "aper02_flux", "aper02_flux_err",
    "aper04_flux", "aper04_flux_err",
    "aper08_flux", "aper08_flux_err",
    "psf_flux", "psf_flux_err",
    "image_flags", "psf_flags",
]

# Pre-registered 12 unique Channel A systems (from RULES.md & exact_on_detector_planets.csv)
# Note: Kepler-1321 c & d share the same host star (and sibling Kepler-1321 b)
CHANNEL_A_STARS = [
    {"star_id": "KOI-217",       "planets": "KOI-217 b",                   "ra": 294.865467, "dec": 46.285813, "progs": [1007, 1043]},
    {"star_id": "Kepler-1321",   "planets": "Kepler-1321 c,d,b",           "ra": 294.528597, "dec": 46.640874, "progs": [1007, 1043]},
    {"star_id": "Kepler-1068",   "planets": "Kepler-1068 b",               "ra": 294.648171, "dec": 46.392317, "progs": [1007, 1043]},
    {"star_id": "Kepler-1859",   "planets": "Kepler-1859 b",               "ra": 293.988675, "dec": 46.718000, "progs": [1007, 1043]},
    {"star_id": "Kepler-1873",   "planets": "Kepler-1873 b",               "ra": 294.596557, "dec": 46.048370, "progs": [1043]},
    {"star_id": "OGLE-TR-10",    "planets": "OGLE-TR-10 b",                "ra": 267.867748, "dec": -29.876476,"progs": [1054]},
    {"star_id": "GaiaVPT-1440",  "planets": "GaiaDR4_1440768705252264448", "ra": 269.179208, "dec": 64.766609, "progs": [1042]},
    {"star_id": "KOI-4273",      "planets": "K04273.01",                   "ra": 294.209840, "dec": 46.479969, "progs": [1007, 1043]},
    {"star_id": "KOI-7197",      "planets": "K07197.01",                   "ra": 294.950620, "dec": 46.242149, "progs": [1007]},
    {"star_id": "KOI-2272",      "planets": "K02272.01",                   "ra": 294.153660, "dec": 46.309681, "progs": [1007, 1043]},
    {"star_id": "KOI-4421",      "planets": "K04421.01",                   "ra": 294.124880, "dec": 46.672890, "progs": [1007, 1043]},
    # Also include on-detector cool giants Kepler-108 (b,c) and Kepler-35 (b) for Roman 2026 NIR baseline!
    {"star_id": "Kepler-108",    "planets": "Kepler-108 b,c",              "ra": 294.248583, "dec": 46.369322, "progs": [1043]},
]


def unwrap_ra_near(ra_arr: np.ndarray, ra0: float) -> np.ndarray:
    return ((ra_arr - ra0 + 180.0) % 360.0) - 180.0 + ra0


def point_in_poly_sky(ra: float, dec: float, poly: np.ndarray, pad_deg: float = 0.008) -> bool:
    ra_u = unwrap_ra_near(poly[:, 0], ra)
    dec_u = poly[:, 1]
    if ra < ra_u.min() - pad_deg or ra > ra_u.max() + pad_deg:
        return False
    if dec < dec_u.min() - pad_deg or dec > dec_u.max() + pad_deg:
        return False
    cx, cy = ra_u.mean(), dec_u.mean()
    pts = np.c_[ra_u, dec_u]
    v = pts - np.array([cx, cy])
    norms = np.hypot(v[:, 0], v[:, 1])
    norms[norms == 0] = 1.0
    pts_pad = pts + (v / norms[:, None]) * pad_deg
    return bool(MplPath(pts_pad).contains_point((ra, dec)))


def load_program_exposures_and_clusters(prog: int) -> tuple[pd.DataFrame, dict[str, dict[int, np.ndarray]]]:
    local_csv = WORK_DIR / f"exposures_{prog:04d}.csv"
    ro_csv = PROJECT_ROOT / "data" / "index" / f"exposures_{prog:04d}.csv"
    p = local_csv if local_csv.exists() else ro_csv
    df = pd.read_csv(p, low_memory=False)
    df["filt"] = df["filt"].astype(str).str.lower()
    df = df[df["filt"].isin(["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"])].copy()
    df["c_ra"] = (df["ra_ref"] / 0.15).round().astype(int)
    df["c_dec"] = (df["dec_ref"] / 0.15).round().astype(int)
    df["c_roll"] = ((df["roll_ref"] % 360.0) / 5.0).round().astype(int)
    df["cluster_id"] = df["c_ra"].astype(str) + "_" + df["c_dec"].astype(str) + "_" + df["c_roll"].astype(str)

    polys_by_cluster = {}
    for cid, g in df.groupby("cluster_id"):
        rep = g.iloc[len(g) // 2]
        cache_json = WCS_CACHE / f"poly_{prog:04d}_{rep['exp']}.json"
        if cache_json.exists():
            raw = json.loads(cache_json.read_text(encoding="utf-8"))
            polys_by_cluster[cid] = {int(k): np.array(v, dtype=float) for k, v in raw.items()}
    return df, polys_by_cluster


def fetch_l4_table(prog: int, exp: str, det: int, filt: str) -> pd.DataFrame | None:
    url = f"{ROMAN_BUCKET}roman/public/{prog:04d}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=45)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            pf = pq.ParquetFile(io.BytesIO(r.content))
            avail = [c for c in NEEDED_COLS if c in pf.schema.names]
            return pf.read(columns=avail).to_pandas()
        except Exception:
            if attempt == 2:
                return None
            time.sleep(0.8 * (attempt + 1))
    return None


def pick_sky_coords(cat: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    ra = cat["ra_psf"].values.astype(float) if "ra_psf" in cat.columns else cat["ra"].values.astype(float)
    dec = cat["dec_psf"].values.astype(float) if "dec_psf" in cat.columns else cat["dec"].values.astype(float)
    bad = ~np.isfinite(ra) | ~np.isfinite(dec)
    if np.any(bad) and "ra" in cat.columns:
        ra[bad] = cat["ra"].values.astype(float)[bad]
        dec[bad] = cat["dec"].values.astype(float)[bad]
    return ra, dec


def select_ref_stars(cat: pd.DataFrame, ra0: float, dec0: float) -> tuple[dict | None, list[dict]]:
    """Find target star (within 1.5 arcsec) and up to 35 nearby isolated comparison/control stars."""
    ra, dec = pick_sky_coords(cat)
    cosd = math.cos(math.radians(dec0))
    dx = ((ra - ra0 + 180.0) % 360.0 - 180.0) * cosd * 3600.0
    dy = (dec - dec0) * 3600.0
    sep = np.hypot(dx, dy)
    ok = np.isfinite(sep) & np.isfinite(cat["aper04_flux"].values) & (cat["aper04_flux"].values > 0)
    if not np.any(ok):
        return None, []
    idx_ok = np.where(ok)[0]
    best_i = idx_ok[int(np.argmin(sep[ok]))]
    if sep[best_i] > 1.5:
        return None, []
    f_targ = float(cat.iloc[best_i]["aper04_flux"])

    # Build KDTree in arcsec around target to ensure comparison stars are isolated (no neighbor within 2.5")
    xy_arcsec = np.c_[dx[ok], dy[ok]]
    tree = cKDTree(xy_arcsec)
    # Candidate comparison stars: 8" < sep < 300", flux within 0.25x - 4.0x target (or brightest 50 if target very bright)
    fl_ok = cat["aper04_flux"].values[ok]
    sep_ok = sep[ok]
    cand_mask = (sep_ok >= 8.0) & (sep_ok <= 350.0) & (fl_ok >= 0.20 * f_targ) & (fl_ok <= 4.5 * f_targ)
    if np.sum(cand_mask) < 15:
        cand_mask = (sep_ok >= 8.0) & (sep_ok <= 400.0) & (fl_ok >= 0.05 * f_targ) & (fl_ok <= 15.0 * f_targ)
    cand_local = np.where(cand_mask)[0]

    # Sort by combined closeness in log-flux and sky distance
    score = np.abs(np.log10(fl_ok[cand_local] / f_targ)) * 2.0 + (sep_ok[cand_local] / 300.0)
    order = cand_local[np.argsort(score)]

    comps = []
    for loc_i in order:
        # Check isolation: nearest neighbor > 2.0 arcsec
        dists, _ = tree.query(xy_arcsec[loc_i], k=2)
        if len(dists) > 1 and dists[1] < 2.0:
            continue
        orig_i = idx_ok[loc_i]
        comps.append({
            "role": "ctrl" if len(comps) < 5 else "ens",
            "comp_idx": len(comps),
            "ra": float(ra[orig_i]),
            "dec": float(dec[orig_i]),
            "ref_flux": float(fl_ok[loc_i]),
            "sep_arcsec": round(float(sep_ok[loc_i]), 2),
        })
        if len(comps) >= 35:  # 5 independent control stars + 30 ensemble comparison stars
            break
    targ_info = {
        "ra": float(ra[best_i]),
        "dec": float(dec[best_i]),
        "ref_flux": f_targ,
        "match_sep_arcsec": round(float(sep[best_i]), 3),
    }
    return targ_info, comps


def extract_row(cat: pd.DataFrame, idx: int) -> dict:
    r = cat.iloc[idx]
    def _g(col):
        return float(r[col]) if col in cat.columns and pd.notna(r[col]) else np.nan
    return {
        "x_psf": _g("x_psf") if not np.isnan(_g("x_psf")) else _g("x_centroid"),
        "y_psf": _g("y_psf") if not np.isnan(_g("y_psf")) else _g("y_centroid"),
        "fwhm": _g("fwhm"),
        "sharpness": _g("sharpness"),
        "roundness1": _g("roundness1"),
        "aper_bkg_flux": _g("aper_bkg_flux"),
        "aper02_flux": _g("aper02_flux"),
        "aper02_flux_err": _g("aper02_flux_err"),
        "aper04_flux": _g("aper04_flux"),
        "aper04_flux_err": _g("aper04_flux_err"),
        "aper08_flux": _g("aper08_flux"),
        "aper08_flux_err": _g("aper08_flux_err"),
        "psf_flux": _g("psf_flux"),
        "psf_flux_err": _g("psf_flux_err"),
        "image_flags": int(r["image_flags"]) if "image_flags" in cat.columns and pd.notna(r["image_flags"]) else 0,
        "psf_flags": int(r["psf_flags"]) if "psf_flags" in cat.columns and pd.notna(r["psf_flags"]) else 0,
    }


def main():
    # Double-check Kepler-108 coordinates from nea_pscomppars
    ps = pd.read_csv(WORK_DIR / "nea_pscomppars_transiting.csv", low_memory=False)
    k108 = ps[ps["pl_name"] == "Kepler-108 b"]
    if len(k108):
        for st in CHANNEL_A_STARS:
            if st["star_id"] == "Kepler-108":
                st["ra"] = float(k108.iloc[0]["ra"])
                st["dec"] = float(k108.iloc[0]["dec"])

    # Load exposure tables and polygons for relevant programs
    progs_needed = sorted({p for st in CHANNEL_A_STARS for p in st["progs"]})
    prog_data = {}
    for prog in progs_needed:
        prog_data[prog] = load_program_exposures_and_clusters(prog)

    # Map every (prog, exp, det, filt, mjd_mid) needed by which stars
    file_to_stars: dict[tuple[int, str, int, str, float], list[str]] = {}
    star_meta = {st["star_id"]: st for st in CHANNEL_A_STARS}

    for st in CHANNEL_A_STARS:
        sid = st["star_id"]
        # Skip if already extracted
        out_csv = LC_DIR / f"{sid}_roman_raw.csv"
        if out_csv.exists() and out_csv.stat().st_size > 200:
            print(f"[SKIP] {sid} already extracted -> {out_csv.name}", flush=True)
            continue
        n_assigned = 0
        for prog in st["progs"]:
            edf, polys_by_cl = prog_data[prog]
            for cid, g in edf.groupby("cluster_id"):
                polys = polys_by_cl.get(cid, {})
                hit_det = None
                for d_id, poly in polys.items():
                    if point_in_poly_sky(st["ra"], st["dec"], poly, pad_deg=0.008):
                        hit_det = d_id
                        break
                if hit_det is None:
                    continue
                for r in g.itertuples():
                    key = (prog, str(r.exp), int(hit_det), str(r.filt), float(r.mjd_mid))
                    file_to_stars.setdefault(key, []).append(sid)
                    n_assigned += 1
        print(f"[PLAN] {sid:14s}: {n_assigned:4d} on-detector Roman exposures planned.", flush=True)

    if not file_to_stars:
        print("All Channel A stars already extracted!")
        return

    print(f"\nTotal unique L4 (prog, exp, det, filt) files to stream: {len(file_to_stars)}", flush=True)

    # First, pick one reference exposure per (star_id) to define its fixed sky comparison & control stars!
    # Prefer an f146 or f158 exposure near the middle of the star's list
    star_refs: dict[str, dict] = {}
    stars_to_do = sorted({s for sl in file_to_stars.values() for s in sl})
    for sid in stars_to_do:
        st = star_meta[sid]
        cand_keys = [k for k, sl in file_to_stars.items() if sid in sl]
        # Prefer f146 or f158
        pref = [k for k in cand_keys if k[3] in ("f146", "f158", "f129")] or cand_keys
        ref_found = False
        for try_k in [pref[len(pref) // 2], pref[0], pref[-1]]:
            cat = fetch_l4_table(try_k[0], try_k[1], try_k[2], try_k[3])
            if cat is None or len(cat) < 20:
                continue
            tinfo, comps = select_ref_stars(cat, st["ra"], st["dec"])
            if tinfo is not None and len(comps) >= 10:
                star_refs[sid] = {"target": tinfo, "comps": comps, "ref_key": try_k}
                print(f"[REF]  {sid:14s}: matched sep={tinfo['match_sep_arcsec']}\" flux={tinfo['ref_flux']:.1f} nJy (AB={31.4-2.5*math.log10(max(tinfo['ref_flux'],1e-3)):.2f}) | {len(comps)} comp/ctrl stars", flush=True)
                ref_found = True
                break
        if not ref_found:
            print(f"[WARN] {sid:14s}: could not match target star in L4 reference exposure!", flush=True)

    # Save reference star lists for reproducibility
    (LC_DIR / "channelA_ref_stars.json").write_text(json.dumps(star_refs, indent=2, default=str), encoding="utf-8")

    # Stream all unique L4 parquet files in chunks of 200 (checking load gate before each chunk!)
    all_keys = sorted(file_to_stars.keys(), key=lambda x: (x[0], x[4], x[2]))
    records_by_star: dict[str, list[dict]] = {sid: [] for sid in star_refs}
    ctrl_by_star: dict[str, list[dict]] = {sid: [] for sid in star_refs}

    def process_one_file(key: tuple[int, str, int, str, float]) -> list[tuple[str, dict, list[dict]]]:
        prog, exp, det, filt, mjd = key
        sids = [s for s in file_to_stars[key] if s in star_refs]
        if not sids:
            return []
        cat = fetch_l4_table(prog, exp, det, filt)
        if cat is None or len(cat) == 0:
            return []
        ra_c, dec_c = pick_sky_coords(cat)
        ok_pos = np.isfinite(ra_c) & np.isfinite(dec_c)
        if not np.any(ok_pos):
            return []
        idx_pos = np.where(ok_pos)[0]
        # Unit-vector KDTree for exact matching within 1.2 arcsec
        ra_r = np.radians(ra_c[ok_pos])
        dec_r = np.radians(dec_c[ok_pos])
        u = np.c_[np.cos(dec_r) * np.cos(ra_r), np.cos(dec_r) * np.sin(ra_r), np.sin(dec_r)]
        tree = cKDTree(u)
        r_chord = 2.0 * math.sin(math.radians(1.2 / 3600.0) / 2.0)

        out = []
        for sid in sids:
            ref = star_refs[sid]
            # Query target + all comp/ctrl stars at once
            q_pts = [(ref["target"]["ra"], ref["target"]["dec"])] + [(c["ra"], c["dec"]) for c in ref["comps"]]
            q_ra = np.radians([p[0] for p in q_pts])
            q_dec = np.radians([p[1] for p in q_pts])
            q_u = np.c_[np.cos(q_dec) * np.cos(q_ra), np.cos(q_dec) * np.sin(q_ra), np.sin(q_dec)]
            dists, inds = tree.query(q_u, distance_upper_bound=r_chord)
            if not np.isfinite(dists[0]):
                continue
            t_idx = idx_pos[inds[0]]
            t_row = extract_row(cat, t_idx)
            t_row.update({
                "star_id": sid, "prog": prog, "exp": exp, "det": det, "filt": filt, "mjd_mid": mjd,
                "match_sep_arcsec": round(float(np.degrees(2.0 * np.arcsin(min(1.0, dists[0] / 2.0))) * 3600.0), 3),
            })

            # Extract ensemble comparison star ratios (relative to ref_flux, then per-filter median later!)
            # Store raw ensemble sum & median ratio (using comps[5:] as ensemble, comps[:5] as independent controls!)
            ens_fl04, ens_fl02, ens_fl08, ens_psf = [], [], [], []
            ens_ids = []
            c_rows = []
            for ci, c_meta in enumerate(ref["comps"]):
                if not np.isfinite(dists[ci + 1]):
                    continue
                c_idx = idx_pos[inds[ci + 1]]
                crow = extract_row(cat, c_idx)
                if c_meta["role"] == "ens":
                    if np.isfinite(crow["aper04_flux"]) and crow["aper04_flux"] > 0:
                        ens_fl04.append(crow["aper04_flux"] / c_meta["ref_flux"])
                        ens_ids.append(ci)
                    if np.isfinite(crow["aper02_flux"]) and crow["aper02_flux"] > 0:
                        ens_fl02.append(crow["aper02_flux"] / c_meta["ref_flux"])
                    if np.isfinite(crow["aper08_flux"]) and crow["aper08_flux"] > 0:
                        ens_fl08.append(crow["aper08_flux"] / c_meta["ref_flux"])
                    if np.isfinite(crow["psf_flux"]) and crow["psf_flux"] > 0:
                        ens_psf.append(crow["psf_flux"] / c_meta["ref_flux"])
                else:
                    crow.update({
                        "star_id": sid, "ctrl_id": f"{sid}_ctrl{ci}", "prog": prog, "exp": exp,
                        "det": det, "filt": filt, "mjd_mid": mjd,
                    })
                    c_rows.append(crow)

            t_row["n_ens_used"] = len(ens_fl04)
            t_row["ens_scale_04"] = float(np.median(ens_fl04)) if len(ens_fl04) >= 3 else np.nan
            t_row["ens_scale_02"] = float(np.median(ens_fl02)) if len(ens_fl02) >= 3 else np.nan
            t_row["ens_scale_08"] = float(np.median(ens_fl08)) if len(ens_fl08) >= 3 else np.nan
            t_row["ens_scale_psf"] = float(np.median(ens_psf)) if len(ens_psf) >= 3 else np.nan
            t_row["ens_mad_04"] = float(np.median(np.abs(np.array(ens_fl04) - np.median(ens_fl04)))) if len(ens_fl04) >= 3 else np.nan
            for cr in c_rows:
                cr["ens_scale_04"] = t_row["ens_scale_04"]
                cr["ens_scale_02"] = t_row["ens_scale_02"]
                cr["ens_scale_psf"] = t_row["ens_scale_psf"]
                cr["n_ens_used"] = t_row["n_ens_used"]
            out.append((sid, t_row, c_rows))
        return out

    t0 = time.time()
    done = 0
    chunk_size = 150
    for i0 in range(0, len(all_keys), chunk_size):
        wait_for_load_gate(25.5, label=f"roman_l4_chunk_{i0}")
        chunk = all_keys[i0 : i0 + chunk_size]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for res_list in ex.map(process_one_file, chunk):
                for sid, t_row, c_rows in res_list:
                    records_by_star[sid].append(t_row)
                    ctrl_by_star[sid].extend(c_rows)
        done += len(chunk)
        print(f"  [Progress] {done}/{len(all_keys)} L4 catalogs streamed ({time.time()-t0:.1f}s)", flush=True)

    # Save per-star raw + ensemble-scale CSVs
    summary = []
    for sid in sorted(star_refs):
        df_t = pd.DataFrame(records_by_star[sid])
        df_c = pd.DataFrame(ctrl_by_star[sid])
        if len(df_t):
            df_t = df_t.sort_values("mjd_mid").reset_index(drop=True)
            df_t.to_csv(LC_DIR / f"{sid}_roman_raw.csv", index=False)
        if len(df_c):
            df_c = df_c.sort_values(["ctrl_id", "mjd_mid"]).reset_index(drop=True)
            df_c.to_csv(LC_DIR / f"{sid}_roman_ctrls.csv", index=False)
        summary.append({
            "star_id": sid,
            "n_epochs_extracted": len(df_t),
            "n_ctrl_rows": len(df_c),
            "filters": ",".join(sorted(df_t["filt"].unique())) if len(df_t) else "",
            "med_ab_04": round(31.4 - 2.5 * math.log10(max(float(df_t["aper04_flux"].median()), 1e-3)), 2) if len(df_t) else np.nan,
            "med_ens_used": int(df_t["n_ens_used"].median()) if len(df_t) else 0,
        })
    sum_df = pd.DataFrame(summary)
    sum_df.to_csv(LC_DIR / "channelA_extraction_summary.csv", index=False)
    print("\n================ CHANNEL A ROMAN EXTRACTION SUMMARY ================")
    print(sum_df.to_string(index=False))


if __name__ == "__main__":
    main()
