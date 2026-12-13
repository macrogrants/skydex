#!/usr/bin/env python3
"""Channel B (Complete JPL SBDB + Live MPC Comet & Interstellar Object Sweep)
and Channel A1 (All Centaurs, Known Active Asteroids/MBCs, & T_J < 2.8 Cometary Asteroids)
across ALL 53 public Roman Space Telescope commissioning programs.

Uses exact Roman L2 observer states from L2 _wcs.asdf ephemerides + JPL Horizons verification.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import sys
import time
import warnings

warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
import requests
from astropy.time import Time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comet_utils as cu

WORK = cu.WORK_DIR
WCS_CACHE = WORK / "wcs_cache"
WCS_CACHE.mkdir(parents=True, exist_ok=True)

# Well-known active asteroids / main-belt comets (especially those with T_J > 2.8 in the main belt)
KNOWN_ACTIVE_ASTEROIDS_PDES = [
    "3200", "6478", "596", "493", "62412", "101955", "2201", "4015",
    "7968", "118401", "300163", "323137", "248370", "588045", "551023",
    "2060", "60558", "10199", "52872", "5145", "8405", "32511", "15504", "5335",
    "427", "1999 RE70", "2005 QN173", "2006 VW139", "2008 R1", "2010 A2",
    "2010 R2", "2012 T1", "2013 P5", "2013 R3", "2015 FW412", "2015 VA108",
    "2016 G1", "2016 J1", "2017 S5", "2018 P3", "2019 A4", "2019 A3",
    "2020 O1", "2021 A5", "2021 H4", "2022 R5", "2023 JN16",
]


def fetch_mpc_cometels() -> pathlib.Path:
    out_p = WORK / "mpc_cometels_live.txt"
    if not out_p.exists():
        r = requests.get("https://minorplanetcenter.net/iau/MPCORB/CometEls.txt", headers=cu.UA_HEADERS, timeout=60)
        r.raise_for_status()
        out_p.write_text(r.text, encoding="utf-8")
    return out_p


def fetch_sbdb_catalog(cache_name: str, params: dict) -> pd.DataFrame:
    cache_p = WORK / f"{cache_name}.parquet"
    if cache_p.exists():
        return pd.read_parquet(cache_p)
    print(f"[fetch] Querying JPL SBDB: {cache_name} ...", flush=True)
    r = requests.get("https://ssd-api.jpl.nasa.gov/sbdb_query.api", params=params, headers=cu.UA_HEADERS, timeout=180)
    r.raise_for_status()
    js = r.json()
    fields = js["fields"]
    df = pd.DataFrame(js["data"], columns=fields)
    df.to_parquet(cache_p, index=False)
    print(f"  -> {len(df)} rows saved to {cache_p.name}", flush=True)
    return df


def build_target_catalog() -> pd.DataFrame:
    """Build unified catalog of:
      - ALL JPL SBDB comets (sb-kind=c)
      - ALL JPL SBDB Centaurs (class=CEN) & hyperbolic asteroids (e>=1.0)
      - ALL JPL SBDB cometary-orbit asteroids (T_J < 2.8)
      - Explicit known Main-Belt Active Asteroids / MBCs (including T_J >= 2.8)
    """
    # 1. All SBDB comets
    df_c = fetch_sbdb_catalog(
        "sbdb_all_comets",
        {
            "fields": "spkid,full_name,pdes,class,e,a,q,i,om,w,tp,ma,epoch,H,M1,K1,first_obs,last_obs,t_jup",
            "sb-kind": "c",
        },
    )
    df_c["channel"] = "B_sbdb_comet"
    # Tag 2024-2026 & hyperbolic/ISO specifically
    is_2426 = df_c["first_obs"].fillna("").astype(str) >= "2024-01-01"
    is_hyp = pd.to_numeric(df_c["e"], errors="coerce") >= 1.0
    df_c.loc[is_2426, "channel"] = "B_comet_2024_2026"
    df_c.loc[is_hyp, "channel"] = "B_comet_hyperbolic_ISO"
    df_c.loc[is_2426 & is_hyp, "channel"] = "B_comet_2024_2026_HYP"

    # 2. All Centaurs + T_J < 2.8 cometary-orbit asteroids + hyperbolic asteroids
    df_a = fetch_sbdb_catalog(
        "sbdb_centaur_tj28",
        {
            "fields": "spkid,full_name,pdes,class,e,a,q,i,om,w,tp,ma,epoch,H,first_obs,last_obs,t_jup",
            "sb-kind": "a",
            "sb-cdata": json.dumps({"OR": ["t_jup|LT|2.8", "e|GE|1.0", "class|EQ|CEN"]}),
        },
    )
    df_a["M1"] = np.nan
    df_a["K1"] = np.nan
    df_a["channel"] = np.where(df_a["class"] == "CEN", "A1_centaur", "A1_cometary_ast_TJ28")
    df_a.loc[pd.to_numeric(df_a["e"], errors="coerce") >= 1.0, "channel"] = "B_asteroid_HYP_ISO"

    # 3. Explicit known Main-Belt Active Asteroids / MBCs (some have T_J > 2.8)
    mbc_cache = WORK / "sbdb_known_mbcs.parquet"
    if mbc_cache.exists():
        df_mbc = pd.read_parquet(mbc_cache)
    else:
        rows = []
        for pdes in KNOWN_ACTIVE_ASTEROIDS_PDES:
            try:
                r = requests.get(
                    "https://ssd-api.jpl.nasa.gov/sbdb.api",
                    params={"sstr": pdes},
                    headers=cu.UA_HEADERS,
                    timeout=20,
                )
                if r.status_code != 200:
                    continue
                js = r.json()
                if "orbit" not in js or "object" not in js:
                    continue
                el = {x["name"]: x["value"] for x in js["orbit"].get("elements", [])}
                obj = js["object"]
                rows.append({
                    "spkid": str(obj.get("spkid", "")),
                    "full_name": str(obj.get("fullname", pdes)).strip(),
                    "pdes": str(obj.get("des", pdes)).strip(),
                    "class": str(obj.get("orbit_class", {}).get("code", "")),
                    "e": el.get("e"), "a": el.get("a"), "q": el.get("q"),
                    "i": el.get("i"), "om": el.get("om"), "w": el.get("w"),
                    "tp": el.get("tp"), "ma": el.get("ma"),
                    "epoch": js["orbit"].get("epoch"),
                    "H": None, "M1": None, "K1": None,
                    "first_obs": js["orbit"].get("first_obs"),
                    "last_obs": js["orbit"].get("last_obs"),
                    "t_jup": js["orbit"].get("t_jup"),
                    "channel": "A1_known_MBC_AA",
                })
            except Exception:
                continue
        df_mbc = pd.DataFrame(rows)
        df_mbc.to_parquet(mbc_cache, index=False)
        print(f"  -> {len(df_mbc)} known MBC/Active Asteroids fetched", flush=True)

    # Combine & deduplicate by spkid (keep more specific channel label)
    df_all = pd.concat([df_mbc, df_c, df_a], ignore_index=True)
    for col in ("e", "a", "q", "i", "om", "w", "tp", "ma", "epoch", "H", "M1", "K1", "t_jup"):
        df_all[col] = pd.to_numeric(df_all[col], errors="coerce")
    for col in ("spkid", "full_name", "pdes", "class", "first_obs", "last_obs", "channel"):
        df_all[col] = df_all[col].fillna("").astype(str).str.strip()
    df_all = df_all.drop_duplicates(subset=["spkid"], keep="first").reset_index(drop=True)
    # Require valid orbital elements
    valid = (
        df_all["q"].notna() & (df_all["q"] > 0)
        & df_all["e"].notna() & (df_all["e"] >= 0)
        & df_all["i"].notna() & df_all["om"].notna() & df_all["w"].notna()
        & (df_all["tp"].notna() | (df_all["a"].notna() & df_all["ma"].notna() & df_all["epoch"].notna()))
    )
    df_all = df_all[valid].reset_index(drop=True)
    return df_all


def compute_initial_states(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute (r0, v0, t0_mjd_tdb) for every object in df."""
    n = len(df)
    r0 = np.zeros((n, 3), dtype=float)
    v0 = np.zeros((n, 3), dtype=float)
    t0 = np.zeros(n, dtype=float)

    # Prefer (a, e, i, om, w, ma) at osculating epoch for elliptic orbits with epoch near 2026
    use_ma = df["a"].notna() & (df["e"] < 0.999) & df["ma"].notna() & df["epoch"].notna()
    use_tp = ~use_ma

    if np.any(use_ma):
        sub = df[use_ma]
        r_a, v_a = cu.asteroid_elements_to_state(
            sub["a"].values, sub["e"].values, sub["i"].values,
            sub["om"].values, sub["w"].values, sub["ma"].values,
        )
        r0[use_ma] = r_a
        v0[use_ma] = v_a
        t0[use_ma] = sub["epoch"].values - 2400000.5

    if np.any(use_tp):
        sub = df[use_tp]
        r_c, v_c = cu.elements_to_perihelion_state(
            sub["q"].values, sub["e"].values, sub["i"].values,
            sub["om"].values, sub["w"].values,
        )
        r0[use_tp] = r_c
        v0[use_tp] = v_c
        t0[use_tp] = sub["tp"].values - 2400000.5

    return r0, v0, t0


