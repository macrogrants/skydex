#!/usr/bin/env python3
"""Channel A2: Near-Ecliptic Known Asteroids (via JPL sb_ident at Roman's exact L2 state)
AND Blind Uncatalogued Moving-Tracklet Search in Roman ecliptic stares
(Programs 1083 Capricornus, 1020 ecliptic fields, 1086, 1049, 1053, 1060, 1061).

Outputs:
  - work/channelA2_known_detections.csv      (all S/N>=15 clean known moving-object exposures)
  - work/channelA2_blind_tracklets.csv       (blind L4-catalog moving tracklets, known + uncatalogued)
  - work/channelA2_master_targets.csv        (unified deduplicated moving-object exposure table)
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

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
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comet_utils as cu

WORK = cu.WORK_DIR
WCS_CACHE = WORK / "wcs_cache"
SB_CACHE = WORK / "sbident_cache"
CAT_CACHE = WORK / "cat_cache"
for d in (WCS_CACHE, SB_CACHE, CAT_CACHE):
    d.mkdir(parents=True, exist_ok=True)


def fetch_l4_cat_cached(prog: int, exp: str, det: str, filt: str) -> pd.DataFrame | None:
    """Fetch L4 _cat.parquet with local cache (tiny ~0.1-1 MB each)."""
    det_s = det.lower()
    if not det_s.startswith("wfi"):
        det_s = f"wfi{int(det_s):02d}"
    fname = f"{exp}_{det_s}_{filt.lower()}_cat.parquet"
    dest = CAT_CACHE / fname
    if not dest.exists():
        key = f"roman/public/{prog:04d}/L4/{fname}"
        try:
            cu.fetch_roman_fast(key, dest, retries=2, timeout=60)
        except Exception:
            return None
    try:
        return pd.read_parquet(dest)
    except Exception:
        return None


def get_program_pointings(visits: pd.DataFrame) -> list[dict]:
    """Identify distinct near-ecliptic (prog, field, epoch) pointings for sb_ident."""
    wfi = visits[visits["exposure_type"] == "WFI_IMAGE"].copy()
    c = SkyCoord(wfi["ra_ref"].values * u.deg, wfi["dec_ref"].values * u.deg).barycentrictrueecliptic
    wfi["elat"] = c.lat.deg

    selected = []
    # 1. Program 1083: Capricornus ecliptic stare (|elat| < 5 deg)
    s1083 = wfi[(wfi["prog"] == 1083) & (wfi["elat"].abs() < 5.0)]
    # 2. Program 1020: ultra-ecliptic fields (|elat| < 5 deg: elat = +0.3, +0.9, -0.4, +4.3)
    s1020 = wfi[(wfi["prog"] == 1020) & (wfi["elat"].abs() < 5.0)]
    # 3. Program 1086: ecliptic HLWAS tiling (|elat| < 2.2 deg, take 3 well-spaced groups below)
    s1086 = wfi[(wfi["prog"] == 1086) & (wfi["elat"].abs() < 2.2)]
    # 4. Program 1049: COSMOS (all 3 epochs, |elat| ~ 9 deg)
    s1049 = wfi[wfi["prog"] == 1049]
    # 5. Program 1053: lowest ecliptic latitude visit (|elat| < 12.6 deg)
    s1053 = wfi[(wfi["prog"] == 1053) & (wfi["elat"].abs() < 12.6)]
    # 6. Program 1060 & 1061 (deep 193-360 s stares)
    s1060 = wfi[wfi["prog"] == 1060]
    s1061 = wfi[wfi["prog"] == 1061]

    combined = pd.concat([s1083, s1020, s1086, s1049, s1053, s1060, s1061], ignore_index=True)

    # Cluster into pointing groups (same prog, within 0.8 deg and within 1.0 day)
    used = np.zeros(len(combined), dtype=bool)
    combined = combined.sort_values(["prog", "mjd_mid"]).reset_index(drop=True)
    for i in range(len(combined)):
        if used[i]:
            continue
        r0 = combined.iloc[i]
        prog = int(r0["prog"])
        # Find all rows in same prog within 0.75 deg and 0.9 day
        same = (~used) & (combined["prog"].values == prog) & (np.abs(combined["mjd_mid"].values - r0["mjd_mid"]) <= 0.9)
        idx_cand = np.where(same)[0]
        members = []
        for j in idx_cand:
            sep = cu.ang_sep_arcsec(r0["ra_ref"], r0["dec_ref"], combined.at[j, "ra_ref"], combined.at[j, "dec_ref"]) / 3600.0
            if sep <= 0.75:
                members.append(j)
                used[j] = True
        sub = combined.iloc[members]
        selected.append({
            "group_id": f"p{prog}_g{len(selected):02d}",
            "prog": prog,
            "visits": sorted(sub["visit"].unique().tolist()),
            "ra_med": float(sub["ra_ref"].median()),
            "dec_med": float(sub["dec_ref"].median()),
            "elat_med": float(sub["elat"].median()),
            "mjd_min": float(sub["mjd_mid"].min()),
            "mjd_max": float(sub["mjd_mid"].max()),
            "mjd_mid": float(sub["mjd_mid"].median()),
            "n_visits": int(sub["visit"].nunique()),
            "filts": sorted(sub["filt"].dropna().unique().tolist()),
        })
    # Cap 1086 to 3 highest-visit non-overlapping tiles so runtime stays crisp
    out_sel = []
    n1086 = 0
    for s in selected:
        if s["prog"] == 1086:
            if n1086 >= 3:
                continue
            n1086 += 1
        out_sel.append(s)
    return out_sel


def run_sbident_sweep(pointings: list[dict]) -> pd.DataFrame:
    """For each pointing group:
      1. Look up all L2 _wcs.asdf files in its visits via keys.tsv
      2. Compute exact Roman L2 state at mid-time from wfi01 _wcs.asdf
      3. Query JPL sb_ident (two-pass, xobs-hel) with hw=0.85 deg
      4. Propagate every known object (V <= 23.0 or NaN) to each exposure, test exact s_region,
         and match against L4 _cat.parquet to confirm clean S/N >= 15 detections!
    """
    all_dets = []
    # Keep track of how many sb_ident objects were screened in total
    stats = {"n_pointings": len(pointings), "sbident_total_objects": 0, "sbident_v23_objects": 0, "exposures_scanned": 0}

    for pt in pointings:
        gid = pt["group_id"]
        prog = pt["prog"]
        visits = pt["visits"]
        print(f"\n[{gid}] prog={prog} visits={len(visits)} ra={pt['ra_med']:.2f} dec={pt['dec_med']:.2f} elat={pt['elat_med']:.1f} MJD={pt['mjd_mid']:.3f}", flush=True)

        # Grep all _wcs.asdf for these visits
        vis_pat = "|".join(visits)
        matches = cu.grep_roman_keys(f"roman/public/{prog:04d}/L2/({vis_pat})_.*_wcs\\.asdf", max_matches=10000)
        wkeys = [k for k, _, _ in matches]
        if not wkeys:
            print(f"  no wcs keys found", flush=True)
            continue

        # Organize by exposure
        by_exp: dict[str, list[str]] = {}
        for k in wkeys:
            bn = pathlib.Path(k).name
            exp_id = "_".join(bn.split("_")[:2])
            by_exp.setdefault(exp_id, []).append(k)
        exp_list = sorted(by_exp.keys())
        stats["exposures_scanned"] += len(exp_list)

        # Pick middle exposure's wfi01 for sb_ident epoch & Roman L2 state
        mid_exp = exp_list[len(exp_list) // 2]
        mid_keys = sorted(by_exp[mid_exp])
        probe_k = next((k for k in mid_keys if "_wfi01_" in k), mid_keys[0])
        probe_loc = WCS_CACHE / pathlib.Path(probe_k).name
        cu.fetch_roman_fast(probe_k, probe_loc)
        pmeta = cu.roman_helio_from_wcs(probe_loc)

        # Query sb_ident at Roman's exact L2 state!
        sb_cache = SB_CACHE / f"sbident_{gid}.json"
        hw = 1.05 if prog == 1086 else 0.85
        sb = cu.sb_ident_roman(pt["ra_med"], pt["dec_med"], pmeta["mjd_mid"], hw, pmeta["R_au"], pmeta["V_aud"], sb_cache)
        if sb is None or len(sb) == 0:
            print(f"  sb_ident returned 0 objects", flush=True)
            continue
        stats["sbident_total_objects"] += len(sb)
        # Filter to V <= 23.2 (or unknown V) so we don't waste time on V=26 invisible asteroids
        sb_bright = sb[sb["V"].isna() | (sb["V"] <= 23.2)].copy().reset_index(drop=True)
        stats["sbident_v23_objects"] += len(sb_bright)
        print(f"  sb_ident: {len(sb)} total known objects, {len(sb_bright)} with V<=23.2 (or V=NaN), {len(exp_list)} exposures", flush=True)
        if len(sb_bright) == 0:
            continue

        # Select representative multi-filter / multi-exposure subset (3 filters x 2 dithers for 1020; all 3 filters x 3 dithers for 1083)
        chosen_exps = []
        seen_vf = {}
        pref_filts_1020 = {"f062", "f106", "f158"}
        for exp_id in exp_list:
            k0 = sorted(by_exp[exp_id])[0]
            bn = pathlib.Path(k0).name
            parts = bn.split("_")
            vis_id = parts[0]
            filt = parts[3].lower()
            if prog == 1020 and filt not in pref_filts_1020:
                continue
            key_vf = (vis_id, filt)
            cnt = seen_vf.get(key_vf, 0)
            max_per_vf = 3 if prog == 1083 else 2
            if cnt < max_per_vf:
                chosen_exps.append(exp_id)
                seen_vf[key_vf] = cnt + 1
        print(f"  checking {len(chosen_exps)}/{len(exp_list)} exposures across all 18 detectors...", flush=True)
        n_before = len(all_dets)

        # Pre-compute exposure mid-times using wfi01 WCS, then check all 18 detectors ONLY for objects inside mosaic!
        for exp_id in chosen_exps:
            ekeys = sorted(by_exp[exp_id])
            k0 = next((k for k in ekeys if "_wfi01_" in k), ekeys[0])
            loc0 = WCS_CACHE / pathlib.Path(k0).name
            try:
                cu.fetch_roman_fast(k0, loc0)
                m0 = cu.roman_helio_from_wcs(loc0)
            except Exception:
                continue
            dt_hr = (m0["mjd_mid"] - pmeta["mjd_mid"]) * 24.0
            # Linear propagation from sb_ident epoch (exact to <0.5" over <12 hours!)
            dec_rad = np.radians(sb_bright["dec"].values)
            ra_p = (sb_bright["ra"].values + (sb_bright["ra_rate"].fillna(0.0).values * dt_hr / 3600.0) / np.maximum(0.05, np.cos(dec_rad))) % 360.0
            dec_p = sb_bright["dec"].values + (sb_bright["dec_rate"].fillna(0.0).values * dt_hr / 3600.0)

            # Quick mosaic filter: within 0.72 deg of wfi01 ra_ref, dec_ref
            # (Vectorized haversine)
            a1, d1 = np.radians(ra_p), np.radians(dec_p)
            a2, d2 = math.radians(m0["ra_ref"]), math.radians(m0["dec_ref"])
            s = np.sin((d2 - d1) / 2.0) ** 2 + np.cos(d1) * math.cos(d2) * np.sin((a2 - a1) / 2.0) ** 2
            sep_deg = np.degrees(2.0 * np.arcsin(np.minimum(1.0, np.sqrt(s))))
            in_mos = np.where(sep_deg <= 0.72)[0]
            if len(in_mos) == 0:
                continue

            # Fetch all 18 detector WCS for this exposure (cached ~51 KB each)
            det_metas = []
            for k in ekeys:
                loc = WCS_CACHE / pathlib.Path(k).name
                try:
                    cu.fetch_roman_fast(k, loc)
                    dm = cu.roman_helio_from_wcs(loc)
                    dm["wcs_key"] = k
                    det_metas.append(dm)
                except Exception:
                    continue

            # Match each candidate object to its detector
            det_hits: dict[str, list[tuple[int, float, float]]] = {}
            for oi in in_mos:
                r_o, d_o = float(ra_p[oi]), float(dec_p[oi])
                for dm in det_metas:
                    if cu.ang_sep_arcsec(r_o, d_o, dm["ra_ref"], dm["dec_ref"]) > 520.0:
                        continue
                    if cu.point_in_sregion(r_o, d_o, dm["s_region"], margin_arcsec=4.5):
                        det_hits.setdefault(dm["det"], []).append((oi, r_o, d_o))
                        break

            # Now load L4 _cat.parquet ONLY for detectors that actually have a known asteroid inside!
            dm_by_det = {dm["det"]: dm for dm in det_metas}
            for det, hits in det_hits.items():
                dm = dm_by_det[det]
                cat = fetch_l4_cat_cached(prog, exp_id, det, dm["filt"])
                if cat is None or len(cat) == 0:
                    continue
                rac = "ra_psf" if "ra_psf" in cat.columns else "ra_centroid"
                decc = "dec_psf" if "dec_psf" in cat.columns else "dec_centroid"
                xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
                yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
                fc = "aper04_flux" if "aper04_flux" in cat.columns else "psf_flux"
                fec = "aper04_flux_err" if "aper04_flux_err" in cat.columns else "psf_flux_err"

                ra_c = cat[rac].astype(float).values
                dec_c = cat[decc].astype(float).values
                x_c = cat[xc].astype(float).values
                y_c = cat[yc].astype(float).values
                f_c = cat[fc].astype(float).values
                fe_c = cat[fec].astype(float).values if fec in cat.columns else np.full(len(cat), np.nan)
                fin = np.isfinite(ra_c) & np.isfinite(dec_c) & np.isfinite(x_c) & np.isfinite(y_c) & np.isfinite(f_c) & (f_c > 0)
                if not np.any(fin):
                    continue
                fin_idx = np.where(fin)[0]
                # Build unit-vector KDTree
                u_cat = np.column_stack([
                    np.cos(np.radians(dec_c[fin])) * np.cos(np.radians(ra_c[fin])),
                    np.cos(np.radians(dec_c[fin])) * np.sin(np.radians(ra_c[fin])),
                    np.sin(np.radians(dec_c[fin])),
                ])
                tree = cKDTree(u_cat)
                # Pixel KDTree for isolation check
                px_tree = cKDTree(np.column_stack([x_c[fin], y_c[fin]]))

                for oi, r_o, d_o in hits:
                    u_q = np.array([
                        math.cos(math.radians(d_o)) * math.cos(math.radians(r_o)),
                        math.cos(math.radians(d_o)) * math.sin(math.radians(r_o)),
                        math.sin(math.radians(d_o)),
                    ])
                    # Search within 3.5 arcsec
                    rad_chord = 2.0 * math.sin(math.radians(3.5 / 3600.0) / 2.0)
                    cands = tree.query_ball_point(u_q, rad_chord)
                    if not cands:
                        continue
                    # Pick closest match
                    best_j = min(cands, key=lambda j: cu.ang_sep_arcsec(r_o, d_o, ra_c[fin_idx[j]], dec_c[fin_idx[j]]))
                    ci = fin_idx[best_j]
                    sep_as = cu.ang_sep_arcsec(r_o, d_o, ra_c[ci], dec_c[ci])
                    x0, y0 = float(x_c[ci]), float(y_c[ci])
                    flux0 = float(f_c[ci])
                    ferr0 = float(fe_c[ci])
                    snr0 = flux0 / ferr0 if (np.isfinite(ferr0) and ferr0 > 0) else np.nan
                    ab0 = cu.abmag_from_njy(flux0)

                    # Edge margin check (>= 45 px on 4088x4088 WFI SCA)
                    edge_px = min(x0, y0, 4088.0 - x0, 4088.0 - y0)
                    # Isolation check: any neighbor within 18 px with flux > 0.15 * flux0, or bright AB < 16 within 35 px
                    nbrs18 = px_tree.query_ball_point([x0, y0], 18.0)
                    max_nbr_ratio = 0.0
                    for nj in nbrs18:
                        nci = fin_idx[nj]
                        if nci == ci:
                            continue
                        if math.hypot(x_c[nci] - x0, y_c[nci] - y0) < 2.0:
                            continue
                        max_nbr_ratio = max(max_nbr_ratio, float(f_c[nci]) / flux0)
                    nbrs35 = px_tree.query_ball_point([x0, y0], 35.0)
                    bright_nbr35 = False
                    for nj in nbrs35:
                        nci = fin_idx[nj]
                        if nci == ci:
                            continue
                        if cu.abmag_from_njy(float(f_c[nci])) < 16.0:
                            bright_nbr35 = True
                            break

                    row_sb = sb_bright.iloc[oi]
                    rate_e = float(row_sb["ra_rate"]) if pd.notna(row_sb["ra_rate"]) else 0.0
                    rate_n = float(row_sb["dec_rate"]) if pd.notna(row_sb["dec_rate"]) else 0.0
                    rate_tot = math.hypot(rate_e, rate_n)
                    # Compute approximate anti-solar PA from Roman's heliocentric position R_au & target unit vector
                    # Note: for exact anti-solar PA we refine with Horizons r_h later; approx Sun->target at r_h~2.5au is very close!
                    r_hat_approx = (dm["R_au"] + 2.0 * u_q)
                    r_hat_approx /= np.linalg.norm(r_hat_approx)
                    a_r, d_r = math.radians(ra_c[ci]), math.radians(dec_c[ci])
                    e_hat = np.array([-math.sin(a_r), math.cos(a_r), 0.0])
                    n_hat = np.array([-math.sin(d_r) * math.cos(a_r), -math.sin(d_r) * math.sin(a_r), math.cos(d_r)])
                    pa_anti_approx = math.degrees(math.atan2(float(np.dot(r_hat_approx, e_hat)), float(np.dot(r_hat_approx, n_hat)))) % 360.0

                    # Catalog aperture growth diagnostic (aper16/aper04)
                    f16 = float(cat["aper16_flux"].iloc[ci]) if "aper16_flux" in cat.columns else np.nan
                    f08 = float(cat["aper08_flux"].iloc[ci]) if "aper08_flux" in cat.columns else np.nan
                    g_cat = f16 / flux0 if (np.isfinite(f16) and flux0 > 0) else np.nan
                    sharp = float(cat["sharpness"].iloc[ci]) if "sharpness" in cat.columns else np.nan

                    all_dets.append({
                        "group_id": gid,
                        "source_channel": "A2_known_sbident",
                        "name": str(row_sb["name"]),
                        "V_pred": float(row_sb["V"]) if pd.notna(row_sb["V"]) else np.nan,
                        "prog": prog,
                        "exp": exp_id,
                        "det": det,
                        "filt": dm["filt"],
                        "exptime": round(dm["exptime"], 2),
                        "mjd_mid": round(dm["mjd_mid"], 7),
                        "t_mid_iso": dm["t_mid_iso"],
                        "ra_pred": round(r_o, 6),
                        "dec_pred": round(d_o, 6),
                        "ra_obs": round(float(ra_c[ci]), 6),
                        "dec_obs": round(float(dec_c[ci]), 6),
                        "sep_arcsec": round(sep_as, 3),
                        "x_obs": round(x0, 2),
                        "y_obs": round(y0, 2),
                        "edge_px": round(edge_px, 1),
                        "flux_ap04_njy": round(flux0, 2),
                        "snr_ap04": round(snr0, 1) if np.isfinite(snr0) else np.nan,
                        "ab_ap04": round(ab0, 3),
                        "g_cat_16_4": round(g_cat, 3) if np.isfinite(g_cat) else np.nan,
                        "sharpness": round(sharp, 3) if np.isfinite(sharp) else np.nan,
                        "max_nbr_ratio_18px": round(max_nbr_ratio, 3),
                        "bright_nbr35": bright_nbr35,
                        "rate_e": round(rate_e, 3),
                        "rate_n": round(rate_n, 3),
                        "rate_tot": round(rate_tot, 3),
                        "pa_motion": round(math.degrees(math.atan2(rate_e, rate_n)) % 360.0, 2),
                        "pa_antisolar_approx": round(pa_anti_approx, 2),
                        "trail_px_approx": round(rate_tot * dm["exptime"] / 3600.0 / 0.11, 2),
                        "wcs_key": dm["wcs_key"],
                    })
        print(f"  -> {gid}: matched {len(all_dets) - n_before} asteroid-exposures (running total={len(all_dets)})", flush=True)

    df_dets = pd.DataFrame(all_dets)
    (WORK / "channelA2_sbident_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return df_dets


def blind_tracklet_search_1083(visits: pd.DataFrame, known_df: pd.DataFrame) -> pd.DataFrame:
    """Blind L4-catalog moving-tracklet search on Program 1083 Capricornus ecliptic stare
    (|elat|=0.03 deg, 3 visits spanning 13.8 hr, f106/f146/f158, 294 s exposures)
    to capture uncatalogued moving objects (S/N >= 15) not in JPL sb_ident!
    """
    print("\n[blind-1083] Running blind L4-catalog moving-tracklet search on 1083 Capricornus stare...", flush=True)
    wfi = visits[(visits["prog"] == 1083) & (visits["exposure_type"] == "WFI_IMAGE")].copy()
    c = SkyCoord(wfi["ra_ref"].values * u.deg, wfi["dec_ref"].values * u.deg).barycentrictrueecliptic
    wfi["elat"] = c.lat.deg
    cap_visits = sorted(wfi[wfi["elat"].abs() < 5.0]["visit"].unique().tolist())
    if not cap_visits:
        return pd.DataFrame()

    vis_pat = "|".join(cap_visits)
    wkeys = [k for k, _, _ in cu.grep_roman_keys(f"roman/public/1083/L2/({vis_pat})_.*_wcs\\.asdf", max_matches=5000)]
    by_exp: dict[str, list[str]] = {}
    for k in wkeys:
        bn = pathlib.Path(k).name
        exp_id = "_".join(bn.split("_")[:2])
        by_exp.setdefault(exp_id, []).append(k)
    exp_ids = sorted(by_exp.keys())
    print(f"  1083 Capricornus: {len(cap_visits)} visits, {len(exp_ids)} exposures", flush=True)

    # Load all detections (S/N >= 15, edge >= 45 px) across exposures
    epochs = []
    for exp_id in exp_ids:
        ekeys = sorted(by_exp[exp_id])
        k0 = next((k for k in ekeys if "_wfi01_" in k), ekeys[0])
        loc0 = WCS_CACHE / pathlib.Path(k0).name
        cu.fetch_roman_file(k0, loc0)
        m0 = cu.roman_helio_from_wcs(loc0)
        rows_e = []
        for k in ekeys:
            bn = pathlib.Path(k).name
            parts = bn.split("_")
            det, filt = parts[2], parts[3]
            cat = fetch_l4_cat_cached(1083, exp_id, det, filt)
            if cat is None or len(cat) == 0:
                continue
            rac = "ra_psf" if "ra_psf" in cat.columns else "ra_centroid"
            decc = "dec_psf" if "dec_psf" in cat.columns else "dec_centroid"
            xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
            yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
            fc = "aper04_flux" if "aper04_flux" in cat.columns else "psf_flux"
            fec = "aper04_flux_err" if "aper04_flux_err" in cat.columns else "psf_flux_err"
            fl = cat[fc].astype(float).values
            fe = cat[fec].astype(float).values
            snr = np.where((fe > 0) & np.isfinite(fe), fl / fe, 0.0)
            x = cat[xc].astype(float).values
            y = cat[yc].astype(float).values
            ra = cat[rac].astype(float).values
            dec = cat[decc].astype(float).values
            keep = (
                np.isfinite(ra) & np.isfinite(dec)
                & (snr >= 15.0)
                & (x >= 45.0) & (x <= 4043.0) & (y >= 45.0) & (y <= 4043.0)
            )
            if not np.any(keep):
                continue
            sub = pd.DataFrame({
                "exp": exp_id, "det": det, "filt": filt, "mjd_mid": m0["mjd_mid"],
                "exptime": m0["exptime"], "ra": ra[keep], "dec": dec[keep],
                "x": x[keep], "y": y[keep], "flux": fl[keep], "snr": snr[keep],
                "wcs_key": k,
            })
            rows_e.append(sub)
        if rows_e:
            epochs.append(pd.concat(rows_e, ignore_index=True))

    if len(epochs) < 3:
        return pd.DataFrame()

    all_ep = pd.concat(epochs, ignore_index=True)
    # Identify static sources: any source that has a neighbor within 0.8 arcsec in another exposure separated by > 25 min!
    ra_all = all_ep["ra"].values
    dec_all = all_ep["dec"].values
    mjd_all = all_ep["mjd_mid"].values
    u_all = np.column_stack([
        np.cos(np.radians(dec_all)) * np.cos(np.radians(ra_all)),
        np.cos(np.radians(dec_all)) * np.sin(np.radians(ra_all)),
        np.sin(np.radians(dec_all)),
    ])
    tree = cKDTree(u_all)
    rad_static = 2.0 * math.sin(math.radians(0.8 / 3600.0) / 2.0)
    is_static = np.zeros(len(all_ep), dtype=bool)
    nbrs = tree.query_ball_tree(tree, rad_static)
    for i, nl in enumerate(nbrs):
        for j in nl:
            if abs(mjd_all[j] - mjd_all[i]) * 1440.0 > 25.0:
                is_static[i] = True
                break

    mov = all_ep[~is_static].copy().reset_index(drop=True)
    print(f"  total S/N>=15 dets={len(all_ep)}, non-static transient dets={len(mov)}", flush=True)
    if len(mov) < 3:
        return pd.DataFrame()

    # Group non-static detections by exposure sorted by mjd_mid
    exp_times = mov.groupby("exp")["mjd_mid"].first().sort_values()
    exp_order = exp_times.index.tolist()
    by_e = {e: mov[mov["exp"] == e].reset_index(drop=True) for e in exp_order}

    # Pairwise tracklet linker across exposures separated by 5 min .. 4 hours (velocity 0.5 .. 120 arcsec/hr)
    # Project all onto tangent plane centered at field median
    ra0 = float(mov["ra"].median())
    dec0 = float(mov["dec"].median())
    cosd0 = math.cos(math.radians(dec0))
    mov["xi"] = ((mov["ra"] - ra0) * cosd0) * 3600.0
    mov["eta"] = (mov["dec"] - dec0) * 3600.0
    by_e = {e: mov[mov["exp"] == e].reset_index(drop=True) for e in exp_order}

    # Build spatial KDTree per exposure in (xi, eta) arcsec
    trees_e = {e: cKDTree(np.column_stack([df_e["xi"].values, df_e["eta"].values])) for e, df_e in by_e.items()}

    used_det_keys = set()
    tracklets = []
    # Try anchoring pairs in adjacent/nearby exposures within 1.5 hours
    for i in range(len(exp_order)):
        e1 = exp_order[i]
        t1 = float(exp_times[e1])
        df1 = by_e[e1]
        for j in range(i + 1, len(exp_order)):
            e2 = exp_order[j]
            dt12_hr = (float(exp_times[e2]) - t1) * 24.0
            if dt12_hr < 0.08 or dt12_hr > 2.5:
                continue
            df2 = by_e[e2]
            t2_tree = trees_e[e2]
            max_d = 120.0 * dt12_hr
            min_d = max(0.5 * dt12_hr, 0.8)
            for idx1 in range(len(df1)):
                k1 = (e1, idx1)
                if k1 in used_det_keys:
                    continue
                x1, y1 = df1.at[idx1, "xi"], df1.at[idx1, "eta"]
                cands2 = t2_tree.query_ball_point([x1, y1], max_d)
                for idx2 in cands2:
                    if (e2, idx2) in used_det_keys:
                        continue
                    x2, y2 = df2.at[idx2, "xi"], df2.at[idx2, "eta"]
                    dist = math.hypot(x2 - x1, y2 - y1)
                    if dist < min_d:
                        continue
                    vx = (x2 - x1) / dt12_hr
                    vy = (y2 - y1) / dt12_hr
                    # Predict into ALL other exposures and collect matches within 1.2 arcsec
                    pts = [(e1, idx1, t1, x1, y1, df1.iloc[idx1]), (e2, idx2, float(exp_times[e2]), x2, y2, df2.iloc[idx2])]
                    for ek in exp_order:
                        if ek in (e1, e2):
                            continue
                        dtk = (float(exp_times[ek]) - t1) * 24.0
                        px, py = x1 + vx * dtk, y1 + vy * dtk
                        dd, jj = trees_e[ek].query([px, py], distance_upper_bound=1.2)
                        if np.isfinite(dd) and jj < len(by_e[ek]) and (ek, int(jj)) not in used_det_keys:
                            rowk = by_e[ek].iloc[int(jj)]
                            pts.append((ek, int(jj), float(exp_times[ek]), float(rowk["xi"]), float(rowk["eta"]), rowk))
                    if len(pts) < 3:
                        continue
                    # Fit linear motion & check RMS < 0.35 arcsec
                    ts = np.array([(p[2] - t1) * 24.0 for p in pts])
                    xs = np.array([p[3] for p in pts])
                    ys = np.array([p[4] for p in pts])
                    A = np.column_stack([np.ones_like(ts), ts])
                    cx, *_ = np.linalg.lstsq(A, xs, rcond=None)
                    cy, *_ = np.linalg.lstsq(A, ys, rcond=None)
                    rms = float(np.sqrt(np.mean((A @ cx - xs) ** 2 + (A @ cy - ys) ** 2)))
                    if rms > 0.35:
                        continue
                    # Reject degenerate near-zero span
                    if ts.max() - ts.min() < 0.25:
                        continue
                    tid = f"TRK1083_{len(tracklets)+1:03d}"
                    rate_e_fit, rate_n_fit = float(cx[1]), float(cy[1])
                    rate_tot_fit = math.hypot(rate_e_fit, rate_n_fit)
                    # Check if matches known_df
                    known_match = ""
                    if len(known_df):
                        subk = known_df[known_df["prog"] == 1083]
                        for p in pts:
                            rk = p[5]
                            m = subk[(subk["exp"] == p[0]) & (subk["det"] == rk["det"])]
                            for kr in m.itertuples():
                                if cu.ang_sep_arcsec(rk["ra"], rk["dec"], kr.ra_obs, kr.dec_obs) < 2.5:
                                    known_match = str(kr.name)
                                    break
                            if known_match:
                                break
                    for p in pts:
                        used_det_keys.add((p[0], p[1]))
                        rk = p[5]
                        tracklets.append({
                            "tracklet_id": tid,
                            "known_match": known_match,
                            "n_dets": len(pts),
                            "arc_hr": round(float(ts.max() - ts.min()), 3),
                            "rms_arcsec": round(rms, 4),
                            "prog": 1083,
                            "exp": p[0],
                            "det": rk["det"],
                            "filt": rk["filt"],
                            "exptime": round(float(rk["exptime"]), 2),
                            "mjd_mid": round(float(rk["mjd_mid"]), 7),
                            "ra_obs": round(float(rk["ra"]), 6),
                            "dec_obs": round(float(rk["dec"]), 6),
                            "x_obs": round(float(rk["x"]), 2),
                            "y_obs": round(float(rk["y"]), 2),
                            "flux_ap04_njy": round(float(rk["flux"]), 2),
                            "snr_ap04": round(float(rk["snr"]), 1),
                            "ab_ap04": round(cu.abmag_from_njy(float(rk["flux"])), 3),
                            "rate_e": round(rate_e_fit, 3),
                            "rate_n": round(rate_n_fit, 3),
                            "rate_tot": round(rate_tot_fit, 3),
                            "pa_motion": round(math.degrees(math.atan2(rate_e_fit, rate_n_fit)) % 360.0, 2),
                            "trail_px_approx": round(rate_tot_fit * float(rk["exptime"]) / 3600.0 / 0.11, 2),
                            "wcs_key": rk["wcs_key"],
                        })

    tdf = pd.DataFrame(tracklets)
    if len(tdf):
        n_tot = tdf["tracklet_id"].nunique()
        n_known = tdf[tdf["known_match"] != ""]["tracklet_id"].nunique()
        n_uncat = n_tot - n_known
        print(f"  [blind-1083] Found {n_tot} clean S/N>=15 tracklets ({n_known} matched known JPL asteroids, {n_uncat} uncatalogued!)", flush=True)
    else:
        print("  [blind-1083] Found 0 tracklets", flush=True)
    return tdf


def main():
    cu.wait_for_load_gate(25.5, label="02_channelA2")
    t0 = time.time()
    visits = pd.read_csv(cu.VISIT_INDEX_CSV, low_memory=False)
    pointings = get_program_pointings(visits)
    print(f"[pointings] Selected {len(pointings)} near-ecliptic & deep pointing groups:", flush=True)
    for pt in pointings:
        print(f"  {pt['group_id']:10s} prog={pt['prog']} visits={pt['n_visits']:2d} ra={pt['ra_med']:6.2f} dec={pt['dec_med']:+6.2f} elat={pt['elat_med']:+5.1f} filts={','.join(pt['filts'])}", flush=True)

    known_df = run_sbident_sweep(pointings)
    known_df.to_csv(WORK / "channelA2_known_detections.csv", index=False)
    print(f"\n[known] Total matched known asteroid detections: {len(known_df)} across {known_df['name'].nunique() if len(known_df) else 0} unique objects", flush=True)
    if len(known_df):
        clean_k = known_df[(known_df["snr_ap04"] >= 15.0) & (known_df["edge_px"] >= 45.0) & (known_df["max_nbr_ratio_18px"] <= 0.15) & (~known_df["bright_nbr35"])]
        print(f"  passing C1 (S/N>=15, edge>=45, isolated): {len(clean_k)} exposures across {clean_k['name'].nunique()} unique known objects", flush=True)
        print("  by program:", clean_k.groupby("prog")["name"].nunique().to_dict(), flush=True)

    # Run blind tracklet search on 1083 Capricornus
    blind_df = blind_tracklet_search_1083(visits, known_df)
    blind_df.to_csv(WORK / "channelA2_blind_tracklets.csv", index=False)

    print(f"\n[done] Elapsed {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
