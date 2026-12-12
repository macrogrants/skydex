#!/usr/bin/env python3
"""Step 01: Cross-match ALL 53 Roman commissioning footprints against:
  1. NASA Exoplanet Archive `pscomppars` (confirmed transiting exoplanets)
  2. NASA Exoplanet Archive `cumulative` (Kepler KOIs: CONFIRMED & CANDIDATE)
  3. NASA Exoplanet Archive `toi` (TESS TOIs: CP, KP, PC)
  4. ESA Gaia DR4 `gaiadr4.vari_planetary_transit` & `gaiadr4.gaia_exoplanet_candidates`

Also checks exact Roman MJD exposure windows vs predicted planetary transit epochs
and Hill-sphere transit windows, and checks overlap with published Skydex PR 509
(`tess-exomoon-trojan-limits`).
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

import csv
import io
import json
import math
import pathlib
import sys
import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
WORK_DIR = PROJECT_ROOT / "agy" / "exomoons_roman" / "work"
WORK_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import VISIT_INDEX_CSV, GENERIC_UA, ang_sep_arcsec

NEA_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
HEADERS = {"User-Agent": GENERIC_UA}

# PR 509 (tess-exomoon-trojan-limits) 42 moon-search targets to strictly flag/exclude from Channel B
PR509_FILE = PROJECT_ROOT / "agy" / "common" / "skydex_mirror" / "findings" / "tess-exomoon-trojan-limits.md"


def load_pr509_identifiers() -> set[str]:
    if not PR509_FILE.exists():
        return set()
    import yaml
    txt = PR509_FILE.read_text(encoding="utf-8", errors="ignore")
    parts = txt.split("\n---", 1)
    meta = yaml.safe_load(parts[0][3:]) or {}
    return {str(x).strip().lower() for x in (meta.get("identifiers") or [])}


def query_tap_csv(url: str, adql: str, cache_path: pathlib.Path, timeout: int = 90) -> pd.DataFrame:
    if cache_path.exists() and cache_path.stat().st_size > 100:
        return pd.read_csv(cache_path, low_memory=False)
    print(f"[TAP] Fetching -> {cache_path.name} ...", flush=True)
    r = requests.post(
        url,
        data={"request": "doQuery", "lang": "ADQL", "format": "csv", "query": adql},
        headers=HEADERS,
        timeout=timeout,
    )
    if r.status_code != 200 or not r.text.strip():
        r = requests.get(
            url,
            params={"request": "doQuery", "lang": "ADQL", "format": "csv", "query": adql},
            headers=HEADERS,
            timeout=timeout,
        )
    r.raise_for_status()
    txt = r.text.strip()
    if "<VOTABLE" in txt[:300] or "ERROR" in txt[:300]:
        raise RuntimeError(f"TAP error for {cache_path.name}: {txt[:400]}")
    cache_path.write_text(txt + "\n", encoding="utf-8")
    return pd.read_csv(io.StringIO(txt), low_memory=False)


def unit_vec(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    ra = np.radians(np.asarray(ra_deg, float))
    dec = np.radians(np.asarray(dec_deg, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


def chord_for_deg(deg: float) -> float:
    return 2.0 * math.sin(math.radians(deg) / 2.0)


def main():
    pr509_ids = load_pr509_identifiers()
    print(f"Loaded {len(pr509_ids)} PR 509 identifiers to avoid overlap.")

    # 1. Load Roman visit index (all 53 programs)
    rv = pd.read_csv(VISIT_INDEX_CSV, low_memory=False)
    rv = rv[rv["ra_ref"].notna() & rv["dec_ref"].notna() & rv["mjd_mid"].notna()].copy()
    rv["prog"] = rv["prog"].astype(int)
    print(f"Roman visit index: {len(rv)} exposure rows across {rv['prog'].nunique()} programs.")

    # Build KDTree over Roman exposure pointings
    u_rv = unit_vec(rv["ra_ref"].values, rv["dec_ref"].values)
    tree_rv = cKDTree(u_rv)
    # Roman WFI FOV radius from boresight is ~0.46 deg; use 0.55 deg coarse cone
    r_coarse = chord_for_deg(0.55)

    # 2. Fetch NASA Exoplanet Archive pscomppars (transiting confirmed planets)
    adql_ps = (
        "SELECT pl_name, hostname, ra, dec, pl_orbper, pl_orbpererr1, pl_orbpererr2, "
        "pl_tranmid, pl_tranmiderr1, pl_tranmiderr2, pl_trandur, pl_trandep, "
        "pl_rade, pl_bmasse, pl_orbsmax, st_rad, st_mass, st_teff, sy_kmag, sy_gaiamag, "
        "sy_pnum, disc_facility, tran_flag "
        "FROM pscomppars WHERE tran_flag = 1 AND ra IS NOT NULL AND dec IS NOT NULL"
    )
    ps = query_tap_csv(NEA_TAP, adql_ps, WORK_DIR / "nea_pscomppars_transiting.csv")
    print(f"NEA pscomppars transiting planets: {len(ps)}")

    # 3. Fetch Kepler KOIs (cumulative: CONFIRMED or CANDIDATE; filter in pandas to avoid TAP WAF on string literals)
    adql_koi = (
        "SELECT kepid, kepoi_name, kepler_name, koi_disposition, koi_pdisposition, koi_score, "
        "ra, dec, koi_period, koi_period_err1, koi_time0bk, koi_time0bk_err1, "
        "koi_duration, koi_depth, koi_prad, koi_srad, koi_smass, koi_kepmag "
        "FROM cumulative WHERE ra IS NOT NULL AND dec IS NOT NULL"
    )
    koi_all = query_tap_csv(NEA_TAP, adql_koi, WORK_DIR / "nea_kepler_koi.csv")
    koi = koi_all[koi_all["koi_disposition"].isin(["CONFIRMED", "CANDIDATE"])].copy()
    print(f"NEA Kepler KOIs (CONFIRMED/CANDIDATE): {len(koi)} of {len(koi_all)}")

    # 4. Fetch TESS TOIs (CP, KP, PC)
    adql_toi = (
        "SELECT tid, toi, tfopwg_disp, ra, dec, pl_orbper, pl_orbpererr1, "
        "pl_tranmid, pl_tranmiderr1, pl_trandurh, pl_trandep, pl_rade, st_rad, st_tmag "
        "FROM toi WHERE ra IS NOT NULL AND dec IS NOT NULL"
    )
    toi_all = query_tap_csv(NEA_TAP, adql_toi, WORK_DIR / "nea_tess_toi.csv")
    toi = toi_all[toi_all["tfopwg_disp"].isin(["CP", "KP", "PC"])].copy()
    print(f"NEA TESS TOIs (CP/KP/PC): {len(toi)} of {len(toi_all)}")

    # 5. Fetch ESA Gaia DR4 vari_planetary_transit & gaia_exoplanet_candidates
    gaia_vpt = pd.DataFrame()
    gaia_exo = pd.DataFrame()
    try:
        adql_vpt = (
            "SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.ruwe, "
            "t.transit_reference_time, t.transit_period, t.transit_depth, t.transit_duration, t.num_in_transit "
            "FROM gaiadr4.vari_planetary_transit AS t "
            "JOIN gaiadr4.gaia_source AS g ON g.source_id = t.source_id"
        )
        gaia_vpt = query_tap_csv(GAIA_TAP, adql_vpt, WORK_DIR / "gaia_dr4_vari_planetary_transit.csv", timeout=120)
        print(f"Gaia DR4 vari_planetary_transit: {len(gaia_vpt)}")
    except Exception as exc:
        print(f"[WARN] Gaia DR4 vari_planetary_transit query failed: {exc}")

    try:
        # Check columns / query gaia_exoplanet_candidates
        adql_gexo = (
            "SELECT TOP 50000 g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.ruwe "
            "FROM gaiadr4.gaia_exoplanet_candidates AS t "
            "JOIN gaiadr4.gaia_source AS g ON g.source_id = t.source_id"
        )
        gaia_exo = query_tap_csv(GAIA_TAP, adql_gexo, WORK_DIR / "gaia_dr4_exoplanet_candidates.csv", timeout=120)
        print(f"Gaia DR4 gaia_exoplanet_candidates: {len(gaia_exo)}")
    except Exception as exc:
        print(f"[WARN] Gaia DR4 gaia_exoplanet_candidates query failed: {exc}")

    # Helper to cross-match a catalog against Roman exposures
    def crossmatch_catalog(df: pd.DataFrame, name_col: str, per_col: str, t0_col: str, dur_col: str,
                           t0_offset_to_mjd: float, dur_unit_hours: bool, source_tag: str) -> pd.DataFrame:
        if len(df) == 0:
            return pd.DataFrame()
        u_cat = unit_vec(df["ra"].values, df["dec"].values)
        hits_list = tree_rv.query_ball_point(u_cat, r_coarse)
        rows = []
        for idx, rv_idxs in enumerate(hits_list):
            if not rv_idxs:
                continue
            row = df.iloc[idx]
            sub_rv = rv.iloc[rv_idxs]
            progs = sorted(sub_rv["prog"].unique().tolist())
            # Compute per-program exposure counts and MJD spans
            prog_summaries = []
            n_exp_total = len(sub_rv)
            n_visits_total = int(sub_rv["visit"].nunique())
            mjd_all = sub_rv["mjd_mid"].values
            # Check transit overlap!
            per = pd.to_numeric(row.get(per_col), errors="coerce")
            t0_raw = pd.to_numeric(row.get(t0_col), errors="coerce")
            dur_raw = pd.to_numeric(row.get(dur_col), errors="coerce")
            t0_mjd = t0_raw + t0_offset_to_mjd if pd.notna(t0_raw) else np.nan
            dur_d = (dur_raw / 24.0) if (pd.notna(dur_raw) and dur_unit_hours) else (dur_raw if pd.notna(dur_raw) else 0.15)
            if pd.isna(dur_d) or dur_d <= 0:
                dur_d = 0.15

            n_in_transit = 0
            n_near_transit_3dur = 0
            min_phase_dt_hr = np.nan
            in_transit_progs = []
            max_prog_exps = 0
            best_prog = progs[0]
            best_prog_span = 0.0
            for pr in progs:
                sp = sub_rv[sub_rv["prog"] == pr]
                n_p = len(sp)
                span_p = float(sp["mjd_mid"].max() - sp["mjd_mid"].min())
                if n_p > max_prog_exps:
                    max_prog_exps = n_p
                    best_prog = pr
                    best_prog_span = span_p
                prog_summaries.append(f"{pr}({n_p}r,{sp['visit'].nunique()}v,{span_p:.2f}d)")
            if pd.notna(per) and per > 0 and pd.notna(t0_mjd):
                phase = ((mjd_all - t0_mjd + 0.5 * per) % per) - 0.5 * per  # days from mid-transit
                abs_dt = np.abs(phase)
                min_phase_dt_hr = float(np.min(abs_dt) * 24.0)
                in_tr_mask = abs_dt <= (0.5 * dur_d + 0.02)  # transit + 30 min buffer
                near_mask = abs_dt <= max(1.5 * dur_d, 0.25)  # +/- 1.5 dur or +/- 6 hr (Hill-sphere scale)
                n_in_transit = int(np.sum(in_tr_mask))
                n_near_transit_3dur = int(np.sum(near_mask))
                if n_in_transit > 0:
                    in_transit_progs = sorted(sub_rv.iloc[np.where(in_tr_mask)[0]]["prog"].unique().tolist())

            # Closest boresight separation
            seps = [ang_sep_arcsec(row["ra"], row["dec"], r2, d2) / 60.0 for r2, d2 in zip(sub_rv["ra_ref"], sub_rv["dec_ref"])]
            pname = str(row.get(name_col, f"{source_tag}_{idx}"))
            rec = {
                "catalog": source_tag,
                "name": pname,
                "in_pr509": pname.strip().lower() in pr509_ids,
                "ra": float(row["ra"]),
                "dec": float(row["dec"]),
                "period_d": float(per) if pd.notna(per) else np.nan,
                "t0_mjd": float(t0_mjd) if pd.notna(t0_mjd) else np.nan,
                "dur_hr": float(dur_d * 24.0),
                "depth_ppm": float(row.get("pl_trandep", row.get("koi_depth", np.nan))) if pd.notna(row.get("pl_trandep", row.get("koi_depth", np.nan))) else np.nan,
                "rade": float(row.get("pl_rade", row.get("koi_prad", np.nan))) if pd.notna(row.get("pl_rade", row.get("koi_prad", np.nan))) else np.nan,
                "st_rad": float(row.get("st_rad", row.get("koi_srad", np.nan))) if pd.notna(row.get("st_rad", row.get("koi_srad", np.nan))) else np.nan,
                "st_mass": float(row.get("st_mass", row.get("koi_smass", np.nan))) if pd.notna(row.get("st_mass", row.get("koi_smass", np.nan))) else np.nan,
                "mag": float(row.get("sy_gaiamag", row.get("koi_kepmag", row.get("st_tmag", row.get("phot_g_mean_mag", np.nan))))) if pd.notna(row.get("sy_gaiamag", row.get("koi_kepmag", row.get("st_tmag", row.get("phot_g_mean_mag", np.nan))))) else np.nan,
                "kmag": float(row.get("sy_kmag", row.get("koi_kmag", np.nan))) if pd.notna(row.get("sy_kmag", row.get("koi_kmag", np.nan))) else np.nan,
                "n_roman_rows": n_exp_total,
                "n_roman_visits": n_visits_total,
                "best_prog": best_prog,
                "best_prog_rows": max_prog_exps,
                "best_prog_span_d": round(best_prog_span, 3),
                "min_sep_arcmin": round(min(seps), 2),
                "n_in_transit_rows": n_in_transit,
                "n_near_transit_rows": n_near_transit_3dur,
                "min_dt_transit_hr": round(min_phase_dt_hr, 3) if pd.notna(min_phase_dt_hr) else np.nan,
                "in_transit_progs": ",".join(map(str, in_transit_progs)),
                "programs": ";".join(prog_summaries),
            }
            rows.append(rec)
        return pd.DataFrame(rows)

    # Note time conventions:
    # pscomppars pl_tranmid: BJD (offset to MJD = -2400000.5), pl_trandur in hours
    # Kepler cumulative koi_time0bk: BKJD = BJD - 2454833.0 -> MJD = BKJD + 54832.5, koi_duration in hours
    # TESS toi pl_tranmid: BJD (offset to MJD = -2400000.5), pl_trandurh in hours
    # Gaia DR4 vari_planetary_transit transit_reference_time: BJD - 2455197.5 -> MJD = t + 55197.0, transit_duration in days
    m_ps = crossmatch_catalog(ps, "pl_name", "pl_orbper", "pl_tranmid", "pl_trandur", -2400000.5, True, "NEA_confirmed")
    m_koi = crossmatch_catalog(koi, "kepoi_name", "koi_period", "koi_time0bk", "koi_duration", 54832.5, True, "Kepler_KOI")
    m_toi = crossmatch_catalog(toi, "toi", "pl_orbper", "pl_tranmid", "pl_trandurh", -2400000.5, True, "TESS_TOI")
    m_vpt = crossmatch_catalog(gaia_vpt, "source_id", "transit_period", "transit_reference_time", "transit_duration", 55197.0, False, "GaiaDR4_VPT") if len(gaia_vpt) else pd.DataFrame()
    m_gexo = crossmatch_catalog(gaia_exo, "source_id", "none", "none", "none", 0.0, False, "GaiaDR4_Exo") if len(gaia_exo) else pd.DataFrame()

    all_m = pd.concat([d for d in [m_ps, m_koi, m_toi, m_vpt, m_gexo] if len(d)], ignore_index=True)
    all_m.to_csv(WORK_DIR / "roman_exoplanet_crossmatch_all.csv", index=False)

    print("\n================ CROSS-MATCH SUMMARY ================")
    for cat, g in all_m.groupby("catalog"):
        n_tot = len(g)
        n_ts = int((g["best_prog_rows"] >= 10).sum())
        n_intr = int((g["n_in_transit_rows"] > 0).sum())
        n_intr_ts = int(((g["n_in_transit_rows"] > 0) & (g["best_prog_rows"] >= 10)).sum())
        print(f"  {cat:15s}: total={n_tot:4d} | in time-series (>=10 rows)={n_ts:3d} | in-transit rows>0={n_intr:3d} | in-transit & time-series={n_intr_ts:3d}")

    print("\n=== TOP CONFIRMED PLANETS IN ROMAN TIME-SERIES FIELDS (best_prog_rows >= 10) ===")
    sub = all_m[(all_m["catalog"] == "NEA_confirmed") & (all_m["best_prog_rows"] >= 10)].sort_values(
        ["n_in_transit_rows", "best_prog_rows"], ascending=False
    )
    if len(sub):
        print(sub[["name", "ra", "dec", "period_d", "rade", "mag", "best_prog", "best_prog_rows", "best_prog_span_d", "n_in_transit_rows", "min_dt_transit_hr", "in_pr509"]].head(40).to_string(index=False))

    print("\n=== TOP KEPLER KOIs / TESS TOIs / GAIA DR4 IN ROMAN TIME-SERIES FIELDS (best_prog_rows >= 10) ===")
    sub2 = all_m[(all_m["catalog"] != "NEA_confirmed") & (all_m["best_prog_rows"] >= 10)].sort_values(
        ["n_in_transit_rows", "best_prog_rows"], ascending=False
    )
    if len(sub2):
        print(sub2[["catalog", "name", "ra", "dec", "period_d", "rade", "mag", "best_prog", "best_prog_rows", "n_in_transit_rows", "min_dt_transit_hr"]].head(40).to_string(index=False))

    print("\n=== ALL CONFIRMED PLANETS WITH IN-TRANSIT ROMAN EXPOSURES (ANY PROGRAM) ===")
    sub3 = all_m[(all_m["catalog"] == "NEA_confirmed") & (all_m["n_in_transit_rows"] > 0)].sort_values(
        ["best_prog_rows", "n_in_transit_rows"], ascending=False
    )
    print(f"Total confirmed planets with n_in_transit_rows > 0: {len(sub3)}")
    if len(sub3):
        print(sub3[["name", "period_d", "rade", "depth_ppm", "mag", "best_prog", "best_prog_rows", "n_in_transit_rows", "in_transit_progs"]].head(40).to_string(index=False))


if __name__ == "__main__":
    main()