def screen_all_visits(df: pd.DataFrame, visits: pd.DataFrame, margin_deg: float = 2.0) -> pd.DataFrame:
    """Fast vectorized daily screen of all objects against all Roman WFI_IMAGE visits."""
    mjds_day, R_l2_day = cu.get_daily_roman_approx_table(61296, 61386)
    r0, v0, t0 = compute_initial_states(df)

    # Pre-group visits by rounded integer MJD day (include +-1 day boundary safety!)
    v_df = visits.copy()
    v_df["day"] = np.round(v_df["mjd_mid"].values).astype(int)
    # Unit vectors of visit centers
    ra_v = np.radians(v_df["ra_ref"].values)
    dec_v = np.radians(v_df["dec_ref"].values)
    u_v = np.column_stack([np.cos(dec_v) * np.cos(ra_v), np.cos(dec_v) * np.sin(ra_v), np.sin(dec_v)])

    # Group unique days present in Roman visits
    active_days = sorted(v_df["day"].unique())
    print(f"[screen] Screening {len(df)} objects across {len(active_days)} active Roman days ({len(v_df)} visit-boundary exposures)...", flush=True)

    # Build day -> indices in v_df (include visits within +-0.6 day of day)
    flagged = []
    cos_thresh = math.cos(math.radians(margin_deg))

    # Process in chunks of 2000 objects for low RAM & fast vectorized Kepler
    n_obj = len(df)
    chunk_sz = 2000
    t_start = time.time()
    for d_idx, day in enumerate(active_days):
        # Visit rows within +-0.6 d of this integer MJD
        mask_v = np.abs(v_df["mjd_mid"].values - day) <= 0.65
        if not np.any(mask_v):
            continue
        sub_u_v = u_v[mask_v]
        sub_v_idx = np.where(mask_v)[0]
        # Deduplicate close pointing centers on the same day (save dot-product work, keep mapping)
        R_obs = R_l2_day[int(day - mjds_day[0])]

        for i0 in range(0, n_obj, chunk_sz):
            i1 = min(n_obj, i0 + chunk_sz)
            dt = day - t0[i0:i1]
            # Skip extreme ancient parabolic comets > 200 yrs from perihelion that are > 50 au away? No, propagate all, fast!
            r_b, _ = cu.kepler_vec(r0[i0:i1], v0[i0:i1], dt)
            dvec = r_b - R_obs[None, :]
            delta = np.linalg.norm(dvec, axis=1)
            ok = np.isfinite(delta) & (delta > 1e-4)
            u_b = np.zeros_like(dvec)
            u_b[ok] = dvec[ok] / delta[ok, None]

            # Dot product (chunk, n_vis_today)
            dots = u_b @ sub_u_v.T
            max_dots = np.max(dots, axis=1)
            hit_objs = np.where(ok & (max_dots >= cos_thresh))[0]
            for ho in hit_objs:
                vis_hits = np.where(dots[ho] >= cos_thresh)[0]
                obj_idx = i0 + int(ho)
                for vh in vis_hits:
                    vrow = v_df.iloc[sub_v_idx[vh]]
                    sep_deg = math.degrees(math.acos(min(1.0, max(-1.0, float(dots[ho, vh])))))
                    flagged.append({
                        "obj_idx": obj_idx,
                        "spkid": df.at[obj_idx, "spkid"],
                        "full_name": df.at[obj_idx, "full_name"],
                        "pdes": df.at[obj_idx, "pdes"],
                        "channel": df.at[obj_idx, "channel"],
                        "orbit_class": df.at[obj_idx, "class"],
                        "e": float(df.at[obj_idx, "e"]),
                        "q": float(df.at[obj_idx, "q"]),
                        "t_jup": float(df.at[obj_idx, "t_jup"]) if pd.notna(df.at[obj_idx, "t_jup"]) else np.nan,
                        "H": float(df.at[obj_idx, "H"]) if pd.notna(df.at[obj_idx, "H"]) else np.nan,
                        "M1": float(df.at[obj_idx, "M1"]) if pd.notna(df.at[obj_idx, "M1"]) else np.nan,
                        "K1": float(df.at[obj_idx, "K1"]) if pd.notna(df.at[obj_idx, "K1"]) else np.nan,
                        "first_obs": str(df.at[obj_idx, "first_obs"]),
                        "prog": int(vrow["prog"]),
                        "visit": str(vrow["visit"]),
                        "mjd_visit": float(vrow["mjd_mid"]),
                        "ra_visit": float(vrow["ra_ref"]),
                        "dec_visit": float(vrow["dec_ref"]),
                        "sep_coarse_deg": round(sep_deg, 4),
                        "r_h_approx": round(float(np.linalg.norm(r_b[ho])), 3),
                        "delta_approx": round(float(delta[ho]), 3),
                    })
        if (d_idx + 1) % 15 == 0 or d_idx == len(active_days) - 1:
            print(f"  day {d_idx+1}/{len(active_days)} (MJD {day}) elapsed={time.time()-t_start:.1f}s flagged={len(flagged)}", flush=True)

    fdf = pd.DataFrame(flagged)
    if len(fdf):
        # Deduplicate per (spkid, visit) keeping smallest coarse separation
        fdf = fdf.sort_values("sep_coarse_deg").drop_duplicates(subset=["spkid", "visit"], keep="first").reset_index(drop=True)
    return fdf


