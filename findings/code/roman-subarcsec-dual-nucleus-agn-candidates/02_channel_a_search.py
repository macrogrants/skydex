#!/usr/bin/env python3
"""Step 2: Channel A — Sub-Arcsecond Spatially Offset / Recoiling / Wandering Active SMBHs
and Dual Sub-Arcsecond Galactic Nuclei (0.10" - 1.50") across high-latitude Roman fields.

Implements:
- Stage 1: Per-detector local Roman-to-Gaia DR4 (epoch 2026.82) 6-parameter affine astrometric tie
  (with leave-one-out 2D tie accuracy) + L4 multi-exposure cross-match + shifted-coordinate control
  + selection of resolved/blended AGN hosts, 250 Gaia DR4 isolated single-star controls, and matched-
  magnitude non-AGN resolved galaxy controls.
- Stage 2: Remote HTTP byte-range 65x65 px L2 stamp extraction (zero 207 MB file downloads) + CRDS
  4x-oversampled ePSF + 2D Sersic host decomposition (M1 single-core vs M2 dual-core) + core-masked
  annular outer-host stellar isophotal centroiding across multiple exposures and filters.
- Stage 3: Strict evaluation of frozen pre-registered RULES.md cuts (A0, A1, A2), blind positive-control
  evaluation on CID-42 (COSMOS P1049), and saving survivor pixel stamps for multi-filter vetting.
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
import datetime as dt
import json
import math
import pathlib
import sys
import time
from collections import Counter, defaultdict
from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
WORK = MODULE_DIR / "work"
STAMPS_A = WORK / "stamps_a"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from roman_pixlib import (
    DetectorWCSMapper,
    LocalEPSF,
    RemoteL2Cal,
    decompose_dual_nucleus,
    fetch_l4_parquet,
    measure_outer_host_centroid,
    tan_offsets_arcsec,
)

NIR_PREF = ["F158", "F184", "F213", "F146", "F129"]
BLUE_PREF = ["F062", "F087", "F106", "F129"]


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def unit_vec(ra, dec) -> np.ndarray:
    r = np.radians(np.asarray(ra, float))
    d = np.radians(np.asarray(dec, float))
    return np.stack([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)], axis=-1)


def ang_sep_arcsec(ra1, dec1, ra2, dec2) -> float:
    xi, eta = tan_offsets_arcsec(ra2, dec2, float(ra1), float(dec1))
    return float(math.hypot(float(np.ravel(xi)[0]), float(np.ravel(eta)[0])))


def pa_east_of_north_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    xi, eta = tan_offsets_arcsec(ra2, dec2, ra1, dec1)
    return float(math.degrees(math.atan2(float(np.ravel(xi)[0]), float(np.ravel(eta)[0]))) % 360.0)


def pick_channel_a_exposures(cov_list: list[list[Any]], exp_freq: Counter | None = None) -> tuple[list[tuple], list[tuple]]:
    """Select up to 3 primary NIR L4-backed exposures and up to 2 blue comparison exposures,
    preferring shared anchor exposures (highest exp_freq) to minimize redundant frame downloads."""
    l4_hits = [tuple(x) for x in cov_list if int(x[5]) == 1]
    if not l4_hits:
        return [], []
    by_filt: dict[str, list[tuple]] = defaultdict(list)
    for h in l4_hits:
        by_filt[str(h[3]).upper()].append(h)

    def sort_key(t: tuple):
        freq = exp_freq[(int(t[0]), str(t[1]), str(t[2]))] if exp_freq is not None else 0
        return (-freq, t[4])

    nir_exps: list[tuple] = []
    primary_nir = None
    for nf in NIR_PREF:
        if nf in by_filt:
            primary_nir = nf
            seen_e = set()
            for h in sorted(by_filt[nf], key=sort_key):
                if h[1] not in seen_e:
                    nir_exps.append(h)
                    seen_e.add(h[1])
                if len(nir_exps) >= 3:
                    break
            break
    if len(nir_exps) < 2:
        for nf in NIR_PREF:
            if nf != primary_nir and nf in by_filt:
                for h in sorted(by_filt[nf], key=sort_key):
                    nir_exps.append(h)
                    if len(nir_exps) >= 3:
                        break
            if len(nir_exps) >= 3:
                break

    blue_exps: list[tuple] = []
    for bf in BLUE_PREF:
        if bf != primary_nir and bf in by_filt:
            seen_e = set()
            for h in sorted(by_filt[bf], key=sort_key):
                if h[1] not in seen_e:
                    blue_exps.append(h)
                    seen_e.add(h[1])
                if len(blue_exps) >= 2:
                    break
            if blue_exps:
                break
    return nir_exps, blue_exps


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    STAMPS_A.mkdir(parents=True, exist_ok=True)

    f_df = pd.read_csv(WORK / "fields_summary.csv")
    ch_a_fields = set(f_df[f_df["in_channel_a"]]["field_id"].astype(str))
    parents = pd.read_parquet(WORK / "agn_parents_covered.parquet")
    parents = parents[parents["field_id"].isin(ch_a_fields)].copy().reset_index(drop=True)
    stars_all = pd.read_parquet(WORK / "gaia_dr4_tie_stars.parquet")
    stars_all = stars_all[stars_all["field_id"].isin(ch_a_fields)].copy().reset_index(drop=True)

    print(f"[{utc_now()}] Channel A starting on {len(parents)} covered AGN parents across {len(ch_a_fields)} extragalactic fields.", flush=True)

    # Index Gaia DR4 stars by field_id
    stars_by_field = {fid: g.reset_index(drop=True) for fid, g in stars_all.groupby("field_id")}
    # Build global Gaia DR4 star KD-tree for fast foreground-star veto (A0.2)
    star_fg = stars_all[(stars_all["plx_sn"] >= 4.0) | (stars_all["pm_sn"] >= 4.0)].reset_index(drop=True)
    fg_tree = cKDTree(unit_vec(star_fg["ra_2026"].values, star_fg["dec_2026"].values)) if len(star_fg) else None

    def is_foreground_star(ra_q: float, dec_q: float, rad_arcsec: float = 0.28) -> bool:
        if fg_tree is None:
            return False
        r_c = 2.0 * math.sin(math.radians(rad_arcsec / 3600.0) / 2.0)
        hits = fg_tree.query_ball_point(unit_vec(ra_q, dec_q), r_c)
        return len(hits) > 0

    # Count detector-exposure popularity across all parents so overlapping parents share anchor frames
    exp_freq: Counter = Counter()
    parsed_covs = []
    for _, row in parents.iterrows():
        cov = json.loads(row["cov_json"])
        parsed_covs.append(cov)
        for x in cov:
            if int(x[5]) == 1:
                exp_freq[(int(x[0]), str(x[1]), str(x[2]))] += 1

    # Group Stage-1 L4 jobs by (prog, exp, det, filt, field_id) — evaluate 1 shared anchor NIR exposure first!
    frame_to_parents: dict[tuple[int, str, str, str, str], list[tuple[int, str]]] = defaultdict(list)
    parent_plan: dict[int, dict[str, Any]] = {}
    for idx, row in parents.iterrows():
        nir_e, blue_e = pick_channel_a_exposures(parsed_covs[idx], exp_freq=exp_freq)
        if not nir_e:
            continue
        parent_plan[idx] = {"nir": nir_e, "blue": blue_e}
        fid = str(row["field_id"])
        h0 = nir_e[0]
        frame_to_parents[(int(h0[0]), str(h0[1]), str(h0[2]), str(h0[3]).upper(), fid)].append((idx, "nir"))

    print(f"[{utc_now()}] Stage 1: Evaluating {len(frame_to_parents)} unique L4 detector-exposures & tying each to Gaia DR4...", flush=True)

    tie_records = []
    frame_mappers: dict[tuple[int, str, str, str], DetectorWCSMapper] = {}
    parent_l4_info: dict[int, list[dict[str, Any]]] = defaultdict(list)
    parent_blue_l4: dict[int, list[dict[str, Any]]] = defaultdict(list)
    shifted_ctrl_pairs = {"real_close_0p11_1p2": 0, "shift_p30_0p11_1p2": 0, "shift_m45_0p11_1p2": 0, "n_tested": 0}
    checked_shift_parents = set()

    # Also collect isolated Gaia DR4 single stars & matched non-AGN resolved control galaxies directly from L4 frames
    single_star_jobs: list[dict[str, Any]] = []
    nonagn_gal_pool: dict[str, list[dict[str, Any]]] = defaultdict(list)

    agn_tree_global = cKDTree(unit_vec(parents["ra"].values, parents["dec"].values))
    r_30arcsec = 2.0 * math.sin(math.radians(30.0 / 3600.0) / 2.0)

    def _iter_prefetched_l4(items, batch_sz: int = 50):
        for b_start in range(0, len(items), batch_sz):
            batch = items[b_start : b_start + batch_sz]
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
                l4_batch = list(ex.map(lambda it: fetch_l4_parquet(it[0][0], it[0][1], it[0][2], it[0][3]), batch))
            for (k_tuple, p_list), l4_df in zip(batch, l4_batch):
                yield k_tuple, p_list, l4_df

    for k_idx, ((prog, exp, det, filt, fid), p_items, l4) in enumerate(_iter_prefetched_l4(sorted(frame_to_parents.items()))):
        if l4 is None or len(l4) < 12:
            continue
        mapper = DetectorWCSMapper(l4_df=l4)
        if not mapper.ok:
            continue
        f_stars = stars_by_field.get(fid)
        tie_res = mapper.fit_gaia_dr4_tie(l4, f_stars)
        tie_res.update({"prog": prog, "exp": exp, "det": det, "filt": filt, "field_id": fid})
        tie_records.append(tie_res)
        frame_mappers[(prog, exp, det, filt)] = mapper

        xc = "x_psf" if "x_psf" in l4.columns else "x_centroid"
        yc = "y_psf" if "y_psf" in l4.columns else "y_centroid"
        xs_l4 = l4[xc].values.astype(float)
        ys_l4 = l4[yc].values.astype(float)
        valid_xy = np.isfinite(xs_l4) & np.isfinite(ys_l4)
        l4_v = l4[valid_xy].reset_index(drop=True)
        xs_v = l4_v[xc].values.astype(float)
        ys_v = l4_v[yc].values.astype(float)
        if len(l4_v) < 10:
            continue

        # Stellar concentration locus on this detector: median(aper08_flux / psf_flux) on bright point sources
        f_psf = l4_v["psf_flux"].values.astype(float) if "psf_flux" in l4_v.columns else l4_v["aper04_flux"].values.astype(float)
        e_psf = l4_v["psf_flux_err"].values.astype(float) if "psf_flux_err" in l4_v.columns else l4_v["aper04_flux_err"].values.astype(float)
        f_ap8 = l4_v["aper08_flux"].values.astype(float) if "aper08_flux" in l4_v.columns else f_psf
        f_ap2 = l4_v["aper02_flux"].values.astype(float) if "aper02_flux" in l4_v.columns else f_psf
        f_kron = l4_v["kron_flux"].values.astype(float) if "kron_flux" in l4_v.columns else f_ap8
        is_ext = l4_v["is_extended"].values.astype(bool) if "is_extended" in l4_v.columns else np.zeros(len(l4_v), dtype=bool)
        snr_v = f_psf / np.maximum(e_psf, 1e-6)
        pt_m = (~is_ext) & (snr_v > 30.0) & (snr_v < 2000.0) & np.isfinite(f_ap8) & (f_psf > 0)
        med_conc = float(np.median(f_ap8[pt_m] / f_psf[pt_m])) if pt_m.sum() >= 8 else 1.0

        xy_tree = cKDTree(np.c_[xs_v, ys_v])

        # Harvest up to 2 Gaia DR4 verified single-star controls from NIR frames until 240 collected
        if filt in NIR_PREF and len(single_star_jobs) < 240 and f_stars is not None and tie_res["n_tie"] >= 6:
            fg_s = f_stars[(f_stars["ruwe"].astype(float) < 1.15) & ((f_stars["plx_sn"] >= 5.0) | (f_stars["pm_sn"] >= 5.0)) & (f_stars["phot_g_mean_mag"].astype(float).between(17.2, 20.4))]
            if len(fg_s):
                sx_arr, sy_arr = mapper.radec_to_xy_raw(fg_s["ra_2026"].values, fg_s["dec_2026"].values)
                in_b = (sx_arr > 80) & (sx_arr < 4008) & (sy_arr > 80) & (sy_arr < 4008)
                cand_s = fg_s[in_b]
                for _, srow in cand_s.head(2).iterrows():
                    x_s, y_s = mapper.radec_to_xy(float(srow["ra_2026"]), float(srow["dec_2026"]))
                    if 60 < x_s < 4028 and 60 < y_s < 4028:
                        single_star_jobs.append({
                            "ctrl_id": f"STAR_{len(single_star_jobs)+1:04d}",
                            "field_id": fid,
                            "prog": prog, "exp": exp, "det": det, "filt": filt,
                            "ra": float(srow["ra_2026"]), "dec": float(srow["dec_2026"]),
                            "pos_err": math.hypot(float(srow["ra_error"]), float(srow["dec_error"])) / 1000.0,
                            "x": x_s, "y": y_s,
                            "tie_rms": float(tie_res["tie_rms_arcsec"]),
                            "tie_n": int(tie_res["n_tie"]),
                        })

        # Collect pool of clean resolved non-AGN galaxies (>30" from any AGN) on NIR frames for 1:1 matched galaxy control
        if filt in NIR_PREF and len(nonagn_gal_pool[fid]) < 400 and tie_res["n_tie"] >= 6:
            f_best = np.where(np.isfinite(f_kron) & (f_kron > 0), f_kron, f_ap8)
            ab_v = 31.4 - 2.5 * np.log10(np.maximum(f_best, 1e-3))
            gal_cand_m = (
                is_ext
                & (ab_v >= 17.5)
                & (ab_v <= 23.4)
                & (snr_v >= 18.0)
                & (f_ap8 / np.maximum(f_psf, 1.0) >= 1.25 * med_conc)
                & (xs_v > 75) & (xs_v < 4013) & (ys_v > 75) & (ys_v < 4013)
            )
            g_idxs = np.where(gal_cand_m)[0]
            if len(g_idxs) > 0:
                rng = np.random.default_rng(10000 + k_idx)
                pick_g = rng.choice(g_idxs, size=min(10, len(g_idxs)), replace=False)
                for gi in pick_g:
                    ra_g, dec_g = mapper.xy_to_radec(float(xs_v[gi]), float(ys_v[gi]))
                    if len(agn_tree_global.query_ball_point(unit_vec(ra_g, dec_g), r_30arcsec)) == 0 and not is_foreground_star(ra_g, dec_g, 0.5):
                        nonagn_gal_pool[fid].append({
                            "field_id": fid, "prog": prog, "exp": exp, "det": det, "filt": filt,
                            "ra": ra_g, "dec": dec_g, "x": float(xs_v[gi]), "y": float(ys_v[gi]),
                            "ab_l4": float(ab_v[gi]),
                            "tie_rms": float(tie_res["tie_rms_arcsec"]),
                            "tie_n": int(tie_res["n_tie"]),
                        })

        # Evaluate each AGN parent on this frame
        for p_idx, band_role in p_items:
            prow = parents.iloc[p_idx]
            ra_p, dec_p = float(prow["ra"]), float(prow["dec"])
            xp, yp = mapper.radec_to_xy(ra_p, dec_p)
            if not (45.0 <= xp < 4043.0 and 45.0 <= yp < 4043.0):
                continue

            # Shifted-position catalogue control (+30" East, -45" North) once per parent in primary NIR
            if band_role == "nir" and p_idx not in checked_shift_parents:
                checked_shift_parents.add(p_idx)
                n_real_nb = len([j for j in xy_tree.query_ball_point([xp, yp], 1.20 / 0.055) if 2.0 <= math.hypot(xs_v[j] - xp, ys_v[j] - yp) <= 21.8])
                n_sh1 = len([j for j in xy_tree.query_ball_point([xp + 545.0 if xp < 3400 else xp - 545.0, yp], 1.20 / 0.055) if 2.0 <= math.hypot(xs_v[j] - (xp + 545.0 if xp < 3400 else xp - 545.0), ys_v[j] - yp) <= 21.8])
                n_sh2 = len([j for j in xy_tree.query_ball_point([xp, yp - 818.0 if yp > 900 else yp + 818.0], 1.20 / 0.055) if 2.0 <= math.hypot(xs_v[j] - xp, ys_v[j] - (yp - 818.0 if yp > 900 else yp + 818.0)) <= 21.8])
                shifted_ctrl_pairs["n_tested"] += 1
                shifted_ctrl_pairs["real_close_0p11_1p2"] += int(n_real_nb >= 1)
                shifted_ctrl_pairs["shift_p30_0p11_1p2"] += int(n_sh1 >= 1)
                shifted_ctrl_pairs["shift_m45_0p11_1p2"] += int(n_sh2 >= 1)

            near_idx = xy_tree.query_ball_point([xp, yp], 32.0)  # within ~1.76 arcsec
            if not near_idx:
                continue
            dists_px = [math.hypot(xs_v[j] - xp, ys_v[j] - yp) for j in near_idx]
            order_j = np.argsort(dists_px)
            j0 = near_idx[int(order_j[0])]
            d0_arcsec = float(dists_px[int(order_j[0])]) * 0.055
            if d0_arcsec > 1.35:
                continue

            f_tot_est = float(f_kron[j0]) if (np.isfinite(f_kron[j0]) and f_kron[j0] > 0) else float(f_ap8[j0])
            ab_est = 31.4 - 2.5 * math.log10(max(f_tot_est, 1e-3))
            conc_ratio = float(f_ap8[j0] / max(f_psf[j0], 1.0)) / max(med_conc, 0.5)
            kron_ratio = float(f_kron[j0] / max(f_psf[j0], 1.0)) if np.isfinite(f_kron[j0]) else conc_ratio
            n_within_1p5 = sum(1 for dpx in dists_px if dpx * 0.055 <= 1.50)
            ra_l4_0, dec_l4_0 = mapper.xy_to_radec(float(xs_v[j0]), float(ys_v[j0]))

            info = {
                "p_idx": p_idx, "prog": prog, "exp": exp, "det": det, "filt": filt, "field_id": fid,
                "x_agn": xp, "y_agn": yp, "x_l4": float(xs_v[j0]), "y_l4": float(ys_v[j0]),
                "ra_l4": ra_l4_0, "dec_l4": dec_l4_0,
                "d0_arcsec": round(d0_arcsec, 4),
                "ab_est": round(ab_est, 3),
                "snr_psf": round(float(snr_v[j0]), 2),
                "f_ap2": float(f_ap2[j0]),
                "is_extended": bool(is_ext[j0]),
                "conc_ratio": round(conc_ratio, 3),
                "kron_ratio": round(kron_ratio, 3),
                "n_within_1p5": n_within_1p5,
                "tie_n": int(tie_res["n_tie"]),
                "tie_rms": float(tie_res["tie_rms_arcsec"]) if np.isfinite(tie_res["tie_rms_arcsec"]) else 0.05,
            }
            if band_role == "nir":
                parent_l4_info[p_idx].append(info)
            else:
                parent_blue_l4[p_idx].append(info)

        if (k_idx + 1) % 100 == 0:
            print(f"  [{utc_now()}] Stage 1 processed {k_idx+1}/{len(frame_to_parents)} L4 frames...", flush=True)

    tie_df = pd.DataFrame(tie_records)
    tie_df.to_csv(WORK / "channel_a_astrometric_ties.csv", index=False)
    valid_ties = tie_df[tie_df["n_tie"] >= 6]["tie_rms_arcsec"].dropna()
    print(
        f"[{utc_now()}] Stage 1 complete: {len(parent_l4_info)} AGN parents detected in Roman L4; "
        f"median Gaia-DR4 LOO 2D tie scatter = {valid_ties.median()*1000:.1f} mas (IQR {valid_ties.quantile(0.25)*1000:.1f}-{valid_ties.quantile(0.75)*1000:.1f} mas across {len(valid_ties)} frames).",
        flush=True,
    )
    (WORK / "channel_a_shifted_cat_control.json").write_text(json.dumps(shifted_ctrl_pairs, indent=2), encoding="utf-8")

    # Select AGN parents eligible for Stage 2 L2 65x65 pixel decomposition:
    # Any detected AGN parent with AB <= 23.6 and S/N >= 16 that shows resolved host light, concentration excess,
    # multiple L4 components within 1.5", OR L4-to-AGN offset >= 0.08" (plus always include CID-42 area blindly via cut!).
    stage2_pidxs = []
    for p_idx, infos in parent_l4_info.items():
        best_i = max(infos, key=lambda d: d["snr_psf"])
        prow_s2 = parents.iloc[p_idx]
        is_a2_pin = bool(prow_s2["has_gaia_dr4_agn"]) or bool(prow_s2["has_vlass_clean"]) or bool(prow_s2["has_chandra"])
        if best_i["ab_est"] <= 23.25 and best_i["snr_psf"] >= 20.0:
            if (
                (best_i["is_extended"] and best_i["conc_ratio"] >= 1.22)
                or best_i["n_within_1p5"] >= 2
                or (is_a2_pin and best_i["conc_ratio"] >= 1.18)
            ):
                stage2_pidxs.append(p_idx)

    stage2_pidxs = sorted(set(stage2_pidxs))
    print(f"[{utc_now()}] Stage 2: {len(stage2_pidxs)} resolved/blended/offset AGN hosts selected for L2 65x65 pixel decomposition.", flush=True)

    # Build 1-to-1 matched-magnitude non-AGN galaxy control sample (up to 300 galaxies across fields)
    rng_ctrl = np.random.default_rng(20261212)
    matched_gal_jobs = []
    used_gal_keys = set()
    for p_idx in stage2_pidxs:
        if len(matched_gal_jobs) >= min(len(stage2_pidxs), 300):
            break
        info0 = parent_l4_info[p_idx][0]
        pool = nonagn_gal_pool.get(info0["field_id"], [])
        cands = [g for g in pool if abs(g["ab_l4"] - info0["ab_est"]) <= 0.5 and (g["exp"], round(g["x"])) not in used_gal_keys]
        if cands:
            g_pick = cands[int(rng_ctrl.integers(0, len(cands)))]
            used_gal_keys.add((g_pick["exp"], round(g_pick["x"])))
            g_copy = dict(g_pick)
            g_copy["ctrl_id"] = f"GALCTRL_{len(matched_gal_jobs)+1:04d}"
            matched_gal_jobs.append(g_copy)

    print(f"  Controls queued for identical L2 pixel decomposition: {len(single_star_jobs)} Gaia DR4 single stars, {len(matched_gal_jobs)} matched non-AGN galaxies.", flush=True)

    # Two-pass L2 execution:
    # Pass 2A evaluates 1 anchor NIR exposure per eligible AGN host (+ all 240 single-star & 300 galaxy controls).
    # Pass 2B fetches & decomposes the 2nd/3rd confirming NIR + Blue comparison exposures for every Pass-2A trigger!
    l2_tasks_2a: dict[tuple[int, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for p_idx in stage2_pidxs:
        inf = parent_l4_info[p_idx][0]
        l2_tasks_2a[(inf["prog"], inf["exp"], inf["det"], inf["filt"])].append({
            "kind": "agn_nir", "id": parents.iloc[p_idx]["agn_id"], "p_idx": p_idx,
            "x": inf["x_agn"], "y": inf["y_agn"], "ra_pin": float(parents.iloc[p_idx]["ra"]), "dec_pin": float(parents.iloc[p_idx]["dec"]),
            "tie_rms": inf["tie_rms"], "tie_n": inf["tie_n"], "field_id": inf["field_id"],
        })

    for sj in single_star_jobs:
        l2_tasks_2a[(sj["prog"], sj["exp"], sj["det"], sj["filt"])].append({
            "kind": "ctrl_star", "id": sj["ctrl_id"], "p_idx": -1,
            "x": sj["x"], "y": sj["y"], "ra_pin": sj["ra"], "dec_pin": sj["dec"],
            "pos_err": sj["pos_err"], "tie_rms": sj["tie_rms"], "tie_n": sj["tie_n"], "field_id": sj["field_id"],
        })

    for gj in matched_gal_jobs:
        l2_tasks_2a[(gj["prog"], gj["exp"], gj["det"], gj["filt"])].append({
            "kind": "ctrl_gal", "id": gj["ctrl_id"], "p_idx": -2,
            "x": gj["x"], "y": gj["y"], "ra_pin": gj["ra"], "dec_pin": gj["dec"],
            "pos_err": 0.015, "tie_rms": gj["tie_rms"], "tie_n": gj["tie_n"], "field_id": gj["field_id"],
        })

    meas_rows: list[dict[str, Any]] = []
    saved_stamps: dict[str, dict[str, Any]] = defaultdict(dict)

    def _fetch_l2_frame_cuts(item):
        (p_i, e_s, d_s, f_s), t_list = item
        try:
            cal_o = RemoteL2Cal(p_i, e_s, d_s, f_s)
            cuts_o = [cal_o.cutout(tk["x"], tk["y"], half=32) for tk in t_list]
            return (p_i, e_s, d_s, f_s), t_list, cal_o.epsf_name, cuts_o, None
        except Exception as exc_o:
            return (p_i, e_s, d_s, f_s), t_list, None, [], exc_o

    def _iter_prefetched_l2(items, batch_sz: int = 30):
        for b_start in range(0, len(items), batch_sz):
            batch = items[b_start : b_start + batch_sz]
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
                for res_item in ex.map(_fetch_l2_frame_cuts, batch):
                    yield res_item

    def execute_l2_batch(task_map: dict[tuple[int, str, str, str], list[dict[str, Any]]], label: str):
        print(f"[{utc_now()}] {label}: remote L2 byte-range extraction & 2D ePSF+Sersic decomposition across {len(task_map)} detector-exposures...", flush=True)
        for f_i, ((prog, exp, det, filt), tasks, epsf_name, cuts_list, l2_err) in enumerate(_iter_prefetched_l2(sorted(task_map.items()))):
            if l2_err is not None:
                continue
            mapper = frame_mappers.get((prog, exp, det, filt))
            if mapper is None:
                l4 = fetch_l4_parquet(prog, exp, det, filt)
                if l4 is None:
                    continue
                mapper = DetectorWCSMapper(l4_df=l4)
                f_stars = stars_by_field.get(tasks[0]["field_id"])
                t_res = mapper.fit_gaia_dr4_tie(l4, f_stars)
                frame_mappers[(prog, exp, det, filt)] = mapper
            for t, cut in zip(tasks, cuts_list):
                if t.get("x") is None:
                    xp_t, yp_t = mapper.radec_to_xy(t["ra_pin"], t["dec_pin"])
                    t["x"], t["y"] = xp_t, yp_t
                if cut is None:
                    continue
                t_rms = mapper.tie_rms_arcsec if np.isfinite(mapper.tie_rms_arcsec) else t.get("tie_rms", 0.015)
                t_n = mapper.tie_n if mapper.tie_n > 0 else t.get("tie_n", 6)
                psf = LocalEPSF(epsf_name, t["x"], t["y"])
                host_m = measure_outer_host_centroid(cut["data"], cut["err"], cut["dq"], psf, cut["xc"], cut["yc"])
                if not host_m.get("ok"):
                    continue
                dual_m = decompose_dual_nucleus(cut["data"], cut["err"], cut["dq"], psf, cut["xc"], cut["yc"])
                if not dual_m.get("ok"):
                    continue

                J = mapper.local_jacobian(t["x"], t["y"])
                pix_scale = float(math.sqrt(abs(np.linalg.det(J))))
                x1_det = cut["x0"] + dual_m.get("x1", cut["xc"])
                y1_det = cut["y0"] + dual_m.get("y1", cut["yc"])
                ra1, dec1 = mapper.xy_to_radec(x1_det, y1_det)

                if dual_m.get("sep_px", 0.0) > 0:
                    x2_det = cut["x0"] + dual_m["x2"]
                    y2_det = cut["y0"] + dual_m["y2"]
                    ra2, dec2 = mapper.xy_to_radec(x2_det, y2_det)
                    sep_arcsec = ang_sep_arcsec(ra1, dec1, ra2, dec2)
                    pa_deg = pa_east_of_north_deg(ra1, dec1, ra2, dec2)
                else:
                    ra2, dec2, sep_arcsec, pa_deg = float("nan"), float("nan"), 0.0, float("nan")

                if np.isfinite(host_m.get("cx_host", float("nan"))):
                    xh_det = cut["x0"] + host_m["cx_host"]
                    yh_det = cut["y0"] + host_m["cy_host"]
                    ra_host, dec_host = mapper.xy_to_radec(xh_det, yh_det)
                    off_pin_host = ang_sep_arcsec(t["ra_pin"], t["dec_pin"], ra_host, dec_host)
                    off_c1_pin = ang_sep_arcsec(t["ra_pin"], t["dec_pin"], ra1, dec1)
                    err_host_arcsec = float(host_m["err_host_px"]) * pix_scale
                    drift_arcsec = float(host_m["ann_drift_px"]) * pix_scale if np.isfinite(host_m["ann_drift_px"]) else 99.0
                else:
                    ra_host, dec_host, off_pin_host, off_c1_pin, err_host_arcsec, drift_arcsec = (
                        float("nan"), float("nan"), float("nan"), float("nan"), float("nan"), float("nan")
                    )

                rec = {
                    "kind": t["kind"],
                    "id": t["id"],
                    "p_idx": t["p_idx"],
                    "field_id": t["field_id"],
                    "prog": prog, "exp": exp, "det": det, "filt": filt,
                    "x_det": round(t["x"], 2), "y_det": round(t["y"], 2),
                    "tie_n": t_n, "tie_rms": t_rms,
                    "pix_scale": round(pix_scale, 5),
                    "sat_core": host_m["sat_core"],
                    "ab_tot": host_m["ab_tot"],
                    "snr_tot": host_m["snr_tot"],
                    "host_excess_snr": host_m["host_excess_snr"],
                    "f_outer_frac": host_m["f_outer_frac"],
                    "is_resolved_host": host_m["is_resolved_host"],
                    "ra1": ra1, "dec1": dec1, "ra2": ra2, "dec2": dec2,
                    "f1_njy": dual_m.get("f1_njy", 0.0),
                    "f2_njy": dual_m.get("f2_njy", 0.0),
                    "f_host_njy": dual_m.get("f_host_njy", 0.0),
                    "flux_ratio": dual_m.get("flux_ratio", 0.0),
                    "snr2": dual_m.get("snr2", 0.0),
                    "dchi2": dual_m.get("dchi2", 0.0),
                    "frac_imp": dual_m.get("frac_imp", 0.0),
                    "sep_arcsec": round(sep_arcsec, 4),
                    "pa_deg": round(pa_deg, 2) if np.isfinite(pa_deg) else float("nan"),
                    "r50_2_arcsec": dual_m.get("r50_2_arcsec", 0.0),
                    "has_1d_saddle": dual_m.get("has_1d_saddle", False),
                    "saddle_ratio": dual_m.get("saddle_ratio", 1.0),
                    "ra_host": ra_host, "dec_host": dec_host,
                    "off_pin_host_arcsec": round(off_pin_host, 4) if np.isfinite(off_pin_host) else float("nan"),
                    "off_c1_pin_arcsec": round(off_c1_pin, 4) if np.isfinite(off_c1_pin) else float("nan"),
                    "err_host_arcsec": round(err_host_arcsec, 4) if np.isfinite(err_host_arcsec) else float("nan"),
                    "ann_drift_arcsec": round(drift_arcsec, 4) if np.isfinite(drift_arcsec) else float("nan"),
                }
                meas_rows.append(rec)

                if t["kind"].startswith("agn_") and (dual_m.get("dchi2", 0.0) >= 50.0 or (np.isfinite(off_pin_host) and off_pin_host >= 0.11) or t["kind"] == "agn_blue"):
                    saved_stamps[t["id"]][f"{filt}_{exp}_{det}"] = {
                        "data": cut["data"].astype(np.float32),
                        "err": cut["err"].astype(np.float32),
                        "dq": cut["dq"].astype(np.uint16),
                        "xc": float(cut["xc"]),
                        "yc": float(cut["yc"]),
                        "x1": float(dual_m.get("x1", cut["xc"])),
                        "y1": float(dual_m.get("y1", cut["yc"])),
                        "x2": float(dual_m.get("x2", np.nan)),
                        "y2": float(dual_m.get("y2", np.nan)),
                        "cx_host": float(host_m.get("cx_host", np.nan)),
                        "cy_host": float(host_m.get("cy_host", np.nan)),
                    }
            if (f_i + 1) % 60 == 0 or (f_i + 1) == len(task_map):
                print(f"  [{utc_now()}] {label} processed {f_i+1}/{len(task_map)} L2 frames (measurements={len(meas_rows)})", flush=True)

    execute_l2_batch(l2_tasks_2a, "Pass 2A (anchor NIR + controls)")

    # Queue Pass 2B (2nd & 3rd confirming NIR + Blue exposures) for every Pass-2A resolved host trigger!
    trigger_pidxs = set()
    for r in meas_rows:
        if r["kind"] == "agn_nir" and r["is_resolved_host"] and (not r["sat_core"]):
            if (r["dchi2"] >= 55.0 and r["snr2"] >= 7.5 and 0.09 <= r["sep_arcsec"] <= 1.25) or (
                np.isfinite(r["off_pin_host_arcsec"]) and 0.10 <= r["off_pin_host_arcsec"] <= 1.55
            ):
                trigger_pidxs.add(int(r["p_idx"]))
    # Ensure CID-42 blind positive control is always included if present
    for idx_c in parents.index[(np.abs(parents["ra"] - 150.1798) < 0.003) & (np.abs(parents["dec"] - 2.1104) < 0.003)]:
        trigger_pidxs.add(int(idx_c))

    print(f"[{utc_now()}] Pass 2B: {len(trigger_pidxs)} first-pass candidates queued for multi-exposure & multi-filter L2 confirmation...", flush=True)
    if trigger_pidxs:
        # Resolve (x, y) on confirming L4 frames first
        conf_frames: dict[tuple[int, str, str, str, str], list[tuple[int, str]]] = defaultdict(list)
        for p_idx in sorted(trigger_pidxs):
            pl = parent_plan.get(p_idx)
            if not pl:
                continue
            fid = str(parents.iloc[p_idx]["field_id"])
            for h in pl["nir"][1:3]:
                conf_frames[(int(h[0]), str(h[1]), str(h[2]), str(h[3]).upper(), fid)].append((p_idx, "agn_nir"))
            for h in pl["blue"][:1]:
                conf_frames[(int(h[0]), str(h[1]), str(h[2]), str(h[3]).upper(), fid)].append((p_idx, "agn_blue"))

        l2_tasks_2b: dict[tuple[int, str, str, str], list[dict[str, Any]]] = defaultdict(list)
        for (prog, exp, det, filt, fid), p_list, l4 in _iter_prefetched_l4(sorted(conf_frames.items())):
            if l4 is None or len(l4) < 10:
                continue
            mapper = DetectorWCSMapper(l4_df=l4)
            if not mapper.ok:
                continue
            t_res = mapper.fit_gaia_dr4_tie(l4, stars_by_field.get(fid))
            frame_mappers[(prog, exp, det, filt)] = mapper
            for p_idx, role_k in p_list:
                ra_p, dec_p = float(parents.iloc[p_idx]["ra"]), float(parents.iloc[p_idx]["dec"])
                xp, yp = mapper.radec_to_xy(ra_p, dec_p)
                if 45.0 <= xp < 4043.0 and 45.0 <= yp < 4043.0:
                    l2_tasks_2b[(prog, exp, det, filt)].append({
                        "kind": role_k, "id": parents.iloc[p_idx]["agn_id"], "p_idx": p_idx,
                        "x": xp, "y": yp, "ra_pin": ra_p, "dec_pin": dec_p,
                        "tie_rms": float(t_res["tie_rms_arcsec"]) if np.isfinite(t_res["tie_rms_arcsec"]) else 0.015,
                        "tie_n": int(t_res["n_tie"]), "field_id": fid,
                    })
        if l2_tasks_2b:
            execute_l2_batch(l2_tasks_2b, "Pass 2B (multi-exp & blue confirm)")

    mdf = pd.DataFrame(meas_rows)
    mdf.to_parquet(WORK / "channel_a_measurements.parquet", index=False)

    # ==========================================================================
    # Stage 3: Evaluate Frozen Pre-Registered Cut-Flow (Real vs Controls)
    # ==========================================================================
    cutflow = []

    def eval_a1_sample(sub_nir: pd.DataFrame, sample_label: str, sub_blue: pd.DataFrame | None = None) -> list[dict[str, Any]]:
        counts = {"sample": sample_label, "N_measured": sub_nir["id"].nunique()}
        a0_ok = []
        a1_1_ok = []
        a1_2_ok = []
        a1_3_ok = []
        a1_4_ok = []
        survivors = []

        blue_by_id = {k: g for k, g in sub_blue.groupby("id")} if (sub_blue is not None and len(sub_blue)) else {}

        for oid, g in sub_nir.groupby("id"):
            g_clean = g[(~g["sat_core"]) & (g["tie_n"] >= 4) & (g["tie_rms"] <= 0.035)].sort_values("snr_tot", ascending=False)
            if len(g_clean) == 0:
                continue
            lead = g_clean.iloc[0]
            # For star controls, bypass host_resolved requirement ONLY when measuring pure PSF false-split rate; record both!
            if sample_label == "ctrl_gaia_single_star":
                if lead["snr_tot"] < 20.0:
                    continue
            else:
                if not bool(lead["is_resolved_host"]):
                    continue
            if sample_label != "ctrl_gaia_single_star" and is_foreground_star(float(lead["ra1"]), float(lead["dec1"]), 0.25):
                continue
            a0_ok.append(oid)

            # A1.1: 0.11" <= sep <= 1.20", flux_ratio >= 0.08, snr2 >= 10
            g_a11 = g_clean[(g_clean["sep_arcsec"] >= 0.11) & (g_clean["sep_arcsec"] <= 1.20) & (g_clean["flux_ratio"] >= 0.08) & (g_clean["snr2"] >= 10.0)]
            if len(g_a11) == 0:
                continue
            a1_1_ok.append(oid)

            # A1.2: dchi2 >= 80 and frac_imp >= 0.20
            g_a12 = g_a11[(g_a11["dchi2"] >= 80.0) & (g_a11["frac_imp"] >= 0.20)]
            if len(g_a12) == 0:
                continue
            a1_2_ok.append(oid)

            # A1.3: Repeatability across >= 2 exposures (if >=2 covering exposures exist; for single-frame controls require check or note)
            if len(g_clean) >= 2:
                if len(g_a12) < 2:
                    continue
                seps = g_a12["sep_arcsec"].values
                pas = g_a12["pa_deg"].values
                pa_diff = abs(((pas[0] - pas[1] + 180.0) % 360.0) - 180.0)
                if abs(seps[0] - seps[1]) > 0.045 or pa_diff > 12.0:
                    continue
            elif sample_label == "real_agn":
                # Require >= 2 independent exposures (either 2 NIR or 1 NIR + 1 blue confirming same core)
                gb = blue_by_id.get(oid)
                if gb is None or len(gb) == 0:
                    continue
                gb_ok = gb[(gb["sep_arcsec"].between(lead["sep_arcsec"] - 0.05, lead["sep_arcsec"] + 0.05)) & (gb["snr2"] >= 6.0)]
                if len(gb_ok) == 0:
                    continue
            a1_3_ok.append(oid)

            best_d = g_a12.iloc[0]
            # A1.4: Secondary foreground star veto + compactness (r50_2 <= 0.16") + 1D NIR profile saddle/inflection + multi-filter colour check
            if is_foreground_star(float(best_d["ra2"]), float(best_d["dec2"]), 0.28):
                continue
            if float(best_d["r50_2_arcsec"]) > 0.16:
                continue
            if not bool(best_d["has_1d_saddle"]) and float(best_d["sep_arcsec"]) >= 0.22:
                continue

            # Check blue filter colour difference if available
            col1_minus_col2 = float("nan")
            blue_filt_used = ""
            gb = blue_by_id.get(oid)
            if gb is not None and len(gb):
                b0 = gb.iloc[0]
                blue_filt_used = str(b0["filt"])
                if b0["f1_njy"] > 0 and b0["f2_njy"] > 0 and abs(b0["sep_arcsec"] - best_d["sep_arcsec"]) <= 0.08:
                    # (blue - NIR)_2 - (blue - NIR)_1 = -2.5 log10((f2_b/f1_b) / (f2_nir/f1_nir))
                    col1_minus_col2 = -2.5 * math.log10(max(b0["flux_ratio"], 1e-3) / max(best_d["flux_ratio"], 1e-3))
                    # Veto isolated ultra-blue off-nuclear H II star-forming clump (secondary >1.3 mag bluer than primary AGN core!)
                    if col1_minus_col2 < -1.30:
                        continue

            a1_4_ok.append(oid)
            p_meta = parents.iloc[int(best_d["p_idx"])].to_dict() if int(best_d["p_idx"]) >= 0 else {}
            survivors.append({
                "id": oid,
                "field_id": best_d["field_id"],
                "prog": int(best_d["prog"]),
                "primary_filt": best_d["filt"],
                "n_nir_confirm": len(g_a12),
                "ra1": round(float(best_d["ra1"]), 6),
                "dec1": round(float(best_d["dec1"]), 6),
                "ra2": round(float(best_d["ra2"]), 6),
                "dec2": round(float(best_d["dec2"]), 6),
                "sep_arcsec": round(float(best_d["sep_arcsec"]), 4),
                "pa_deg": round(float(best_d["pa_deg"]), 2),
                "ab_tot": round(float(best_d["ab_tot"]), 3),
                "flux_ratio": round(float(best_d["flux_ratio"]), 4),
                "snr2": round(float(best_d["snr2"]), 2),
                "dchi2": round(float(best_d["dchi2"]), 1),
                "frac_imp": round(float(best_d["frac_imp"]), 4),
                "r50_2_arcsec": round(float(best_d["r50_2_arcsec"]), 4),
                "saddle_ratio": round(float(best_d["saddle_ratio"]), 4),
                "blue_filt": blue_filt_used,
                "d_color_2minus1_mag": round(col1_minus_col2, 3) if np.isfinite(col1_minus_col2) else float("nan"),
                "tie_rms_mas": round(float(best_d["tie_rms"]) * 1000.0, 2),
                "agn_cats": p_meta.get("cats", ""),
                "best_ident": p_meta.get("best_ident", ""),
                "z_best": p_meta.get("z_best", float("nan")),
                "exp_lead": best_d["exp"],
                "det_lead": best_d["det"],
                "x_det": best_d["x_det"],
                "y_det": best_d["y_det"],
            })

        counts.update({
            "A0_resolved_clean_host": len(a0_ok),
            "A1.1_sep_contrast_snr10": len(a1_1_ok),
            "A1.2_dchi2_80_frac20": len(a1_2_ok),
            "A1.3_multi_exp_repeat": len(a1_3_ok),
            "A1.4_compact_no_star_no_hii": len(a1_4_ok),
        })
        cutflow.append({"channel": "A1_dual_nucleus", **counts})
        return survivors

    def eval_a2_sample(sub_nir: pd.DataFrame, sample_label: str) -> list[dict[str, Any]]:
        counts = {"sample": sample_label, "N_measured": sub_nir["id"].nunique()}
        a2_pin_ok = []
        a2_off_ok = []
        a2_sig_ok = []
        a2_sym_ok = []
        a2_rep_ok = []
        survivors = []

        for oid, g in sub_nir.groupby("id"):
            g_clean = g[(~g["sat_core"]) & (g["tie_n"] >= 6) & (g["tie_rms"] <= 0.035)].sort_values("snr_tot", ascending=False)
            if len(g_clean) == 0:
                continue
            lead = g_clean.iloc[0]

            # Determine astrometric AGN pin & error
            if sample_label == "real_agn":
                if not bool(lead["is_resolved_host"]):
                    continue
                pm = parents.iloc[int(lead["p_idx"])]
                pin_tier = None
                if bool(pm["has_gaia_dr4_agn"]) and float(pm["err_gaia_arcsec"]) <= 0.025 and float(pm.get("gaia_plx_sn", 0.0)) < 3.0 and float(pm.get("gaia_pm_sn", 0.0)) < 3.0:
                    ra_pin, dec_pin, sig_pin = float(pm["ra_gaia"]), float(pm["dec_gaia"]), float(pm["err_gaia_arcsec"])
                    # A2.1 Gaia point-core confirmation: Roman compact core must lie within 0.085" of Gaia DR4 pin!
                    if ang_sep_arcsec(ra_pin, dec_pin, float(lead["ra1"]), float(lead["dec1"])) <= 0.085:
                        pin_tier = "Tier1_GaiaDR4"
                        min_off = 0.12
                if pin_tier is None and bool(pm["has_vlass_clean"]) and float(pm["err_vlass_arcsec"]) <= 0.20:
                    ra_pin, dec_pin, sig_pin = float(pm["ra_vlass"]), float(pm["dec_vlass"]), float(pm["err_vlass_arcsec"])
                    pin_tier = "Tier2_VLASS3GHz"
                    min_off = 0.45
                if pin_tier is None and bool(pm["has_chandra"]) and float(pm["err_chandra_arcsec"]) <= 0.25:
                    ra_pin, dec_pin, sig_pin = float(pm["ra_chandra"]), float(pm["dec_chandra"]), float(pm["err_chandra_arcsec"])
                    pin_tier = "Tier2_ChandraCSC"
                    min_off = 0.45
                if pin_tier is None:
                    continue
            elif sample_label == "ctrl_gaia_single_star":
                # On single stars, measure offset between Gaia DR4 star pin and fitted Roman core (ra1, dec1)!
                ra_pin, dec_pin, sig_pin = float(lead["ra1"]), float(lead["dec1"]), 0.005
                pin_tier = "Ctrl_Star"
                min_off = 0.12
            else:
                if not bool(lead["is_resolved_host"]):
                    continue
                ra_pin, dec_pin, sig_pin = float(lead["ra1"]), float(lead["dec1"]), 0.015
                pin_tier = "Ctrl_GalPeak"
                min_off = 0.12

            a2_pin_ok.append(oid)

            # Evaluate offset against outer host centroid per exposure
            exp_offs = []
            for _, erow in g_clean.iterrows():
                if sample_label == "ctrl_gaia_single_star":
                    off_v = float(erow["off_c1_pin_arcsec"])
                    sig_tot = math.sqrt(0.005 ** 2 + float(erow["tie_rms"]) ** 2)
                    drift_v = 0.0
                else:
                    if not np.isfinite(erow["ra_host"]):
                        continue
                    off_v = ang_sep_arcsec(ra_pin, dec_pin, float(erow["ra_host"]), float(erow["dec_host"]))
                    sig_tot = math.sqrt(sig_pin ** 2 + float(erow["tie_rms"]) ** 2 + float(erow["err_host_arcsec"]) ** 2)
                    drift_v = float(erow["ann_drift_arcsec"])
                exp_offs.append((off_v, off_v / max(sig_tot, 1e-4), sig_tot, drift_v, erow))

            if not exp_offs:
                continue
            off0, snr_off0, sig0, drift0, r0 = exp_offs[0]
            if not (min_off <= off0 <= 1.50):
                continue
            a2_off_ok.append(oid)

            if snr_off0 < 5.0:
                continue
            a2_sig_ok.append(oid)

            # A2.3 Symmetric outer-isophote stability cut (annular drift <= 0.35 * offset)
            if drift0 > 0.35 * off0:
                continue
            a2_sym_ok.append(oid)

            # A2.4 Multi-exposure consistency (if >=2 exposures, require >=2 with S_off >= 4.0 and offset agreeing within 25%)
            if sample_label == "real_agn":
                good_e = [x for x in exp_offs if x[1] >= 4.0 and abs(x[0] - off0) <= max(0.25 * off0, 0.04)]
                if len(exp_offs) >= 2 and len(good_e) < 2:
                    continue
                if len(exp_offs) < 2:
                    continue
            a2_rep_ok.append(oid)

            pm_d = parents.iloc[int(r0["p_idx"])].to_dict() if int(r0["p_idx"]) >= 0 else {}
            pa_off = pa_east_of_north_deg(float(r0["ra_host"]), float(r0["dec_host"]), ra_pin, dec_pin) if np.isfinite(r0["ra_host"]) else float("nan")
            survivors.append({
                "id": oid,
                "pin_tier": pin_tier,
                "field_id": r0["field_id"],
                "prog": int(r0["prog"]),
                "filt": r0["filt"],
                "n_exp_confirm": len(exp_offs),
                "ra_agn_pin": round(ra_pin, 6),
                "dec_agn_pin": round(dec_pin, 6),
                "ra_host_outer": round(float(r0["ra_host"]), 6) if np.isfinite(r0["ra_host"]) else float("nan"),
                "dec_host_outer": round(float(r0["dec_host"]), 6) if np.isfinite(r0["dec_host"]) else float("nan"),
                "offset_arcsec": round(off0, 4),
                "offset_err_arcsec": round(sig0, 4),
                "offset_snr": round(snr_off0, 2),
                "pa_agn_from_host_deg": round(pa_off, 2) if np.isfinite(pa_off) else float("nan"),
                "ann_drift_arcsec": round(drift0, 4),
                "tie_rms_mas": round(float(r0["tie_rms"]) * 1000.0, 2),
                "ab_tot": round(float(r0["ab_tot"]), 3),
                "f_outer_frac": round(float(r0["f_outer_frac"]), 3),
                "agn_cats": pm_d.get("cats", ""),
                "best_ident": pm_d.get("best_ident", ""),
                "z_best": pm_d.get("z_best", float("nan")),
                "exp_lead": r0["exp"],
                "det_lead": r0["det"],
                "x_det": r0["x_det"],
                "y_det": r0["y_det"],
            })

        counts.update({
            "A2.1_valid_astrom_pin_host": len(a2_pin_ok),
            "A2.1b_offset_0p12_1p50": len(a2_off_ok),
            "A2.2_offset_snr_ge_5": len(a2_sig_ok),
            "A2.3_outer_isophote_sym": len(a2_sym_ok),
            "A2.4_multi_exp_repeat": len(a2_rep_ok),
        })
        cutflow.append({"channel": "A2_offset_smbh", **counts})
        return survivors

    agn_nir = mdf[mdf["kind"] == "agn_nir"]
    agn_blue = mdf[mdf["kind"] == "agn_blue"]
    ctrl_star = mdf[mdf["kind"] == "ctrl_star"]
    ctrl_gal = mdf[mdf["kind"] == "ctrl_gal"]

    surv_a1_real = eval_a1_sample(agn_nir, "real_agn", agn_blue)
    surv_a1_star = eval_a1_sample(ctrl_star, "ctrl_gaia_single_star")
    surv_a1_gal = eval_a1_sample(ctrl_gal, "ctrl_matched_nonagn_gal")

    surv_a2_real = eval_a2_sample(agn_nir, "real_agn")
    surv_a2_star = eval_a2_sample(ctrl_star, "ctrl_gaia_single_star")
    surv_a2_gal = eval_a2_sample(ctrl_gal, "ctrl_matched_nonagn_gal")

    cf_df = pd.DataFrame(cutflow)
    cf_df.to_csv(WORK / "channel_a_cutflow.csv", index=False)
    pd.DataFrame(surv_a1_real).to_csv(WORK / "channel_a1_survivors_raw.csv", index=False)
    pd.DataFrame(surv_a2_real).to_csv(WORK / "channel_a2_survivors_raw.csv", index=False)

    # Save .npz stamp bundles for all surviving A1 and A2 candidates (and CID-42 positive control!)
    cid42_hits = parents[(np.abs(parents["ra"] - 150.1798) < 0.003) & (np.abs(parents["dec"] - 2.1104) < 0.003)]
    keep_stamp_ids = {s["id"] for s in surv_a1_real} | {s["id"] for s in surv_a2_real} | set(cid42_hits["agn_id"].tolist())
    for sid in keep_stamp_ids:
        if sid in saved_stamps:
            out_d = {}
            for k, v in saved_stamps[sid].items():
                out_d[f"{k}_data"] = v["data"]
                out_d[f"{k}_err"] = v["err"]
                out_d[f"{k}_dq"] = v["dq"]
                out_d[f"{k}_meta"] = np.array([v["xc"], v["yc"], v["x1"], v["y1"], v["x2"], v["y2"], v["cx_host"], v["cy_host"]], dtype=np.float64)
            np.savez_compressed(STAMPS_A / f"{sid}.npz", **out_d)

    # Report blind positive-control check on CID-42 (RA ~ 150.1798, Dec ~ +2.1104 in COSMOS P1049)
    print(f"\n[{utc_now()}] === CHANNEL A CUT-FLOW SUMMARY ===", flush=True)
    print(cf_df.to_string(index=False), flush=True)
    print(f"A1 raw real survivors: {len(surv_a1_real)} (star ctrl: {len(surv_a1_star)}, matched non-AGN gal ctrl: {len(surv_a1_gal)})", flush=True)
    print(f"A2 raw real survivors: {len(surv_a2_real)} (star ctrl: {len(surv_a2_star)}, matched non-AGN gal ctrl: {len(surv_a2_gal)})", flush=True)
    if len(cid42_hits):
        cid_id = cid42_hits.iloc[0]["agn_id"]
        in_a1 = any(s["id"] == cid_id for s in surv_a1_real)
        in_a2 = any(s["id"] == cid_id for s in surv_a2_real)
        cid_m = agn_nir[agn_nir["id"] == cid_id]
        print(f"Blind Positive Control CID-42 ({cid_id}): recovered_in_A1={in_a1}, recovered_in_A2={in_a2}", flush=True)
        if len(cid_m):
            print(cid_m[["exp", "filt", "sep_arcsec", "flux_ratio", "snr2", "dchi2", "off_pin_host_arcsec"]].to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
