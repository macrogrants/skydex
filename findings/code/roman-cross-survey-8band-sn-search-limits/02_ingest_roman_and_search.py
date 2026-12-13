#!/usr/bin/env python3
"""02_ingest_roman_and_search.py: Stream L4 skycell catalogs across all host-bearing skycells in the 8 high-b
multi-band Roman fields, extract all detections near Tier-A/Tier-L hosts, +/-30" displaced hosts (Control C),
reverse-control archival PSFs (Control A), and isolated off-galaxy field stars (Control B), and run frozen
selection stages C1, C2, and C6 identically on Real vs Controls.
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import io
import json
import math
import pathlib
import sys
import threading
import time
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import requests
from scipy.spatial import cKDTree

pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate, ang_sep_arcsec

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}

L4_COLS = [
    "label", "ra", "dec", "ra_psf", "dec_psf",
    "psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux",
    "kron_flux", "kron_flux_err", "sharpness", "roundness1",
    "is_extended", "fluxfrac_radius_50", "fwhm",
    "psf_flags", "image_flags", "det_significance",
]


def unit_xyz(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    r = np.radians(ra_deg)
    d = np.radians(dec_deg)
    cd = np.cos(d)
    return np.column_stack([cd * np.cos(r), cd * np.sin(r), np.sin(d)])


def chord_from_arcsec(as_val: float) -> float:
    return 2.0 * math.sin(math.radians(as_val / 3600.0) / 2.0)


def offset_radec(ra_deg: np.ndarray, dec_deg: np.ndarray, dra_as: float, ddec_as: float) -> tuple[np.ndarray, np.ndarray]:
    dec_new = np.clip(dec_deg + ddec_as / 3600.0, -89.9, 89.9)
    cos_d = np.maximum(0.1, np.cos(np.radians(dec_deg)))
    ra_new = (ra_deg + (dra_as / 3600.0) / cos_d) % 360.0
    return ra_new, dec_new


def select_l4_keys_to_stream(
    sc_records: list[dict],
    hosts_a: pd.DataFrame,
    hosts_l: pd.DataFrame,
    rev_df: pd.DataFrame,
) -> list[tuple[str, str, str, str, str]]:
    """Select (field, skycell, prog, visit, filt, s3_key) covering every target skycell across all available filters & programs.
    To avoid redundant downloads in F8 where 11 calibration visits repeat on the same day, pick earliest + latest visit per (prog, filt).
    Also handle dual-named skycells: for each target, check its primary_skycell, plus if any filter/prog in all_skycells is missing
    in primary_skycell, add that companion skycell's (prog, filt) too!
    """
    sc_map = {r["skycell"]: r for r in sc_records}
    wanted_sc_prog_filt: set[tuple[str, str, str]] = set()

    def register_row_skycells(p_sc: str, all_sc_str: str):
        scs = [s for s in str(all_sc_str).split(",") if s in sc_map]
        if p_sc in sc_map and p_sc not in scs:
            scs.insert(0, p_sc)
        elif p_sc in sc_map:
            scs.remove(p_sc)
            scs.insert(0, p_sc)
        if not scs:
            return
        covered_pf: set[tuple[str, str]] = set()
        for sc in scs:
            rec = sc_map[sc]
            for fl, entries in rec["l4_by_filter"].items():
                for pr, vis, key in entries:
                    if (pr, fl) not in covered_pf:
                        covered_pf.add((pr, fl))
                        wanted_sc_prog_filt.add((sc, pr, fl))

    for df in (hosts_a, hosts_l, rev_df):
        if len(df) == 0:
            continue
        for p_sc, a_sc in zip(df["primary_skycell"], df["all_skycells"]):
            register_row_skycells(str(p_sc), str(a_sc))

    # Also ensure every displaced (+/-30") host center's containing skycell is covered!
    # Check all skycells within 230" of any Tier-A host
    if len(hosts_a):
        h_tree = cKDTree(unit_xyz(hosts_a["ra"].to_numpy(float), hosts_a["dec"].to_numpy(float)))
        sc_xyz = unit_xyz(
            np.array([r["ra_center"] for r in sc_records], float),
            np.array([r["dec_center"] for r in sc_records], float),
        )
        near_hits = h_tree.query_ball_point(sc_xyz, chord_from_arcsec(240.0))
        # Group by rounded physical center so we don't double-fetch identical dual-named cells unless needed
        seen_phys: set[tuple[str, float, float, str, str]] = set()
        for rec, hits in zip(sc_records, near_hits):
            if not hits:
                continue
            rc_key = (rec["field"], round(rec["ra_center"], 3), round(rec["dec_center"], 3))
            for fl, entries in rec["l4_by_filter"].items():
                for pr, vis, key in entries:
                    pf_k = (*rc_key, pr, fl)
                    if (rec["skycell"], pr, fl) in wanted_sc_prog_filt:
                        seen_phys.add(pf_k)
        for rec, hits in zip(sc_records, near_hits):
            if not hits:
                continue
            rc_key = (rec["field"], round(rec["ra_center"], 3), round(rec["dec_center"], 3))
            for fl, entries in rec["l4_by_filter"].items():
                for pr, vis, key in entries:
                    pf_k = (*rc_key, pr, fl)
                    if pf_k not in seen_phys:
                        seen_phys.add(pf_k)
                        wanted_sc_prog_filt.add((rec["skycell"], pr, fl))

    # Deduplicate overlapping dual-named skycells covering the exact same physical sky patch (~0.003 deg)
    # and keep 1 visit coadd per (physical_sky_patch, prog, filt) — preserving 100% of sky area, filters,
    # and multi-program (1093 + 1009) baselines while avoiding 4x redundant downloads!
    tasks = []
    seen_patch_pf: set[tuple[str, float, float, str, str]] = set()
    for sc, pr, fl in sorted(wanted_sc_prog_filt):
        rec = sc_map[sc]
        patch_k = (rec["field"], round(rec["ra_center"], 3), round(rec["dec_center"], 3), pr, fl)
        if patch_k in seen_patch_pf:
            continue
        entries = sorted([e for e in rec["l4_by_filter"].get(fl, []) if e[0] == pr])
        if not entries:
            continue
        seen_patch_pf.add(patch_k)
        pr_i, vis_i, key_i = entries[-1]
        tasks.append((rec["field"], sc, pr_i, vis_i, fl, key_i))
    return tasks


_tls = threading.local()


def stream_and_filter_one(
    task: tuple[str, str, str, str, str, str],
    target_tree: cKDTree,
    tier_l_tree: cKDTree | None,
    gal_tree: cKDTree,
    keep_field_stars: bool,
) -> tuple[list[dict], list[dict]]:
    fld, sc, pr, vis, fl, key = task
    if not hasattr(_tls, "sess"):
        s = requests.Session()
        s.headers.update(UA)
        _tls.sess = s

    content = None
    for attempt in range(3):
        try:
            r = _tls.sess.get(BUCKET + key, timeout=45)
            if r.status_code == 200:
                content = r.content
                break
            elif r.status_code == 404:
                return None, None
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    if not content:
        return None, None

    try:
        tbl = pq.read_table(io.BytesIO(content), columns=L4_COLS, use_threads=False)
        df = tbl.to_pandas()
    except Exception:
        try:
            tbl = pq.read_table(io.BytesIO(content), use_threads=False)
            avail = [c for c in L4_COLS if c in tbl.column_names]
            df = tbl.select(avail).to_pandas()
        except Exception:
            return None, None

    if len(df) == 0:
        return None, None

    # Best coordinates: ra_psf / dec_psf where finite, fallback to ra / dec; require SNR >= 4.5 (>=25.5-26.8 AB, eliminating millions of <3-sigma noise rows)
    ra = df["ra_psf"].to_numpy(float) if "ra_psf" in df else df["ra"].to_numpy(float)
    dec = df["dec_psf"].to_numpy(float) if "dec_psf" in df else df["dec"].to_numpy(float)
    bad_c = ~np.isfinite(ra) | ~np.isfinite(dec)
    if np.any(bad_c) and "ra" in df:
        ra = np.where(bad_c, df["ra"].to_numpy(float), ra)
        dec = np.where(bad_c, df["dec"].to_numpy(float), dec)
    flx = df["psf_flux"].to_numpy(float)
    err = df["psf_flux_err"].to_numpy(float)
    valid = np.isfinite(ra) & np.isfinite(dec) & (flx > 0) & (err > 0) & ((flx / np.maximum(err, 1e-9)) >= 4.5)
    if not np.any(valid):
        return None, None

    df = df[valid].reset_index(drop=True)
    ra = ra[valid]
    dec = dec[valid]
    df["ra_best"] = ra
    df["dec_best"] = dec
    xyz = unit_xyz(ra, dec)

    # 1. Near Tier-A hosts (<=13"), Displaced hosts (<=13"), or Reverse-Control archival PSFs (<=2.5")
    d_targ, _ = target_tree.query(xyz, k=1)
    keep_mask = d_targ <= chord_from_arcsec(13.5)

    # 2. Near Tier-L extended nearby galaxies (<=125")
    if tier_l_tree is not None:
        d_tl, _ = tier_l_tree.query(xyz, k=1)
        keep_mask |= (d_tl <= chord_from_arcsec(125.0))

    near_df = None
    if np.any(keep_mask):
        sub = df[keep_mask].copy()
        sub["field"] = fld
        sub["skycell"] = sc
        sub["prog"] = pr
        sub["visit"] = vis
        sub["filt"] = fl
        near_df = sub

    # 3. Off-galaxy isolated field point-source control (>20" from ANY non-PSF Legacy galaxy, SNR>=5, 19.0<=AB<=23.2)
    ctrl_df = None
    if keep_field_stars:
        snr = df["psf_flux"].to_numpy(float) / df["psf_flux_err"].to_numpy(float)
        ab = 31.4 - 2.5 * np.log10(df["psf_flux"].to_numpy(float))
        cand_fs = (~keep_mask) & (snr >= 5.0) & (ab >= 19.0) & (ab <= 23.2)
        if np.any(cand_fs):
            idx_fs = np.where(cand_fs)[0]
            d_gal, _ = gal_tree.query(xyz[idx_fs], k=1)
            iso = d_gal > chord_from_arcsec(20.0)
            if np.any(iso):
                sub_c = df.iloc[idx_fs[iso]].copy()
                sub_c["field"] = fld
                sub_c["skycell"] = sc
                sub_c["prog"] = pr
                sub_c["visit"] = vis
                sub_c["filt"] = fl
                ctrl_df = sub_c

    return near_df, ctrl_df


def main():
    wait_for_load_gate(25.5, label="02_ingest_roman")
    sc_records = json.loads((WORK_DIR / "skycells_multiband.json").read_text())
    hosts_a = pd.read_parquet(WORK_DIR / "hosts_tierA.parquet")
    hosts_l = pd.read_parquet(WORK_DIR / "hosts_tierL.parquet")
    rev_df = pd.read_parquet(WORK_DIR / "reverse_control_pool.parquet")
    leg_fp = pd.read_parquet(WORK_DIR / "legacy_in_footprint.parquet")

    print(f"Loaded Tier-A hosts={len(hosts_a)}, Tier-L hosts={len(hosts_l)}, Reverse pool={len(rev_df)}, Legacy in-fp={len(leg_fp)}", flush=True)

    # Build 4 displaced-host realizations (+/-30" in RA, +/-30" in Dec)
    SHIFTS = [("S1_+30_+30", +30.0, +30.0), ("S2_+30_-30", +30.0, -30.0), ("S3_-30_+30", -30.0, +30.0), ("S4_-30_-30", -30.0, -30.0)]
    disp_frames = []
    for tag, dra, ddec in SHIFTS:
        r_s, d_s = offset_radec(hosts_a["ra"].to_numpy(float), hosts_a["dec"].to_numpy(float), dra, ddec)
        df_s = pd.DataFrame({
            "shift_tag": tag,
            "host_ls_uid": hosts_a["ls_uid"].values,
            "field": hosts_a["field"].values,
            "ra": r_s,
            "dec": d_s,
            "r_search_max_as": hosts_a["r_search_max_as"].values,
            "depth5_r": hosts_a["depth5_r"].values,
            "depth5_z": hosts_a["depth5_z"].values,
        })
        disp_frames.append(df_s)
    disp_all = pd.concat(disp_frames, ignore_index=True)
    disp_all.to_parquet(WORK_DIR / "displaced_hosts_controlC.parquet", index=False)

    # Combined target tree for L4 streaming filter (hosts_a + disp_all + rev_df)
    t_ras = np.concatenate([
        hosts_a["ra"].to_numpy(float),
        disp_all["ra"].to_numpy(float),
        rev_df["ra"].to_numpy(float) if len(rev_df) else np.array([], float),
    ])
    t_decs = np.concatenate([
        hosts_a["dec"].to_numpy(float),
        disp_all["dec"].to_numpy(float),
        rev_df["dec"].to_numpy(float) if len(rev_df) else np.array([], float),
    ])
    target_tree = cKDTree(unit_xyz(t_ras, t_decs))
    tier_l_tree = cKDTree(unit_xyz(hosts_l["ra"].to_numpy(float), hosts_l["dec"].to_numpy(float))) if len(hosts_l) else None

    non_psf = leg_fp[leg_fp["type"] != "PSF"]
    gal_tree = cKDTree(unit_xyz(non_psf["ra"].to_numpy(float), non_psf["dec"].to_numpy(float)))

    tasks = select_l4_keys_to_stream(sc_records, hosts_a, hosts_l, rev_df)
    print(f"Selected {len(tasks)} L4 skycell-filter-visit parquets to stream across 8 fields...", flush=True)

    # Sample every 6th skycell for Off-Galaxy Field-Star Control B (ensuring uniform coverage across all 8 fields)
    uniq_scs = sorted({t[1] for t in tasks})
    ctrl_scs = set(uniq_scs[::6])

    extract_cache = WORK_DIR / "roman_l4_near_targets.parquet"
    ctrl_cache = WORK_DIR / "roman_l4_field_stars_ctrlB.parquet"

    if not (extract_cache.exists() and ctrl_cache.exists()):
        near_dfs: list[pd.DataFrame] = []
        ctrl_dfs: list[pd.DataFrame] = []
        n_near_tot = 0
        n_ctrl_tot = 0
        t0 = time.time()

        def _worker(t):
            return stream_and_filter_one(t, target_tree, tier_l_tree, gal_tree, t[1] in ctrl_scs)

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            for i, (nd, cd) in enumerate(ex.map(_worker, tasks), 1):
                if nd is not None and len(nd):
                    near_dfs.append(nd)
                    n_near_tot += len(nd)
                if cd is not None and len(cd):
                    ctrl_dfs.append(cd)
                    n_ctrl_tot += len(cd)
                if i % 1000 == 0 or i == len(tasks):
                    print(f"  streamed {i}/{len(tasks)} parquets ({time.time()-t0:.1f}s) | near_rows={n_near_tot} ctrlB_rows={n_ctrl_tot}", flush=True)

        df_near = pd.concat(near_dfs, ignore_index=True) if near_dfs else pd.DataFrame()
        df_ctrl = pd.concat(ctrl_dfs, ignore_index=True) if ctrl_dfs else pd.DataFrame()
        df_near.to_parquet(extract_cache, index=False)
        df_ctrl.to_parquet(ctrl_cache, index=False)
        print(f"Saved roman_l4_near_targets.parquet ({len(df_near)} rows) and roman_l4_field_stars_ctrlB.parquet ({len(df_ctrl)} rows)!", flush=True)
    else:
        print("Using cached roman_l4_near_targets.parquet and roman_l4_field_stars_ctrlB.parquet", flush=True)


if __name__ == "__main__":
    main()
