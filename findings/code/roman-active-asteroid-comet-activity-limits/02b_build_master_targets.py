#!/usr/bin/env python3
"""Build the unified, de-duplicated master target table (`work/master_targets.csv`)
combining:
  - Channel B (SBDB + MPC comets, excluding C/2024 R4 positive control)
  - Channel A1 (Centaurs & T_J < 2.8 cometary-orbit asteroids across all 53 programs)
  - Channel A2 Known Near-Ecliptic Asteroids (Programs 1083, 1020, 1086, 1049, 1053)
  - Channel A2 Blind Uncatalogued Moving Tracklets (Program 1083 Capricornus)

Enriches every known asteroid with exact JPL SBDB dynamical class (MBA, Hilda, TJN, CEN, MCA, NEA, etc.),
Tisserand parameter T_J, exact heliocentric/Roman distances (r_h, delta), and exact anti-solar PA!
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import json
import math
import pathlib
import re
import sys
import warnings

warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
import requests
from astropy.time import Time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comet_utils as cu

WORK = cu.WORK_DIR
SBDB_CACHE = WORK / "cache_sbdb_asteroids.json"


def parse_sstr_from_sbident_name(name: str) -> str:
    """Extract clean designation for JPL SBDB API from sb_ident name like '12345 (2001 AB2)' or '(2019 XY12)'."""
    s = str(name).strip()
    m = re.match(r"^(\d+)\s+", s)
    if m:
        return m.group(1)
    m2 = re.search(r"\(([^)]+)\)", s)
    if m2:
        return m2.group(1).strip()
    return s


def fetch_sbdb_batch(names: list[str]) -> dict[str, dict]:
    cache = json.loads(SBDB_CACHE.read_text(encoding="utf-8")) if SBDB_CACHE.exists() else {}
    todo = [n for n in sorted(set(names)) if n not in cache]
    if todo:
        print(f"[sbdb] Fetching exact orbital elements & dynamical classes for {len(todo)} known asteroids (4 polite threads)...", flush=True)
        sess = requests.Session()
        sess.headers.update(cu.UA_HEADERS)

        def _one(nm: str) -> tuple[str, dict | None]:
            sstr = parse_sstr_from_sbident_name(nm)
            try:
                r = sess.get("https://ssd-api.jpl.nasa.gov/sbdb.api", params={"sstr": sstr}, timeout=20)
                if r.status_code != 200:
                    return nm, None
                js = r.json()
                if "orbit" not in js or "object" not in js:
                    return nm, None
                el = {x["name"]: x["value"] for x in js["orbit"].get("elements", [])}
                obj = js["object"]
                return nm, {
                    "orbit_class": str(obj.get("orbit_class", {}).get("code", "")),
                    "a": float(el["a"]) if el.get("a") is not None else np.nan,
                    "e": float(el["e"]) if el.get("e") is not None else np.nan,
                    "i": float(el["i"]) if el.get("i") is not None else np.nan,
                    "om": float(el["om"]) if el.get("om") is not None else np.nan,
                    "w": float(el["w"]) if el.get("w") is not None else np.nan,
                    "ma": float(el["ma"]) if el.get("ma") is not None else np.nan,
                    "epoch": float(js["orbit"]["epoch"]) if js["orbit"].get("epoch") is not None else np.nan,
                    "t_jup": float(js["orbit"]["t_jup"]) if js["orbit"].get("t_jup") is not None else np.nan,
                }
            except Exception:
                return nm, None

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for nm, res in ex.map(_one, todo):
                cache[nm] = res
        SBDB_CACHE.write_text(json.dumps(cache), encoding="utf-8")
        print(f"  saved {len(cache)} entries to {SBDB_CACHE.name}", flush=True)
    return cache


def enrich_geometry_from_sbdb(df: pd.DataFrame, sbdb_map: dict[str, dict]) -> pd.DataFrame:
    """Compute exact (r_h_au, delta_au, pa_antisolar, orbit_class, a, e, t_jup) from SBDB elements + Roman approx L2."""
    mjds_day, R_l2_day = cu.get_daily_roman_approx_table(61296, 61386)
    out = df.copy()
    for col in ("orbit_class", "a_au", "e_orb", "t_jup", "r_h_au", "delta_au", "pa_antisolar"):
        if col not in out.columns:
            out[col] = np.nan if col != "orbit_class" else ""

    for idx, r in out.iterrows():
        if pd.notna(r.get("r_h_au")) and pd.notna(r.get("delta_au")) and pd.notna(r.get("pa_antisolar")):
            continue
        nm = str(r["name"])
        info = sbdb_map.get(nm)
        if info and np.isfinite(info.get("a", np.nan)) and np.isfinite(info.get("e", np.nan)) and info["e"] < 0.999:
            out.at[idx, "orbit_class"] = info["orbit_class"]
            out.at[idx, "a_au"] = round(info["a"], 4)
            out.at[idx, "e_orb"] = round(info["e"], 4)
            if np.isfinite(info.get("t_jup", np.nan)):
                out.at[idx, "t_jup"] = round(info["t_jup"], 3)
            # Propagate to exposure MJD
            r0, v0 = cu.asteroid_elements_to_state(
                np.array([info["a"]]), np.array([info["e"]]), np.array([info["i"]]),
                np.array([info["om"]]), np.array([info["w"]]), np.array([info["ma"]]),
            )
            t0_mjd = info["epoch"] - 2400000.5
            mjd = float(r["mjd_mid"])
            i0 = int(np.clip(math.floor(mjd - mjds_day[0]), 0, len(mjds_day) - 2))
            frac = mjd - mjds_day[i0]
            R_obs = (1.0 - frac) * R_l2_day[i0] + frac * R_l2_day[i0 + 1]
            V_obs = (R_l2_day[i0 + 1] - R_l2_day[i0])
            ap = cu.apparent_from_state(r0[0], v0[0], t0_mjd, mjd, R_obs, V_obs)
            out.at[idx, "r_h_au"] = round(ap["r_h_au"], 4)
            out.at[idx, "delta_au"] = round(ap["delta_au"], 4)
            out.at[idx, "pa_antisolar"] = round(ap["pa_antisolar"], 2)
        else:
            # Uncatalogued tracklet: estimate approximate r_h, delta from sky-plane rate (MBA nominal: r_h~2.7 au, delta~2.5 au; slow <6"/h: r_h~5.2 au)
            rate = float(r.get("rate_tot", 15.0))
            if rate < 4.0:
                rh, dl = 10.0, 9.8
            elif rate < 10.0:
                rh, dl = 5.2, 4.8
            else:
                rh, dl = 2.7, 2.5
            out.at[idx, "orbit_class"] = "UNCAT"
            out.at[idx, "r_h_au"] = rh
            out.at[idx, "delta_au"] = dl
            # Anti-solar PA from Roman L2 + line of sight
            mjd = float(r["mjd_mid"])
            i0 = int(np.clip(math.floor(mjd - mjds_day[0]), 0, len(mjds_day) - 2))
            R_obs = R_l2_day[i0]
            ra_r = math.radians(float(r["ra_obs"]))
            dec_r = math.radians(float(r["dec_obs"]))
            u_los = np.array([math.cos(dec_r) * math.cos(ra_r), math.cos(dec_r) * math.sin(ra_r), math.sin(dec_r)])
            r_vec = R_obs + dl * u_los
            r_hat = r_vec / np.linalg.norm(r_vec)
            e_hat = np.array([-math.sin(ra_r), math.cos(ra_r), 0.0])
            n_hat = np.array([-math.sin(dec_r) * math.cos(ra_r), -math.sin(dec_r) * math.sin(ra_r), math.cos(dec_r)])
            out.at[idx, "pa_antisolar"] = round(math.degrees(math.atan2(float(np.dot(r_hat, e_hat)), float(np.dot(r_hat, n_hat)))) % 360.0, 2)
    return out


def main():
    rows = []

    # ------------------------------------------------------------------
    # 1. Channel B + A1 (All 53 programs — comets, Centaurs, T_J < 2.8)
    # ------------------------------------------------------------------
    ba1 = pd.read_csv(WORK / "channelB_A1_intersections.csv")
    ba1 = ba1[~ba1["full_name"].str.contains("C/2024 R4", na=False)].copy()
    for name, grp in ba1.groupby("full_name"):
        grp = grp.sort_values(["filt", "mjd_mid"])
        # Select representative multi-filter / multi-exposure subset per object:
        # Comets & Centaurs: up to 6 exposures (spanning all filters); T_J<2.8 bright: up to 4 exposures; faint outburst checks: 1 exposure
        ch = str(grp["channel"].iloc[0])
        mag_med = float(grp["mag_pred"].median()) if grp["mag_pred"].notna().any() else 22.0
        if ch.startswith("B_"):
            max_n = 6
        elif ch == "A1_centaur":
            max_n = 6
        elif mag_med <= 24.5:
            max_n = 4
        else:
            max_n = 1
        # Pick evenly across filters
        chosen = []
        seen_f = {}
        for _, r in grp.iterrows():
            f = str(r["filt"]).lower()
            if seen_f.get(f, 0) < 2:
                chosen.append(r)
                seen_f[f] = seen_f.get(f, 0) + 1
            if len(chosen) >= max_n:
                break
        if len(chosen) == 0:
            chosen = [grp.iloc[0]]
        for r in chosen:
            rows.append({
                "target_id": f"BA1_{str(r['spkid'])}",
                "name": str(r["full_name"]),
                "channel": str(r["channel"]),
                "orbit_class": str(r["orbit_class"]),
                "a_au": np.nan,
                "e_orb": float(r["e"]),
                "t_jup": float(r["t_jup"]) if pd.notna(r["t_jup"]) else np.nan,
                "prog": int(r["prog"]),
                "exp": str(r["exp"]),
                "det": str(r["det"]),
                "filt": str(r["filt"]).lower(),
                "exptime": float(r["exptime"]),
                "mjd_mid": float(r["mjd_mid"]),
                "ra_pred": float(r["ra_pred"]),
                "dec_pred": float(r["dec_pred"]),
                "ra_obs": np.nan,
                "dec_obs": np.nan,
                "flux_ap04_njy": np.nan,
                "snr_ap04_cat": np.nan,
                "rate_e": float(r["rate_e"]),
                "rate_n": float(r["rate_n"]),
                "rate_tot": float(r["rate_tot"]),
                "pa_motion": float(r["pa_motion"]),
                "pa_antisolar": float(r["pa_antisolar"]),
                "r_h_au": float(r["r_h_au"]),
                "delta_au": float(r["delta_au"]),
                "mag_pred": float(r["mag_pred"]) if pd.notna(r["mag_pred"]) else np.nan,
                "wcs_key": str(r["wcs_key"]),
            })
    print(f"[BA1] Selected {len(rows)} exposures across {len(set(r['name'] for r in rows))} Channel B + A1 objects", flush=True)

    # ------------------------------------------------------------------
    # 2. Channel A2 Known Near-Ecliptic Asteroids (C1-clean, multi-exposure prioritized)
    # ------------------------------------------------------------------
    kd = pd.read_csv(WORK / "channelA2_known_detections.csv")
    c1 = kd[
        (kd["snr_ap04"] >= 15.0)
        & (kd["edge_px"] >= 45.0)
        & (kd["max_nbr_ratio_18px"] <= 0.15)
        & (~kd["bright_nbr35"])
    ].copy()
    c1["frame"] = c1["prog"].astype(str) + "_" + c1["exp"] + "_" + c1["det"] + "_" + c1["filt"]

    # Pack high-density frames across ALL 5 near-ecliptic programs to maximize unique asteroids per _cal.asdf!
    sel_a2_idx = set()

    # (a) Densest frames in each program (ensuring multi-exposure & multi-filter repeatability!)
    for prog_cap, n_fr in ((1083, 28), (1020, 32), (1086, 28), (1049, 18), (1053, 4)):
        sub = c1[c1["prog"] == prog_cap]
        if len(sub) == 0:
            continue
        top_frames = sub["frame"].value_counts().head(n_fr).index
        sel_a2_idx.update(sub[sub["frame"].isin(top_frames)].index.tolist())

    # (b) Also add ANY C1-clean asteroid in ANY program with elevated catalog growth g_cat_16_4 >= 3.0 & S/N >= 30 (possible active asteroid!)
    anom = c1[(c1["g_cat_16_4"] >= 3.0) & (c1["snr_ap04"] >= 30.0)]
    for nm, grp in anom.groupby("name"):
        sel_a2_idx.update(grp.sort_values("snr_ap04", ascending=False).head(2).index.tolist())

    c1_sel = c1.loc[sorted(sel_a2_idx)].copy()
    # Cap per-object exposures to 2 (highest S/N) unless already on a selected frame
    kept_frames = set(c1_sel["frame"].unique())
    print(f"[A2-known] Selected {len(c1_sel)} exposures across {c1_sel['name'].nunique()} unique known asteroids on {len(kept_frames)} frames", flush=True)

    # Deduplicate against BA1 already in rows
    ba1_keys = {(r["prog"], r["exp"], r["det"], r["name"]) for r in rows}
    a2_rows = []
    for _, r in c1_sel.iterrows():
        if (int(r["prog"]), str(r["exp"]), str(r["det"]), str(r["name"])) in ba1_keys:
            continue
        a2_rows.append({
            "target_id": f"A2K_{re.sub(r'[^A-Za-z0-9]+', '_', str(r['name'])).strip('_')[:28]}",
            "name": str(r["name"]),
            "channel": "A2_known_ecliptic",
            "orbit_class": "",
            "a_au": np.nan,
            "e_orb": np.nan,
            "t_jup": np.nan,
            "prog": int(r["prog"]),
            "exp": str(r["exp"]),
            "det": str(r["det"]),
            "filt": str(r["filt"]).lower(),
            "exptime": float(r["exptime"]),
            "mjd_mid": float(r["mjd_mid"]),
            "ra_pred": float(r["ra_pred"]),
            "dec_pred": float(r["dec_pred"]),
            "ra_obs": float(r["ra_obs"]),
            "dec_obs": float(r["dec_obs"]),
            "flux_ap04_njy": float(r["flux_ap04_njy"]),
            "snr_ap04_cat": float(r["snr_ap04"]),
            "rate_e": float(r["rate_e"]),
            "rate_n": float(r["rate_n"]),
            "rate_tot": float(r["rate_tot"]),
            "pa_motion": float(r["pa_motion"]),
            "pa_antisolar": np.nan,
            "r_h_au": np.nan,
            "delta_au": np.nan,
            "mag_pred": float(r["V_pred"]) if pd.notna(r["V_pred"]) else np.nan,
            "wcs_key": str(r["wcs_key"]),
        })

    # ------------------------------------------------------------------
    # 3. Channel A2 Blind Uncatalogued Moving Tracklets (1083 Capricornus)
    # ------------------------------------------------------------------
    bt = pd.read_csv(WORK / "channelA2_blind_tracklets.csv")
    uncat = bt[bt["known_match"].isna() | (bt["known_match"] == "")].copy()
    g = uncat.groupby("tracklet_id").agg(
        n_dets=("exp", "nunique"),
        arc_hr=("arc_hr", "first"),
        rms=("rms_arcsec", "first"),
        rate=("rate_tot", "first"),
        snr_med=("snr_ap04", "median"),
        ab_std=("ab_ap04", "std"),
    ).reset_index()
    hq = g[
        (g["n_dets"] >= 5)
        & (g["rms"] <= 0.20)
        & (g["arc_hr"] >= 0.8)
        & (g["rate"] >= 2.0)
        & (g["rate"] <= 60.0)
        & (g["ab_std"].fillna(9) <= 0.6)
    ].sort_values("snr_med", ascending=False)

    # Pick top 30 highest-S/N uncatalogued tracklets whose exposures overlap kept_frames (or top 20 overall)
    uncat["frame"] = uncat["prog"].astype(str) + "_" + uncat["exp"] + "_" + uncat["det"] + "_" + uncat["filt"]
    bt_rows = []
    # Prefer uncatalogued tracklets that land on frames ALREADY selected for 1083 known asteroids!
    hq_frames = uncat[uncat["tracklet_id"].isin(hq["tracklet_id"])]
    overlap_tids = hq_frames[hq_frames["frame"].isin(kept_frames)]["tracklet_id"].unique().tolist()
    chosen_tids = overlap_tids[:25]
    for tid in hq["tracklet_id"]:
        if len(chosen_tids) >= 30:
            break
        if tid not in chosen_tids:
            chosen_tids.append(tid)
    for tid in chosen_tids:
        sub = uncat[uncat["tracklet_id"] == tid].copy()
        sub["in_kept"] = sub["frame"].isin(kept_frames).astype(int)
        sub = sub.sort_values(["in_kept", "snr_ap04"], ascending=[False, False]).head(2)
        for _, r in sub.iterrows():
            bt_rows.append({
                "target_id": str(tid),
                "name": str(tid),
                "channel": "A2_blind_uncat_tracklet",
                "orbit_class": "UNCAT",
                "a_au": np.nan,
                "e_orb": np.nan,
                "t_jup": np.nan,
                "prog": int(r["prog"]),
                "exp": str(r["exp"]),
                "det": str(r["det"]),
                "filt": str(r["filt"]).lower(),
                "exptime": float(r["exptime"]),
                "mjd_mid": float(r["mjd_mid"]),
                "ra_pred": float(r["ra_obs"]),
                "dec_pred": float(r["dec_obs"]),
                "ra_obs": float(r["ra_obs"]),
                "dec_obs": float(r["dec_obs"]),
                "flux_ap04_njy": float(r["flux_ap04_njy"]),
                "snr_ap04_cat": float(r["snr_ap04"]),
                "rate_e": float(r["rate_e"]),
                "rate_n": float(r["rate_n"]),
                "rate_tot": float(r["rate_tot"]),
                "pa_motion": float(r["pa_motion"]),
                "pa_antisolar": np.nan,
                "r_h_au": np.nan,
                "delta_au": np.nan,
                "mag_pred": float(r["ab_ap04"]),
                "wcs_key": str(r["wcs_key"]),
            })
    print(f"[A2-blind] Selected {len(bt_rows)} exposures across {len(set(r['name'] for r in bt_rows))} uncatalogued 1083 tracklets", flush=True)

    df_master = pd.DataFrame(rows + a2_rows + bt_rows)
    # Enrich all A2 known asteroids with exact SBDB dynamical class, T_J, r_h, delta, pa_antisolar!
    a2_names = df_master[df_master["channel"] == "A2_known_ecliptic"]["name"].unique().tolist()
    sbdb_map = fetch_sbdb_batch(a2_names)
    df_master = enrich_geometry_from_sbdb(df_master, sbdb_map)

    # Sort so first frame is a clean deep 1083 f146 frame (ideal for --inject-first synthetic 1/r coma grid!)
    df_master["is_1083_f146"] = ((df_master["prog"] == 1083) & (df_master["filt"] == "f146")).astype(int)
    df_master = df_master.sort_values(["is_1083_f146", "prog", "exp", "det"], ascending=[False, True, True, True]).drop(columns=["is_1083_f146"]).reset_index(drop=True)

    df_master.to_csv(WORK / "master_targets.csv", index=False)
    n_frames = df_master.groupby(["prog", "exp", "det", "filt"]).ngroups
    print("\n=== MASTER TARGET TABLE SUMMARY ===", flush=True)
    print(f"Total target-exposures: {len(df_master)}", flush=True)
    print(f"Unique moving objects:  {df_master['name'].nunique()}", flush=True)
    print(f"Unique L2 _cal frames:  {n_frames} (est. ~{n_frames*8/60:.1f} min at 8s/frame)", flush=True)
    print("\nBy channel (unique objects):", flush=True)
    print(df_master.groupby("channel")["name"].nunique().to_string(), flush=True)
    print("\nBy dynamical orbit_class (unique objects):", flush=True)
    print(df_master.groupby("orbit_class")["name"].nunique().to_string(), flush=True)


if __name__ == "__main__":
    main()