def exact_check_flagged(fdf: pd.DataFrame, df_cat: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """For each flagged (object, visit), fetch exact JPL Horizons state & real L2 _wcs.asdf files
    for every exposure & detector in that visit, and test exact s_region polygon containment.
    """
    if len(fdf) == 0:
        return pd.DataFrame(), pd.DataFrame()

    # Pre-filter: first verify exact Horizons separation from visit center (< 0.85 deg, since WFI FoV radius is ~0.43 deg + dither!)
    # Wait: let's keep all with coarse sep < 1.3 deg OR comets/ISOs/MBCs/Centaurs with coarse sep < 2.0 deg
    # Also compute exact Kepler propagation at exact mjd_visit first to prune obvious non-intersections (> 0.9 deg) before Horizons!
    r0, v0, t0 = compute_initial_states(df_cat)
    mjds_day, R_l2_day = cu.get_daily_roman_approx_table(61296, 61386)

    keep_rows = []
    for r in fdf.itertuples():
        oi = int(r.obj_idx)
        mjd = float(r.mjd_visit)
        # Linear interp of approx R_l2
        idx0 = int(np.clip(math.floor(mjd - mjds_day[0]), 0, len(mjds_day) - 2))
        frac = mjd - mjds_day[idx0]
        R_obs = (1.0 - frac) * R_l2_day[idx0] + frac * R_l2_day[idx0 + 1]
        # Light-time corrected two-body at exact mjd
        lt = 0.0
        for _ in range(3):
            rb, vb = cu.kepler_vec(r0[oi : oi + 1], v0[oi : oi + 1], np.array([(mjd - lt) - t0[oi]]))
            dv = rb[0] - R_obs
            delta = float(np.linalg.norm(dv))
            lt = delta / cu.CLIGHT
        u = dv / delta
        ra_p = math.degrees(math.atan2(u[1], u[0])) % 360.0
        dec_p = math.degrees(math.asin(max(-1.0, min(1.0, u[2]))))
        sep_exact_kepler = cu.ang_sep_arcsec(ra_p, dec_p, r.ra_visit, r.dec_visit) / 3600.0
        # Keep anything within 0.60 deg for asteroids (SBDB osculating epoch ~2026 -> <0.02 deg Kepler error),
        # and up to 1.0 deg for comets / ISOs / MBCs / Centaurs!
        thresh = 1.0 if (r.channel.startswith("B_") or r.channel == "A1_known_MBC_AA" or r.channel == "A1_centaur") else 0.55
        if sep_exact_kepler <= thresh:
            d = r._asdict()
            d["sep_kepler_deg"] = round(sep_exact_kepler, 4)
            d["ra_kepler"] = round(ra_p, 6)
            d["dec_kepler"] = round(dec_p, 6)
            keep_rows.append(d)

    kdf = pd.DataFrame(keep_rows)
    print(f"[stage2] Pruned {len(fdf)} coarse flags -> {len(kdf)} tight visit candidates for Horizons + WCS polygon check", flush=True)
    if len(kdf) == 0:
        return pd.DataFrame(), pd.DataFrame()
    kdf.to_csv(WORK / "channelB_A1_stage1_flagged.csv", index=False)

    # Single-pass scan of keys.tsv for ALL unique visits (~3 seconds instead of 790 greps!)
    intersections = []
    nearmisses = []
    unique_visits = set(kdf["visit"].astype(str).unique())
    print(f"[stage2] Single-pass L2 _wcs.asdf key lookup for {len(unique_visits)} unique visits...", flush=True)
    visit_wcs_keys: dict[str, list[str]] = {v: [] for v in unique_visits}
    with open(cu.KEYS_TSV, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if "_wcs.asdf\t" not in line:
                continue
            key = line.split("\t", 1)[0]
            bn = key.rsplit("/", 1)[-1]
            vis = bn.split("_", 1)[0]
            if vis in visit_wcs_keys:
                visit_wcs_keys[vis].append(key)
    n_found_v = sum(1 for v in visit_wcs_keys.values() if v)
    print(f"  matched WCS keys for {n_found_v}/{len(unique_visits)} visits", flush=True)

    # Cache Horizons once per (spkid, rounded_mjd_day) — propagating <= 12h from exact Horizons state is sub-mas accurate!
    hz_day_cache: dict[tuple[str, int], tuple[np.ndarray, np.ndarray, float] | None] = {}
    wcs_meta_mem: dict[str, dict] = {}

    def _get_wcs_meta(s3_key: str) -> dict:
        if s3_key in wcs_meta_mem:
            return wcs_meta_mem[s3_key]
        loc = WCS_CACHE / pathlib.Path(s3_key).name
        cu.fetch_roman_fast(s3_key, loc)
        m = cu.roman_helio_from_wcs(loc)
        wcs_meta_mem[s3_key] = m
        return m

    t_s2 = time.time()
    for idx_row, r in kdf.iterrows():
        if idx_row > 0 and idx_row % 50 == 0:
            print(f"  [stage2] checked {idx_row}/{len(kdf)} candidates, hits={len(intersections)}, elapsed={time.time()-t_s2:.1f}s", flush=True)
        vis = str(r["visit"])
        prog = int(r["prog"])
        wkeys = visit_wcs_keys.get(vis, [])
        if not wkeys:
            continue

        # Skip undetectable ancient pre-2020 comets at r_h > 20 au (mag > 28) and ultra-faint asteroids (mag > 25.2);
        # ALWAYS check ALL 2020-2026 comets, ALL interstellar e > 1.05, ALL known MBCs, and ALL objects with mag <= 25.2!
        is_recent_or_iso = (str(r.get("first_obs", "")) >= "2020-01-01") or (float(r.get("e", 0.0)) > 1.05) or (str(r["channel"]) == "A1_known_MBC_AA")
        if not is_recent_or_iso:
            if str(r["channel"]).startswith("B_") and float(r["r_h_approx"]) > 20.0:
                continue
            if not str(r["channel"]).startswith("B_") and pd.notna(r["H"]) and r["H"] > 0:
                mag_rough = float(r["H"]) + 5.0 * math.log10(max(0.1, float(r["r_h_approx"]) * float(r["delta_approx"])))
                if mag_rough > 24.8:
                    continue

        # First check exact JPL Horizons state at integer MJD day!
        mjd_day_key = int(round(float(r["mjd_visit"])))
        hkey = (str(r["spkid"]), mjd_day_key)
        if hkey not in hz_day_cache:
            mjd_tdb_day = float(Time(mjd_day_key, format="mjd", scale="utc").tdb.mjd)
            desig_q = str(r["pdes"]).strip()
            if str(r["channel"]).startswith("B_") and not any(desig_q.startswith(p) for p in ("C/", "P/", "D/", "A/", "I/")):
                fn = str(r["full_name"]).split("(")[0].strip()
                desig_q = fn if fn else desig_q
            hz = cu.horizons_sun_state(desig_q, mjd_tdb_day)
            if hz is None:
                hz = cu.horizons_sun_state(str(r["spkid"]), mjd_tdb_day)
            hz_day_cache[hkey] = (hz[0], hz[1], mjd_tdb_day) if hz is not None else None

        hz_val = hz_day_cache[hkey]
        if hz_val is not None:
            r_hz, v_hz, t_hz = hz_val
            ephem_src = "horizons"
        else:
            oi = int(r["obj_idx"])
            r_hz, v_hz = r0[oi], v0[oi]
            t_hz = t0[oi]
            ephem_src = "kepler_sbdb"

        # Quick check on wfi01 of first exposure to get exact Roman R_obs and check mosaic distance (< 0.85 deg)
        wfi01_keys = [k for k in wkeys if "_wfi01_" in k]
        probe_key = wfi01_keys[0] if wfi01_keys else wkeys[0]
        try:
            pmeta = _get_wcs_meta(probe_key)
        except Exception as exc:
            print(f"  [warn] failed probe WCS {probe_key}: {exc}", flush=True)
            continue

        ap0 = cu.apparent_from_state(r_hz, v_hz, t_hz, pmeta["mjd_tdb"], pmeta["R_au"], pmeta["V_aud"])
        sep_hz_deg = cu.ang_sep_arcsec(ap0["ra"], ap0["dec"], pmeta["ra_ref"], pmeta["dec_ref"]) / 3600.0
        if sep_hz_deg > 0.85:
            continue

        if sep_hz_deg <= 0.50:
            nearmisses.append({
                "spkid": r["spkid"], "full_name": r["full_name"], "pdes": r["pdes"],
                "channel": r["channel"], "orbit_class": r["orbit_class"],
                "prog": prog, "visit": vis, "mjd_mid": pmeta["mjd_mid"],
                "ra_pred": round(ap0["ra"], 6), "dec_pred": round(ap0["dec"], 6),
                "sep_wfi01_deg": round(sep_hz_deg, 4),
                "r_h_au": round(ap0["r_h_au"], 4), "delta_au": round(ap0["delta_au"], 4),
                "elong_deg": round(ap0["elong_deg"], 2), "ephem_src": ephem_src,
            })

        # Organize visit exposures
        by_exp: dict[str, list[str]] = {}
        for k in wkeys:
            bn = pathlib.Path(k).name
            exp_id = "_".join(bn.split("_")[:2])
            by_exp.setdefault(exp_id, []).append(k)

        exp_ids_sorted = sorted(by_exp.keys())
        # Quick pre-check on first exposure's 18 detectors: if min distance to all 18 detector centers > 0.25 deg, skip rest of visit!
        ek0 = sorted(by_exp[exp_ids_sorted[0]])
        min_det_sep_deg = 99.0
        for k in ek0:
            try:
                m_d = _get_wcs_meta(k)
                d_s = cu.ang_sep_arcsec(ap0["ra"], ap0["dec"], m_d["ra_ref"], m_d["dec_ref"]) / 3600.0
                if d_s < min_det_sep_deg:
                    min_det_sep_deg = d_s
            except Exception:
                continue
        if min_det_sep_deg > 0.25:
            continue

        for exp_id in exp_ids_sorted:
            ekeys_sorted = sorted(by_exp[exp_id])
            try:
                emeta0 = _get_wcs_meta(ekeys_sorted[0])
            except Exception:
                continue
            ap = cu.apparent_from_state(r_hz, v_hz, t_hz, emeta0["mjd_tdb"], emeta0["R_au"], emeta0["V_aud"])
            for k in ekeys_sorted:
                try:
                    meta = _get_wcs_meta(k)
                except Exception:
                    continue
                if cu.ang_sep_arcsec(ap["ra"], ap["dec"], meta["ra_ref"], meta["dec_ref"]) > 550.0:
                    continue
                if cu.point_in_sregion(ap["ra"], ap["dec"], meta["s_region"], margin_arcsec=-5.0):
                    # Estimate rough magnitude
                    mag_est = np.nan
                    if pd.notna(r.get("M1")) and r["M1"] > 0:
                        k1 = float(r["K1"]) if pd.notna(r.get("K1")) else 10.0
                        mag_est = float(r["M1"]) + 5.0 * math.log10(ap["delta_au"]) + k1 * math.log10(ap["r_h_au"])
                    elif pd.notna(r["H"]) and r["H"] > 0:
                        # HG phase law rough estimate
                        mag_est = float(r["H"]) + 5.0 * math.log10(ap["r_h_au"] * ap["delta_au"]) + 0.03 * ap["phase_deg"]
                    intersections.append({
                        "spkid": r["spkid"],
                        "full_name": r["full_name"],
                        "pdes": r["pdes"],
                        "channel": r["channel"],
                        "orbit_class": r["orbit_class"],
                        "e": r["e"],
                        "q": r["q"],
                        "t_jup": r["t_jup"],
                        "first_obs": r["first_obs"],
                        "prog": prog,
                        "visit": vis,
                        "exp": exp_id,
                        "det": meta["det"],
                        "filt": meta["filt"],
                        "exptime": round(meta["exptime"], 2),
                        "mjd_mid": round(meta["mjd_mid"], 7),
                        "t_mid_iso": meta["t_mid_iso"],
                        "ra_pred": round(ap["ra"], 6),
                        "dec_pred": round(ap["dec"], 6),
                        "rate_e": round(ap["rate_e"], 3),
                        "rate_n": round(ap["rate_n"], 3),
                        "rate_tot": round(ap["rate_tot"], 3),
                        "pa_motion": round(ap["pa_motion"], 2),
                        "pa_antisolar": round(ap["pa_antisolar"], 2),
                        "r_h_au": round(ap["r_h_au"], 4),
                        "delta_au": round(ap["delta_au"], 4),
                        "elong_deg": round(ap["elong_deg"], 2),
                        "phase_deg": round(ap["phase_deg"], 2),
                        "mag_pred": round(mag_est, 2) if np.isfinite(mag_est) else np.nan,
                        "ephem_src": ephem_src,
                        "wcs_key": k,
                    })
                    print(
                        f"  [HIT!] {r['full_name']} ({r['channel']}) in prog {prog} {exp_id} {meta['det']} {meta['filt']} "
                        f"r_h={ap['r_h_au']:.2f}au delta={ap['delta_au']:.2f}au mag~{mag_est:.1f} rate={ap['rate_tot']:.1f}\"/h",
                        flush=True,
                    )

    idf = pd.DataFrame(intersections)
    ndf = pd.DataFrame(nearmisses)
    return idf, ndf


def main():
    cu.wait_for_load_gate(25.5, label="01_channelB_A1")
    t0 = time.time()

    # 1. Fetch live MPC CometEls.txt for provenance comparison
    mpc_p = fetch_mpc_cometels()
    n_mpc = len([l for l in mpc_p.read_text(encoding="utf-8").splitlines() if l.strip()])
    print(f"[mpc] Live CometEls.txt: {n_mpc} rows", flush=True)

    # 2. Build complete SBDB comet + Centaur + MBC + T_J<2.8 catalog
    df_cat = build_target_catalog()
    print("[catalog] Channel breakdown:", flush=True)
    print(df_cat["channel"].value_counts().to_string(), flush=True)
    df_cat.to_parquet(WORK / "channelB_A1_catalog.parquet", index=False)

    # 3. Load all Roman WFI_IMAGE visit-boundary exposures across all 53 programs
    visits = pd.read_csv(cu.VISIT_INDEX_CSV, low_memory=False)
    visits = visits[visits["exposure_type"] == "WFI_IMAGE"].reset_index(drop=True)
    print(f"[visits] Loaded {len(visits)} WFI_IMAGE visit-boundary rows across {visits['prog'].nunique()} imaging programs", flush=True)

    # 4. Stage 1 coarse screen
    fdf = screen_all_visits(df_cat, visits, margin_deg=2.0)
    print(f"[stage1] Total flagged (object, visit) pairs: {len(fdf)}", flush=True)

    # 5. Stage 2 exact Horizons + L2 WCS polygon check
    idf, ndf = exact_check_flagged(fdf, df_cat)
    idf.to_csv(WORK / "channelB_A1_intersections.csv", index=False)
    ndf.to_csv(WORK / "channelB_A1_nearmiss.csv", index=False)

    summary = {
        "utc": Time.now().isot,
        "mpc_cometels_rows": n_mpc,
        "total_catalog_objects": len(df_cat),
        "channel_counts": df_cat["channel"].value_counts().to_dict(),
        "roman_wfi_image_visit_rows": len(visits),
        "roman_imaging_programs": int(visits["prog"].nunique()),
        "stage1_flagged_pairs": len(fdf),
        "stage2_exact_intersections": len(idf),
        "stage2_unique_objects_hit": int(idf["spkid"].nunique()) if len(idf) else 0,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (WORK / "channelB_A1_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\n=== CHANNEL B + A1 SUMMARY ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)
    if len(idf):
        print("\nUnique objects intersecting Roman WFI detectors:", flush=True)
        g = idf.groupby(["full_name", "channel", "orbit_class", "prog"]).agg(
            n_exps=("exp", "nunique"),
            filts=("filt", lambda x: ",".join(sorted(set(x)))),
            r_h=("r_h_au", "median"),
            delta=("delta_au", "median"),
            mag=("mag_pred", "median"),
            rate=("rate_tot", "median"),
        ).reset_index()
        print(g.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
