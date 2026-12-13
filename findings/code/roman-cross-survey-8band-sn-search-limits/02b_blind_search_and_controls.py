#!/usr/bin/env python3
"""02b_blind_search_and_controls.py: Cluster multi-band Roman L4 detections and apply identical
frozen cuts (C1, C2a, C2b, C2c+C6) across:
  - Real Host-Galaxy Search (Tier-A + Tier-L)
  - Control C: Displaced-Host (+/-30" x 4 realizations)
  - Control B: Off-Galaxy Field Point-Source Control (>20" from any galaxy)
  - Control A: Reverse ("Archival-Excess / Historical-SN") Control (Legacy DR10 PSFs disappearing in Roman)
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import sys
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate, ang_sep_arcsec

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
FILTERS_ALL = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]


def unit_xyz(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    r = np.radians(ra_deg)
    d = np.radians(dec_deg)
    cd = np.cos(d)
    return np.column_stack([cd * np.cos(r), cd * np.sin(r), np.sin(d)])


def chord_from_arcsec(as_val: float) -> float:
    return 2.0 * math.sin(math.radians(as_val / 3600.0) / 2.0)


def cluster_roman_detections(df_raw: pd.DataFrame, match_rad_as: float = 0.18) -> pd.DataFrame:
    """Cluster single-band Roman L4 skycell detections into unique multi-band sources.
    First deduplicate dual-named skycells of the exact same (prog, visit, filt) within 0.10",
    then greedy-cluster by descending SNR within match_rad_as (0.18").
    """
    if len(df_raw) == 0:
        return pd.DataFrame()

    df = df_raw.copy()
    df["snr"] = df["psf_flux"].astype(float) / df["psf_flux_err"].astype(float)
    df = df[np.isfinite(df["snr"]) & (df["snr"] >= 5.0)].copy()
    if len(df) == 0:
        return pd.DataFrame()

    df = df.sort_values("snr", ascending=False).reset_index(drop=True)
    ra = df["ra_best"].to_numpy(float)
    dec = df["dec_best"].to_numpy(float)
    xyz = unit_xyz(ra, dec)
    tree = cKDTree(xyz)
    rad_c = chord_from_arcsec(match_rad_as)

    assigned = np.full(len(df), -1, dtype=np.int32)
    clusters: list[list[int]] = []
    for i in range(len(df)):
        if assigned[i] >= 0:
            continue
        nbrs = tree.query_ball_point(xyz[i], rad_c)
        cid = len(clusters)
        members = []
        for j in nbrs:
            if assigned[j] < 0:
                assigned[j] = cid
                members.append(j)
        clusters.append(members)

    # Extract arrays for fast per-cluster aggregation
    fld_a = df["field"].to_numpy()
    sc_a = df["skycell"].to_numpy()
    pr_a = df["prog"].astype(str).to_numpy()
    vis_a = df["visit"].astype(str).to_numpy()
    fl_a = df["filt"].astype(str).to_numpy()
    flx_a = df["psf_flux"].to_numpy(float)
    err_a = df["psf_flux_err"].to_numpy(float)
    snr_a = df["snr"].to_numpy(float)
    ap2_a = df["aper02_flux"].to_numpy(float) if "aper02_flux" in df else np.full(len(df), np.nan)
    r50_a = df["fluxfrac_radius_50"].to_numpy(float)
    shp_a = df["sharpness"].to_numpy(float)
    rnd_a = df["roundness1"].to_numpy(float)
    ext_a = df["is_extended"].astype(bool).to_numpy()
    pflg_a = df["psf_flags"].fillna(0).to_numpy(np.int64)

    out_rows = []
    for cid, mem in enumerate(clusters):
        # Deduplicate dual-named skycells of identical (prog, visit, filt): keep highest SNR
        seen_pvf: dict[tuple[str, str, str], int] = {}
        for j in mem:
            k = (pr_a[j], vis_a[j], fl_a[j])
            if k not in seen_pvf or snr_a[j] > snr_a[seen_pvf[k]]:
                seen_pvf[k] = j
        uniq = list(seen_pvf.values())

        # Weighted centroid (weights = snr^2 capped at 400)
        w = np.minimum(snr_a[uniq] ** 2, 400.0)
        ra_m = float(np.average(ra[uniq], weights=w))
        dec_m = float(np.average(dec[uniq], weights=w))
        if len(uniq) > 1:
            seps = [ang_sep_arcsec(ra_m, dec_m, float(ra[j]), float(dec[j])) for j in uniq]
            astrom_rms = float(np.sqrt(np.mean(np.square(seps))))
            astrom_max = float(np.max(seps))
        else:
            astrom_rms = 0.0
            astrom_max = 0.0

        # Per-filter stats
        by_f: dict[str, list[int]] = {}
        for j in uniq:
            by_f.setdefault(fl_a[j], []).append(j)

        rec: dict = {
            "cluster_id": cid,
            "field": str(fld_a[uniq[0]]),
            "skycell": str(sc_a[uniq[0]]),
            "ra": round(ra_m, 7),
            "dec": round(dec_m, 7),
            "n_det_uniq": len(uniq),
            "n_visits_uniq": len({(pr_a[j], vis_a[j]) for j in uniq}),
            "n_progs_uniq": len({pr_a[j] for j in uniq}),
            "progs": ",".join(sorted({pr_a[j] for j in uniq})),
            "astrom_rms_as": round(astrom_rms, 4),
            "astrom_max_as": round(astrom_max, 4),
            "med_r50_as": round(float(np.nanmedian(r50_a[uniq])), 4),
            "med_sharp": round(float(np.nanmedian(shp_a[uniq])), 4),
            "med_round1": round(float(np.nanmedian(rnd_a[uniq])), 4),
            "frac_not_ext": round(float(np.mean(~ext_a[uniq])), 3),
            "n_psf_flag0": int(np.sum(pflg_a[uniq] == 0)),
        }
        ratios = [flx_a[j] / ap2_a[j] for j in uniq if np.isfinite(ap2_a[j]) and ap2_a[j] > 0]
        rec["med_psf_over_ap02"] = round(float(np.median(ratios)), 3) if ratios else np.nan

        n_f6 = 0
        filts_6 = []
        for fl in FILTERS_ALL:
            js = by_f.get(fl, [])
            if not js:
                rec[f"flux_{fl}"] = np.nan
                rec[f"err_{fl}"] = np.nan
                rec[f"mag_{fl}"] = np.nan
                rec[f"snr_{fl}"] = np.nan
                continue
            iv = 1.0 / np.square(err_a[js])
            f_mean = float(np.sum(flx_a[js] * iv) / np.sum(iv))
            e_mean = float(1.0 / np.sqrt(np.sum(iv)))
            s_comb = f_mean / e_mean
            m_ab = float(31.4 - 2.5 * np.log10(max(f_mean, 1e-3)))
            rec[f"flux_{fl}"] = round(f_mean, 2)
            rec[f"err_{fl}"] = round(e_mean, 2)
            rec[f"mag_{fl}"] = round(m_ab, 3)
            rec[f"snr_{fl}"] = round(s_comb, 2)
            if s_comb >= 6.0:
                n_f6 += 1
                filts_6.append(fl)

        rec["n_filters_snr6"] = n_f6
        rec["filters_snr6"] = ",".join(filts_6)

        # If observed in both 1093 and 1009 (F8_Her), record inter-program mag delta & shift!
        j_1093 = [j for j in uniq if pr_a[j] == "1093"]
        j_1009 = [j for j in uniq if pr_a[j] == "1009"]
        if j_1093 and j_1009:
            ra93 = float(np.median(ra[j_1093]))
            dec93 = float(np.median(dec[j_1093]))
            ra09 = float(np.median(ra[j_1009]))
            dec09 = float(np.median(dec[j_1009]))
            rec["sep_1093_1009_as"] = round(ang_sep_arcsec(ra93, dec93, ra09, dec09), 4)
        else:
            rec["sep_1093_1009_as"] = np.nan

        out_rows.append(rec)

    return pd.DataFrame(out_rows)


def attach_archival_veto(
    cands: pd.DataFrame,
    leg_fp: pd.DataFrame,
    pm_tree_2026: cKDTree,
    pm_sub: pd.DataFrame,
    static_tree: cKDTree,
) -> pd.DataFrame:
    """Attach nearest static Legacy DR10 match (<1.5") and nearest J2016->2026.84 propagated high-PM star (<1.5")."""
    if len(cands) == 0:
        return cands
    c = cands.copy()
    c_xyz = unit_xyz(c["ra"].to_numpy(float), c["dec"].to_numpy(float))

    # 1. Propagated high-PM star match
    if len(pm_sub):
        d_pm, i_pm = pm_tree_2026.query(c_xyz, k=1)
        sep_pm = np.degrees(2.0 * np.arcsin(np.minimum(1.0, d_pm / 2.0))) * 3600.0
        c["pm_star_sep_as"] = np.round(sep_pm, 3)
        c["pm_star_mag_r"] = pm_sub["mag_r"].to_numpy(float)[i_pm]
        c["pm_star_mag_z"] = pm_sub["mag_z"].to_numpy(float)[i_pm]
        c["pm_star_pmtot"] = pm_sub["pm_tot"].to_numpy(float)[i_pm]
    else:
        c["pm_star_sep_as"] = 99.0
        c["pm_star_mag_r"] = 99.0
        c["pm_star_mag_z"] = 99.0
        c["pm_star_pmtot"] = 0.0

    # 2. Static Legacy DR10 match (up to k=2 nearest within 2.0", so if k=0 is the host center itself we also see k=1!)
    d_st, i_st = static_tree.query(c_xyz, k=2)
    sep0 = np.degrees(2.0 * np.arcsin(np.minimum(1.0, d_st[:, 0] / 2.0))) * 3600.0
    sep1 = np.degrees(2.0 * np.arcsin(np.minimum(1.0, d_st[:, 1] / 2.0))) * 3600.0
    c["leg0_uid"] = leg_fp["ls_uid"].to_numpy()[i_st[:, 0]]
    c["leg0_sep_as"] = np.round(sep0, 3)
    c["leg0_type"] = leg_fp["type"].to_numpy()[i_st[:, 0]]
    c["leg0_mag_g"] = leg_fp["mag_g"].to_numpy(float)[i_st[:, 0]]
    c["leg0_mag_r"] = leg_fp["mag_r"].to_numpy(float)[i_st[:, 0]]
    c["leg0_mag_z"] = leg_fp["mag_z"].to_numpy(float)[i_st[:, 0]]
    c["leg0_mag_w1"] = leg_fp["mag_w1"].to_numpy(float)[i_st[:, 0]]
    c["leg0_depth5_r"] = leg_fp["depth5_r"].to_numpy(float)[i_st[:, 0]]
    c["leg0_depth5_z"] = leg_fp["depth5_z"].to_numpy(float)[i_st[:, 0]]

    c["leg1_uid"] = leg_fp["ls_uid"].to_numpy()[i_st[:, 1]]
    c["leg1_sep_as"] = np.round(sep1, 3)
    c["leg1_type"] = leg_fp["type"].to_numpy()[i_st[:, 1]]
    c["leg1_mag_r"] = leg_fp["mag_r"].to_numpy(float)[i_st[:, 1]]
    c["leg1_mag_z"] = leg_fp["mag_z"].to_numpy(float)[i_st[:, 1]]
    return c


def evaluate_cuts_for_hosts(
    cands: pd.DataFrame,
    hosts_df: pd.DataFrame,
    label: str,
    is_tier_l: bool = False,
) -> tuple[pd.DataFrame, dict]:
    """Match clustered Roman sources to host annuli (C1) and evaluate C2a, C2b, C2c+C6 identically."""
    counts = {"label": label, "n_hosts": len(hosts_df), "C1_in_annulus": 0, "C2a_ge3_filts": 0,
              "C2b_compact_psf": 0, "C6_pm_veto_pass": 0, "C6_archival_veto_pass": 0,
              "pass_Track_O": 0, "pass_Track_IR": 0}
    if len(cands) == 0 or len(hosts_df) == 0:
        return pd.DataFrame(), counts

    h_ra = hosts_df["ra"].to_numpy(float)
    h_dec = hosts_df["dec"].to_numpy(float)
    h_xyz = unit_xyz(h_ra, h_dec)
    rmax_global = 120.0 if is_tier_l else 12.0
    c_ra = cands["ra"].to_numpy(float)
    c_dec = cands["dec"].to_numpy(float)
    c_tree = cKDTree(unit_xyz(c_ra, c_dec))

    h_rmax = hosts_df["r_search_max_as"].to_numpy(float)
    h_rmin = hosts_df["r_search_min_as"].to_numpy(float) if "r_search_min_as" in hosts_df else np.full(len(hosts_df), 0.25)
    uid_col = "pgc_name" if is_tier_l else ("ls_uid" if "ls_uid" in hosts_df.columns else "host_ls_uid")
    h_uid = hosts_df[uid_col].astype(str).to_numpy()
    h_d5r = hosts_df["depth5_r"].to_numpy(float) if "depth5_r" in hosts_df else np.full(len(hosts_df), 24.0)
    h_d5z = hosts_df["depth5_z"].to_numpy(float) if "depth5_z" in hosts_df else np.full(len(hosts_df), 23.2)

    # Map each qualifying candidate to its nearest qualifying host
    best_for_cand: dict[int, tuple[float, int]] = {}
    for hi, c_hits in enumerate(c_tree.query_ball_point(h_xyz, chord_from_arcsec(rmax_global))):
        if not c_hits:
            continue
        rmin_i, rmax_i = float(h_rmin[hi]), float(h_rmax[hi])
        hra_i, hdec_i = float(h_ra[hi]), float(h_dec[hi])
        for ci in c_hits:
            sep = ang_sep_arcsec(float(c_ra[ci]), float(c_dec[ci]), hra_i, hdec_i)
            if rmin_i <= sep <= rmax_i:
                prev = best_for_cand.get(ci)
                if prev is None or sep < prev[0]:
                    best_for_cand[ci] = (sep, hi)

    matched_rows = []
    for ci in sorted(best_for_cand):
        best_sep, best_hi = best_for_cand[ci]
        row = cands.iloc[ci].to_dict()
        row["host_id"] = h_uid[best_hi]
        row["host_ra"] = round(float(h_ra[best_hi]), 6)
        row["host_dec"] = round(float(h_dec[best_hi]), 6)
        row["host_sep_as"] = round(best_sep, 3)
        row["host_rmax_as"] = float(h_rmax[best_hi])
        row["host_depth5_r"] = float(h_d5r[best_hi]) if np.isfinite(h_d5r[best_hi]) else float(row["leg0_depth5_r"])
        row["host_depth5_z"] = float(h_d5z[best_hi]) if np.isfinite(h_d5z[best_hi]) else float(row["leg0_depth5_z"])
        if not is_tier_l and "mag_r" in hosts_df.columns:
            row["host_mag_r"] = float(hosts_df.iloc[best_hi]["mag_r"])
            row["host_shape_r"] = float(hosts_df.iloc[best_hi]["shape_r"])
            row["host_z_spec"] = float(hosts_df.iloc[best_hi]["z_spec"]) if "z_spec" in hosts_df.columns and pd.notna(hosts_df.iloc[best_hi]["z_spec"]) else np.nan
        else:
            row["host_mag_r"] = np.nan
            row["host_shape_r"] = float(hosts_df.iloc[best_hi]["r25_as"]) if "r25_as" in hosts_df.columns else np.nan
            row["host_z_spec"] = np.nan
        matched_rows.append(row)

    df = pd.DataFrame(matched_rows)
    counts["C1_in_annulus"] = len(df)
    if len(df) == 0:
        return df, counts

    # C2a: >=3 Roman filters at SNR>=6
    df = df[df["n_filters_snr6"] >= 3].copy()
    counts["C2a_ge3_filts"] = len(df)
    if len(df) == 0:
        return df, counts

    # C2b: Compact PSF morphology + sub-diffraction single-pixel hot-defect floor + F146 broadband consistency (Amendments A1 & A3)
    inband_med = df[["mag_f106", "mag_f129", "mag_f158", "mag_f184"]].median(axis=1)
    f146_ok = df["mag_f146"].isna() | inband_med.isna() | ((df["mag_f146"] - inband_med).abs() <= 1.20)
    m_psf = (
        (df["med_r50_as"] >= 0.092)
        & (df["med_r50_as"] <= 0.30)
        & (df["med_sharp"] >= 0.18)
        & (df["med_sharp"] <= 1.60)
        & (df["med_round1"].abs() <= 0.90)
        & ((df["frac_not_ext"] >= 0.50) | (df["med_psf_over_ap02"].fillna(0.0) >= 0.45))
        & f146_ok
    )
    df = df[m_psf].copy()
    counts["C2b_compact_psf"] = len(df)
    if len(df) == 0:
        return df, counts

    # C6_pm: High proper-motion star veto (propagated J2016->2026.84 within 1.2") & Legacy bright-star BAILOUT hole veto (leg0_sep_as <= 15.0")
    m_pm_ok = (df["pm_star_sep_as"] > 1.2) & (df["leg0_sep_as"] <= 15.0)
    df = df[m_pm_ok].copy()
    counts["C6_pm_veto_pass"] = len(df)
    if len(df) == 0:
        return df, counts

    # Evaluate C2c + C6_static (Track O and Track IR)
    track_o = []
    track_ir = []
    delta_arch_list = []
    matched_band_list = []

    for r in df.itertuples():
        # Identify non-host static Legacy counterpart within 0.8"
        has_counterpart = False
        cp_mag_g, cp_mag_r, cp_mag_z, cp_mag_w1 = 99.0, 99.0, 99.0, 99.0
        if r.leg0_sep_as <= 0.8 and str(r.leg0_uid) != str(r.host_id):
            has_counterpart = True
            cp_mag_g, cp_mag_r, cp_mag_z, cp_mag_w1 = float(r.leg0_mag_g), float(r.leg0_mag_r), float(r.leg0_mag_z), float(r.leg0_mag_w1)
        elif r.leg1_sep_as <= 0.8 and str(r.leg1_uid) != str(r.host_id):
            has_counterpart = True
            cp_mag_r, cp_mag_z = float(r.leg1_mag_r), float(r.leg1_mag_z)

        cp_min_opt = min(m for m in (cp_mag_g, cp_mag_r, cp_mag_z) if m < 90.0) if any(m < 90.0 for m in (cp_mag_g, cp_mag_r, cp_mag_z)) else 99.0
        cp_min_any = min(m for m in (cp_mag_g, cp_mag_r, cp_mag_z, cp_mag_w1) if m < 90.0) if any(m < 90.0 for m in (cp_mag_g, cp_mag_r, cp_mag_z, cp_mag_w1)) else 99.0

        d5r = float(r.host_depth5_r) if np.isfinite(r.host_depth5_r) else 23.8
        d5z = float(r.host_depth5_z) if np.isfinite(r.host_depth5_z) else 23.0

        # Track O evaluation
        m_opt_candidates = []
        if np.isfinite(r.mag_f062) and r.snr_f062 >= 6.0:
            m_opt_candidates.append(("f062_vs_r", float(r.mag_f062), cp_mag_r, d5r))
        if np.isfinite(r.mag_f087) and r.snr_f087 >= 6.0:
            m_opt_candidates.append(("f087_vs_z", float(r.mag_f087), cp_mag_z, d5z))
        if np.isfinite(r.mag_f106) and r.snr_f106 >= 6.0:
            m_opt_candidates.append(("f106_vs_z", float(r.mag_f106), cp_mag_z, d5z))
        if np.isfinite(r.mag_f129) and r.snr_f129 >= 6.0 and not m_opt_candidates:
            m_opt_candidates.append(("f129_vs_z", float(r.mag_f129), cp_mag_z, d5z))

        # Strict C6 static-counterpart rule: if a pre-2026 static counterpart exists within 0.8",
        # EVERY valid matched band (and cp_min_opt vs best Roman optical mag) must show >= 2.0 mag brightening!
        rom_min_opt = min((x[1] for x in m_opt_candidates), default=99.0)
        global_cp_ok = True
        if has_counterpart:
            if cp_min_opt < 90.0 and (cp_min_opt - rom_min_opt) < 2.0:
                global_cp_ok = False
            for _, m_rom, m_cp, _ in m_opt_candidates:
                if m_cp < 90.0 and (m_cp - m_rom) < 2.0:
                    global_cp_ok = False

        pass_o = False
        best_dmag = -99.0
        best_btag = ""
        for btag, m_rom, m_cp, d5 in m_opt_candidates:
            bright_enough = ((m_rom <= 22.8) and (m_rom <= d5 - 0.8)) or (m_rom <= d5 - 2.0)
            dmag = (m_cp - m_rom) if (has_counterpart and m_cp < 90.0) else ((cp_min_opt - m_rom) if (has_counterpart and cp_min_opt < 90.0) else (d5 - m_rom))
            if dmag > best_dmag:
                best_dmag = dmag
                best_btag = btag
            if bright_enough and global_cp_ok and (dmag >= 2.0 or (not has_counterpart)):
                pass_o = True

        # Track IR evaluation (dust-obscured NIR SNe: >=2 long-NIR bands <=22.5, red colour >=1.2 mag or optical dropout, no pre-2026 counterpart)
        nir_mags = [getattr(r, f"mag_{b}") for b in ("f129", "f146", "f158", "f184", "f213")
                    if np.isfinite(getattr(r, f"mag_{b}")) and getattr(r, f"snr_{b}") >= 6.0]
        n_nir_bright = sum(1 for m in nir_mags if m <= 22.5)
        m_nir_ref = float(r.mag_f158) if np.isfinite(r.mag_f158) else (float(r.mag_f184) if np.isfinite(r.mag_f184) else (min(nir_mags) if nir_mags else 99.0))
        m_opt_ref = float(r.mag_f062) if np.isfinite(r.mag_f062) else (float(r.mag_f087) if np.isfinite(r.mag_f087) else np.nan)
        is_red_or_dropout = (not np.isfinite(m_opt_ref)) or ((m_opt_ref - m_nir_ref) >= 1.2)
        no_arch_ir = (not has_counterpart or (cp_min_any - m_nir_ref >= 2.0)) and (cp_mag_w1 > m_nir_ref + 1.5 or cp_mag_w1 > 21.5)
        pass_ir = (n_nir_bright >= 2) and is_red_or_dropout and no_arch_ir

        track_o.append(pass_o)
        track_ir.append(pass_ir)
        delta_arch_list.append(round(best_dmag, 3) if best_dmag > -90 else np.nan)
        matched_band_list.append(best_btag if best_btag else "NIR_only")

    df["pass_Track_O"] = track_o
    df["pass_Track_IR"] = track_ir
    df["delta_arch_mag"] = delta_arch_list
    df["matched_band"] = matched_band_list
    df_surv = df[df["pass_Track_O"] | df["pass_Track_IR"]].copy().reset_index(drop=True)

    counts["C6_archival_veto_pass"] = len(df_surv)
    counts["pass_Track_O"] = int(df_surv["pass_Track_O"].sum())
    counts["pass_Track_IR"] = int(df_surv["pass_Track_IR"].sum())
    return df_surv, counts


def main():
    wait_for_load_gate(25.5, label="02b_blind_search")
    hosts_a = pd.read_parquet(WORK_DIR / "hosts_tierA.parquet")
    hosts_l = pd.read_parquet(WORK_DIR / "hosts_tierL.parquet")
    disp_all = pd.read_parquet(WORK_DIR / "displaced_hosts_controlC.parquet")
    rev_pool = pd.read_parquet(WORK_DIR / "reverse_control_pool.parquet")
    leg_fp = pd.read_parquet(WORK_DIR / "legacy_in_footprint.parquet")
    df_near = pd.read_parquet(WORK_DIR / "roman_l4_near_targets.parquet", columns=["field", "filt", "ra_best", "dec_best", "psf_flux"])
    df_ctrlB_raw = pd.read_parquet(WORK_DIR / "roman_l4_field_stars_ctrlB.parquet")

    # Build static Legacy tree & J2016->2026.84 propagated proper-motion star tree
    static_tree = cKDTree(unit_xyz(leg_fp["ra"].to_numpy(float), leg_fp["dec"].to_numpy(float)))
    pmra = leg_fp["pmra"].fillna(0.0).to_numpy(float)
    pmdec = leg_fp["pmdec"].fillna(0.0).to_numpy(float)
    pm_tot = np.hypot(pmra, pmdec)
    m_pm = pm_tot >= 25.0  # >=25 mas/yr (~0.27" shift over 10.84 yr)
    pm_sub = leg_fp[m_pm].copy().reset_index(drop=True)
    if len(pm_sub):
        pm_sub["pm_tot"] = pm_tot[m_pm]
        dt_yr = 2026.84 - np.where(pm_sub.get("ref_epoch", pd.Series(np.zeros(len(pm_sub)))).fillna(0.0) > 1990,
                                   pm_sub.get("ref_epoch", 2016.0), 2016.0)
        cos_d = np.maximum(0.1, np.cos(np.radians(pm_sub["dec"].to_numpy(float))))
        ra_26 = (pm_sub["ra"].to_numpy(float) + (pm_sub["pmra"].to_numpy(float) * 1e-3 / 3600.0 / cos_d) * dt_yr) % 360.0
        dec_26 = np.clip(pm_sub["dec"].to_numpy(float) + (pm_sub["pmdec"].to_numpy(float) * 1e-3 / 3600.0) * dt_yr, -89.99, 89.99)
        pm_tree_2026 = cKDTree(unit_xyz(ra_26, dec_26))
    else:
        pm_tree_2026 = cKDTree(np.array([[1.0, 0.0, 0.0]]))

    clust_cache = WORK_DIR / "roman_clustered_near_targets.parquet"
    if clust_cache.exists():
        print("Loading cached roman_clustered_near_targets.parquet...", flush=True)
        cands_near = pd.read_parquet(clust_cache)
        print(f"Loaded {len(cands_near)} unique clustered Roman sources near targets!", flush=True)
    else:
        print("Clustering multi-band Roman detections near targets (psf_flux >= 120 nJy / AB <= 26.20, per field)...", flush=True)
        df_for_clust = df_near[df_near["psf_flux"].astype(float) >= 120.0].copy()
        clust_parts = []
        for fld_k, g_f in df_for_clust.groupby("field"):
            cp = cluster_roman_detections(g_f, match_rad_as=0.18)
            if len(cp):
                clust_parts.append(cp)
        cands_near = pd.concat(clust_parts, ignore_index=True) if clust_parts else pd.DataFrame()
        if len(cands_near):
            cands_near["cluster_id"] = np.arange(len(cands_near), dtype=np.int32)
        print(f"Unique clustered Roman sources near targets (SNR>=5, AB<=26.2): {len(cands_near)} (from {len(df_for_clust)}/{len(df_near)} rows)", flush=True)
        cands_near = attach_archival_veto(cands_near, leg_fp, pm_tree_2026, pm_sub, static_tree)
        cands_near.to_parquet(clust_cache, index=False)

    # 1. REAL SEARCH: Tier-A + Tier-L
    surv_a, cnt_a = evaluate_cuts_for_hosts(cands_near, hosts_a, "Real_TierA_Hosts", is_tier_l=False)
    surv_l, cnt_l = evaluate_cuts_for_hosts(cands_near, hosts_l, "Real_TierL_NearbyGalaxies", is_tier_l=True)
    # Remove any Tier-L survivor already in Tier-A (by cluster_id)
    if len(surv_l) and len(surv_a):
        surv_l = surv_l[~surv_l["cluster_id"].isin(set(surv_a["cluster_id"]))].reset_index(drop=True)
        cnt_l["C6_archival_veto_pass"] = len(surv_l)

    cutflow_rows = [cnt_a, cnt_l]

    # 2. CONTROL C: Displaced-Host Search (+/-30" x 4 shifts)
    disp_surv_list = []
    for tag, g_disp in disp_all.groupby("shift_tag"):
        s_d, c_d = evaluate_cuts_for_hosts(cands_near, g_disp.reset_index(drop=True), f"CtrlC_Displaced_{tag}", is_tier_l=False)
        cutflow_rows.append(c_d)
        if len(s_d):
            s_d["shift_tag"] = tag
            disp_surv_list.append(s_d)
    df_disp_surv = pd.concat(disp_surv_list, ignore_index=True) if disp_surv_list else pd.DataFrame()

    # 3. CONTROL B: Off-Galaxy Field Point-Source Control (>20" from any galaxy)
    print("Clustering Off-Galaxy Field Point-Source Control B...", flush=True)
    cands_ctrlB = cluster_roman_detections(df_ctrlB_raw, match_rad_as=0.18)
    cands_ctrlB = attach_archival_veto(cands_ctrlB, leg_fp, pm_tree_2026, pm_sub, static_tree)
    # Apply C2a + C2b + Track O brightness (<=22.8 in F062/F087) identically to Control B
    cb_ge3 = cands_ctrlB[cands_ctrlB["n_filters_snr6"] >= 3].copy()
    cb_inb = cb_ge3[["mag_f106", "mag_f129", "mag_f158", "mag_f184"]].median(axis=1)
    cb_f146_ok = cb_ge3["mag_f146"].isna() | cb_inb.isna() | ((cb_ge3["mag_f146"] - cb_inb).abs() <= 1.20)
    cb_psf = cb_ge3[
        (cb_ge3["med_r50_as"] >= 0.092)
        & (cb_ge3["med_r50_as"] <= 0.30)
        & (cb_ge3["med_sharp"] >= 0.18)
        & (cb_ge3["med_sharp"] <= 1.60)
        & (cb_ge3["med_round1"].abs() <= 0.90)
        & ((cb_ge3["frac_not_ext"] >= 0.50) | (cb_ge3["med_psf_over_ap02"].fillna(0.0) >= 0.45))
        & cb_f146_ok
        & (cb_ge3["leg0_sep_as"] <= 15.0)
    ].copy()
    m_opt_b = cb_psf[["mag_f062", "mag_f087"]].min(axis=1)
    cb_mag = cb_psf[m_opt_b.notna() & (m_opt_b >= 19.5) & (m_opt_b <= 22.8)].copy()
    cb_mag["m_opt_best"] = m_opt_b.loc[cb_mag.index]
    cp_min_b = cb_mag[["leg0_mag_g", "leg0_mag_r", "leg0_mag_z"]].min(axis=1)
    cb_no_static = cb_mag[(cb_mag["leg0_sep_as"] > 0.8) | ((cp_min_b - cb_mag["m_opt_best"]) >= 2.0)].copy()
    cb_after_pm = cb_no_static[cb_no_static["pm_star_sep_as"] > 1.2].copy()
    ctrlB_summary = {
        "n_clustered_ctrlB": len(cands_ctrlB),
        "n_C2a_ge3_filts": len(cb_ge3),
        "n_C2b_compact_psf": len(cb_psf),
        "n_19p5_to_22p8_F062_F087": len(cb_mag),
        "n_archival_static_dropouts_before_PM_veto": len(cb_no_static),
        "n_caught_by_Gaia_Legacy_PM_propagation": int(len(cb_no_static) - len(cb_after_pm)),
        "n_residual_field_dropouts_after_PM_veto": len(cb_after_pm),
        "false_dropout_rate_after_PM": round(len(cb_after_pm) / max(len(cb_mag), 1), 5),
    }
    cb_after_pm.to_parquet(WORK_DIR / "ctrlB_field_dropouts.parquet", index=False)

    # 4. CONTROL A: Reverse ("Archival-Excess / Past-SN") Control
    rev_out = []
    n_rev_covered = 0
    if len(rev_pool) and len(cands_near):
        rev_opt = rev_pool[rev_pool["field"] != "F3_1009_UMa"].copy().reset_index(drop=True)
        df_near_pos = df_near[df_near["filt"].isin(["f062", "f087", "f106", "f146"])].copy().reset_index(drop=True)
        raw_tree = cKDTree(unit_xyz(df_near_pos["ra_best"].to_numpy(float), df_near_pos["dec_best"].to_numpy(float)))

        rev_xyz = unit_xyz(rev_opt["ra"].to_numpy(float), rev_opt["dec"].to_numpy(float))
        host_xyz_rev = unit_xyz(rev_opt["host_ra"].to_numpy(float), rev_opt["host_dec"].to_numpy(float))
        for idx, r in rev_opt.iterrows():
            m_leg = min(float(r["mag_r"]) if r["snr_r"] >= 6 else 99.0, float(r["mag_z"]) if r["snr_z"] >= 6 else 99.0)
            if m_leg > 22.8:
                continue
            host_cov = raw_tree.query_ball_point(host_xyz_rev[idx], chord_from_arcsec(2.0))
            if not host_cov:
                continue
            n_rev_covered += 1
            hits = raw_tree.query_ball_point(rev_xyz[idx], chord_from_arcsec(0.8))
            if not hits:
                d = r.to_dict()
                d["roman_min_mag"] = 99.0
                d["faded_dmag"] = round(25.0 - m_leg, 3)
                d["rev_status"] = "UNDETECTED_IN_ROMAN"
                rev_out.append(d)
            else:
                sub_r = df_near_pos.iloc[hits]
                flx_max = float(sub_r["psf_flux"].max())
                m_rom = 31.4 - 2.5 * math.log10(max(flx_max, 1e-3))
                if m_rom - m_leg >= 2.0:
                    d = r.to_dict()
                    d["roman_min_mag"] = round(m_rom, 3)
                    d["faded_dmag"] = round(m_rom - m_leg, 3)
                    d["rev_status"] = "FADED_GE_2MAG"
                    rev_out.append(d)
    df_rev_surv = pd.DataFrame(rev_out)
    df_rev_surv.to_parquet(WORK_DIR / "ctrlA_reverse_survivors.parquet", index=False)

    surv_all = pd.concat([surv_a, surv_l], ignore_index=True)
    surv_all.to_parquet(WORK_DIR / "stage1_survivors_pre_dither.parquet", index=False)
    df_disp_surv.to_parquet(WORK_DIR / "ctrlC_displaced_survivors.parquet", index=False)

    df_cf = pd.DataFrame(cutflow_rows)
    df_cf.to_csv(WORK_DIR / "cutflow_stage1.csv", index=False)
    (WORK_DIR / "ctrlB_summary.json").write_text(json.dumps(ctrlB_summary, indent=2))

    print("\n================ STAGE 1 CUTFLOW (C1 -> C2 -> C6) ================")
    print(df_cf.to_string(index=False))
    print("\n================ CONTROL B (OFF-GALAXY FIELD STARS) ================")
    print(json.dumps(ctrlB_summary, indent=2))
    print(f"\n================ CONTROL A (REVERSE ARCHIVAL-EXCESS) ================")
    print(f"Reverse pool with verified Roman host coverage: {n_rev_covered} -> Disappeared/faded >=2 mag in Roman: {len(df_rev_surv)}")
    print(f"\nStage-1 Real Survivors (Tier-A={len(surv_a)}, Tier-L={len(surv_l)}, total={len(surv_all)}) -> work/stage1_survivors_pre_dither.parquet")


if __name__ == "__main__":
    main()
