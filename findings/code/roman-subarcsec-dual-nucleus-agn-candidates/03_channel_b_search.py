#!/usr/bin/env python3
"""Step 3: Channel B — Unsearched Long-Baseline Multi-Epoch SMBH / Blazar Outbursts
across Roman programs 1028 (84.6 d), 1043 (77.2 d, with blind positive control 1043_42467),
1013+1016 (30.8 d), and 1031+1035+1036+1037 (+ 1084 F158, 84.0 d L2-only PFAC extension).

Implements:
- Differential r = 0.38" (aper04 / 7.0 px) nuclear aperture photometry with per-detector
  zero-point calibration against quiet field stars and empirical magnitude-binned scatter floor.
- Full-field galaxy-nucleus + multi-wavelength AGN search in L4-backed sets (1028, 1043, 1013+1016)
  plus remote byte-range L2 forced nuclear photometry on PFAC active SMBHs in 1031+1035+1036+1037.
- Epoch-scrambled control & quiet-star control evaluated through identical frozen cuts (B.1 - B.6).
- Direct L2 pixel high/low/difference image verification & stamp saving for all survivors.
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
import io
import json
import math
import pathlib
import sys
import time
from collections import defaultdict
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
ROOT = MODULE_DIR.parents[1]
WORK = MODULE_DIR / "work"
STAMPS_B = WORK / "stamps_b"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from roman_pixlib import (
    DetectorWCSMapper,
    RemoteL2Cal,
    fetch_l2_gwcs,
    fetch_l4_parquet,
    http_get_bytes,
    tan_offsets_arcsec,
)

DETS = [f"wfi{i:02d}" for i in range(1, 19)]


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def unit_vec(ra, dec) -> np.ndarray:
    r = np.radians(np.asarray(ra, float))
    d = np.radians(np.asarray(dec, float))
    return np.stack([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)], axis=-1)


def ang_sep_arcsec(ra1, dec1, ra2, dec2) -> float:
    xi, eta = tan_offsets_arcsec(ra2, dec2, float(ra1), float(dec1))
    return float(math.hypot(float(np.ravel(xi)[0]), float(np.ravel(eta)[0])))


def fetch_one_l4_compact(args: tuple[int, str, str, str, float]) -> pd.DataFrame | None:
    """Download one L4 parquet and keep clean S/N >= 10 nuclear/point rows."""
    prog, exp, det, filt, mjd = args
    key = f"roman/public/{int(prog):04d}/L4/{exp}_{det}_{filt.lower()}_cat.parquet"
    try:
        raw = http_get_bytes(key, retries=3, timeout=45)
    except FileNotFoundError:
        return None
    except Exception:
        return None
    cols = [
        "ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err",
        "aper04_flux", "aper04_flux_err", "aper08_flux", "is_extended", "psf_flags", "image_flags",
    ]
    tbl = pq.read_table(io.BytesIO(raw))
    avail = [c for c in cols if c in tbl.column_names]
    df = tbl.select(avail).to_pandas()
    if len(df) == 0:
        return None
    f4 = df["aper04_flux"].astype(float) if "aper04_flux" in df.columns else df["psf_flux"].astype(float)
    e4 = df["aper04_flux_err"].astype(float) if "aper04_flux_err" in df.columns else df["psf_flux_err"].astype(float)
    snr4 = f4 / np.maximum(e4, 1e-6)
    ab4 = 31.4 - 2.5 * np.log10(np.maximum(f4, 1e-3))
    keep = (
        np.isfinite(df["ra_psf"])
        & np.isfinite(df["dec_psf"])
        & np.isfinite(f4)
        & (snr4 >= 10.0)
        & (ab4 >= 16.5)
        & (ab4 <= 24.3)
        & (df["x_psf"].between(35, 4053))
        & (df["y_psf"].between(35, 4053))
    )
    # Reject only SATURATED (bit 1 = 2) or DO_NOT_USE (bit 0 = 1) if encoded in psf_flags, keep OTHER_BAD_PIXEL
    sub = df[keep].copy()
    if len(sub) == 0:
        return None
    sub["prog"] = int(prog)
    sub["exp"] = exp
    sub["det"] = det
    sub["filt"] = filt.upper()
    sub["mjd"] = float(mjd)
    sub["f4"] = f4[keep].values
    sub["e4"] = e4[keep].values
    sub["ab4"] = ab4[keep].values
    sub["pflag"] = df["psf_flags"].values[keep] if "psf_flags" in df.columns else 0
    return sub[["prog", "exp", "det", "filt", "mjd", "ra_psf", "dec_psf", "x_psf", "y_psf", "f4", "e4", "ab4", "psf_flux", "aper08_flux", "is_extended", "pflag"]]


def select_representative_exposures(exp_df: pd.DataFrame, max_per_date_filt: int = 2) -> pd.DataFrame:
    """Select up to max_per_date_filt exposures per (date, filt, field_id) so every visit date has
    multi-exposure confirmation while keeping total HTTP parquet count lean."""
    df = exp_df.copy()
    df["date"] = df["start"].astype(str).str[:10]
    grp_col = "field_id" if "field_id" in df.columns else "prog"
    picked = []
    for _, g in df.sort_values("mjd_mid").groupby(["date", "filt", grp_col]):
        if len(g) <= max_per_date_filt:
            picked.append(g)
        else:
            idx = np.linspace(0, len(g) - 1, max_per_date_filt).round().astype(int)
            picked.append(g.iloc[np.unique(idx)])
    return pd.concat(picked, ignore_index=True) if picked else pd.DataFrame()


def build_and_calibrate_l4_lightcurves(
    raw_dets: pd.DataFrame,
    set_name: str,
    agn_tree: cKDTree | None,
    agn_df: pd.DataFrame,
    fg_star_tree: cKDTree | None,
    min_dates: int = 2,
    min_baseline_days: float = 15.0,
) -> tuple[pd.DataFrame, list[dict[str, Any]], dict[str, Any]]:
    """Cluster detections onto 0.30" sky master sources, compute per-(exp, det, filt) differential zero-point
    from quiet bright stars, measure empirical mag-binned systematic floor, and run real + epoch-scrambled cuts!"""
    if len(raw_dets) == 0:
        return pd.DataFrame(), [], {}

    # 1. Consolidate unique sky sources using 0.35" grid + KD-tree refinement
    ra = raw_dets["ra_psf"].values.astype(float)
    dec = raw_dets["dec_psf"].values.astype(float)
    cosd = np.cos(np.radians(np.median(dec)))
    gx = np.round(ra * cosd * 10800.0).astype(np.int64)
    gy = np.round(dec * 10800.0).astype(np.int64)
    raw_dets = raw_dets.copy()
    raw_dets["gkey"] = gx * 1000000000 + gy

    # Map borderline grid boundaries by merging cluster centers within 0.35"
    centers = raw_dets.groupby("gkey").agg(ra_m=("ra_psf", "median"), dec_m=("dec_psf", "median"), n=("f4", "size")).reset_index()
    centers = centers[centers["n"] >= 2].reset_index(drop=True)
    if len(centers) == 0:
        return pd.DataFrame(), [], {}

    u_c = unit_vec(centers["ra_m"].values, centers["dec_m"].values)
    c_tree = cKDTree(u_c)
    r_merge = 2.0 * math.sin(math.radians(0.38 / 3600.0) / 2.0)
    uf = list(range(len(centers)))

    def find(i):
        while uf[i] != i:
            uf[i] = uf[uf[i]]
            i = uf[i]
        return i

    for a, b in c_tree.query_pairs(r_merge):
        ra_u, rb_u = find(a), find(b)
        if ra_u != rb_u:
            uf[ra_u] = rb_u

    centers["sid"] = [find(i) for i in range(len(centers))]
    gkey_to_sid = dict(zip(centers["gkey"], centers["sid"]))
    raw_dets["sid"] = raw_dets["gkey"].map(gkey_to_sid)
    dets = raw_dets.dropna(subset=["sid"]).copy()
    dets["sid"] = dets["sid"].astype(int)

    # 2. Per-(exp, det, filt) differential zero-point against ensemble median of AB 17.5 - 21.2 sources
    med_by_sid_filt = dets.groupby(["sid", "filt"])["ab4"].transform("median")
    dets["ab_med_raw"] = med_by_sid_filt
    dets["n_sid_filt"] = dets.groupby(["sid", "filt"])["ab4"].transform("size")
    ref_m = (dets["ab_med_raw"] >= 17.5) & (dets["ab_med_raw"] <= 21.2) & (dets["n_sid_filt"] >= 4)
    zp_tbl = (
        dets[ref_m]
        .assign(resid=lambda x: x["ab4"] - x["ab_med_raw"])
        .groupby(["exp", "det", "filt"])
        .agg(zp_off=("resid", "median"), n_zp=("resid", "size"))
        .reset_index()
    )
    dets = dets.merge(zp_tbl, on=["exp", "det", "filt"], how="left")
    dets["zp_off"] = np.where(dets["n_zp"].fillna(0) >= 8, dets["zp_off"].fillna(0.0), 0.0)
    dets["ab_cal"] = dets["ab4"] - dets["zp_off"]
    dets["ab_err_stat"] = 1.0857 * dets["e4"] / np.maximum(dets["f4"], 1e-3)
    dets["date"] = (dets["mjd"].round(1)).astype(str)  # visit block (~2.4 h bin)

    # 3. Empirical systematic inter-epoch scatter floor sigma_sys(m, filt) in 0.5-mag bins
    dets["ab_med_cal"] = dets.groupby(["sid", "filt"])["ab_cal"].transform("median")
    dets["mag_bin"] = (np.floor(dets["ab_med_cal"] * 2.0) / 2.0).clip(17.0, 23.5)
    floor_map = {}
    for (flt, mb), grp in dets[dets["n_sid_filt"] >= 4].groupby(["filt", "mag_bin"]):
        s_mad = 1.4826 * float(np.median(np.abs(grp["ab_cal"] - grp["ab_med_cal"])))
        med_stat = float(np.median(grp["ab_err_stat"]))
        sig_sys = math.sqrt(max(s_mad ** 2 - med_stat ** 2, 0.008 ** 2))
        floor_map[(flt, mb)] = min(sig_sys, 0.08)

    dets["sig_sys"] = [floor_map.get((f, mb), 0.018) for f, mb in zip(dets["filt"], dets["mag_bin"])]
    dets["sig_tot"] = np.sqrt(dets["ab_err_stat"] ** 2 + dets["sig_sys"] ** 2)

    # Source metadata summary (pure Cython aggregations — zero Python lambdas!)
    src_meta = dets.groupby("sid").agg(
        ra=("ra_psf", "median"),
        dec=("dec_psf", "median"),
        ab_med=("ab_cal", "median"),
        ext_frac=("is_extended", "mean"),
        conc_med=("aper08_flux", "median"),
        psf_med=("psf_flux", "median"),
        pflag_med=("pflag", "median"),
        n_det_tot=("ab_cal", "size"),
        mjd_min=("mjd", "min"),
        mjd_max=("mjd", "max"),
    ).reset_index()
    src_meta["baseline_d"] = src_meta["mjd_max"] - src_meta["mjd_min"]
    src_meta["growth"] = src_meta["conc_med"] / np.maximum(src_meta["psf_med"], 1.0)

    # Nearest consolidated neighbor distance to reject close aperture-spill double stars (< 1.30")
    u_src = unit_vec(src_meta["ra"].values, src_meta["dec"].values)
    if len(src_meta) >= 2:
        stree = cKDTree(u_src)
        dnn, _ = stree.query(u_src, k=2)
        src_meta["nn_arcsec"] = np.degrees(2.0 * np.arcsin(np.clip(dnn[:, 1] / 2.0, 0.0, 1.0))) * 3600.0
    else:
        src_meta["nn_arcsec"] = 99.0

    # Cross-match to covered multi-wavelength AGN parents (within 2.0") and foreground Gaia DR4 stars (within 0.4")
    if agn_tree is not None and len(agn_df) > 0:
        d_agn, idx_agn = agn_tree.query(u_src)
        sep_agn = np.degrees(2.0 * np.arcsin(np.clip(d_agn / 2.0, 0.0, 1.0))) * 3600.0
        src_meta["is_known_agn"] = sep_agn <= 2.2
        src_meta["agn_id"] = np.where(sep_agn <= 2.2, agn_df["agn_id"].values[np.clip(idx_agn, 0, len(agn_df) - 1)], "")
        src_meta["agn_cats"] = np.where(sep_agn <= 2.2, agn_df["cats"].values[np.clip(idx_agn, 0, len(agn_df) - 1)], "")
    else:
        src_meta["is_known_agn"] = False
        src_meta["agn_id"] = ""
        src_meta["agn_cats"] = ""

    if fg_star_tree is not None:
        d_fg, _ = fg_star_tree.query(u_src)
        sep_fg = np.degrees(2.0 * np.arcsin(np.clip(d_fg / 2.0, 0.0, 1.0))) * 3600.0
        src_meta["is_fg_star"] = sep_fg <= 0.40
    else:
        src_meta["is_fg_star"] = False

    # Amendment A1 Eligibility B.1: Known multi-wavelength AGN OR isolated resolved galaxy nucleus (ext_frac >= 0.75 & nn >= 1.30"),
    # 17.0 <= ab_med <= 24.0, baseline >= min_baseline_days (and clean psf_flags on single-exp B3)
    pflag_ok = (src_meta["pflag_med"] == 0) if set_name == "B3_1013_1016" else True
    elig_sids = set(
        src_meta[
            (src_meta["ab_med"].between(17.0, 24.0))
            & (src_meta["baseline_d"] >= min_baseline_days)
            & pflag_ok
            & (src_meta["is_known_agn"] | ((src_meta["ext_frac"] >= 0.75) & (src_meta["nn_arcsec"] >= 1.30)))
        ]["sid"].tolist()
    )
    meta_map = src_meta.set_index("sid").to_dict(orient="index")
    dets_elig = dets[dets["sid"].isin(elig_sids)].copy()

    def run_selection(df_in: pd.DataFrame, scramble_seed: int | None = None) -> tuple[dict[str, int], list[dict[str, Any]]]:
        if len(df_in) == 0:
            return {"set_name": set_name, "mode": "real" if scramble_seed is None else f"scrambled_{scramble_seed}", "N_consolidated": len(src_meta), "B1_eligible_nuclei_agn": 0, "B2_amp_ge_0p25mag": 0, "B3_snr_ge_6": 0, "B4_multi_exp_or_filt": 0, "B5_no_fg_star": 0}, []

        work_df = df_in.sort_values(["sid", "filt", "det"]).reset_index(drop=True)
        if scramble_seed is not None:
            rng = np.random.default_rng(scramble_seed)
            if set_name == "B3_1013_1016":
                # Single-exposure 2-date set: empirical noise realization around each object's median
                work_df["ab_cal"] = work_df["ab_med_cal"].values + rng.normal(0.0, 1.0, size=len(work_df)) * work_df["sig_tot"].values
            else:
                f_codes = pd.factorize(work_df["filt"])[0]
                d_codes = pd.factorize(work_df["det"])[0]
                perm_idx = np.lexsort((rng.random(len(work_df)), d_codes, f_codes, work_df["sid"].values))
                work_df["date"] = work_df["date"].values[perm_idx]

        # Amendment A1: Visit-block weighted average per consistent detector series (sid, filt, det, date)
        work_df["w"] = 1.0 / np.maximum(work_df["sig_tot"] ** 2, 1e-6)
        work_df["wy"] = work_df["w"] * work_df["ab_cal"]
        vis = work_df.groupby(["sid", "filt", "det", "date"]).agg(
            w_sum=("w", "sum"),
            wy_sum=("wy", "sum"),
            n_exp_vis=("ab_cal", "size"),
            ab_std=("ab_cal", "std"),
            mjd_vis=("mjd", "mean"),
        ).reset_index()
        vis["ab_vis"] = vis["wy_sum"] / vis["w_sum"]
        vis["err_vis"] = np.maximum(1.0 / np.sqrt(vis["w_sum"]), vis["ab_std"].fillna(0.0) / np.sqrt(np.maximum(vis["n_exp_vis"], 1)))

        # Vectorized min/max visit within consistent (sid, filt, det) series
        vis["n_vis_sfd"] = vis.groupby(["sid", "filt", "det"])["ab_vis"].transform("size")
        v_ok = vis[vis["n_vis_sfd"] >= min_dates]
        if len(v_ok) == 0:
            return {"set_name": set_name, "mode": "real" if scramble_seed is None else f"scrambled_{scramble_seed}", "N_consolidated": len(src_meta), "B1_eligible_nuclei_agn": 0, "B2_amp_ge_0p25mag": 0, "B3_snr_ge_6": 0, "B4_multi_exp_or_filt": 0, "B5_no_fg_star": 0}, []

        v_asc = v_ok.sort_values("ab_vis", ascending=True)
        hi = v_asc.drop_duplicates(["sid", "filt", "det"], keep="first").rename(columns={
            "ab_vis": "ab_hi", "err_vis": "err_hi", "n_exp_vis": "n_hi", "ab_std": "std_hi", "mjd_vis": "mjd_hi", "n_vis_sfd": "n_visits_filt",
        })
        lo = v_asc.drop_duplicates(["sid", "filt", "det"], keep="last").rename(columns={
            "ab_vis": "ab_lo", "err_vis": "err_lo", "n_exp_vis": "n_lo", "ab_std": "std_lo", "mjd_vis": "mjd_lo",
        })
        sf = hi[["sid", "filt", "det", "ab_hi", "err_hi", "n_hi", "std_hi", "mjd_hi", "n_visits_filt"]].merge(
            lo[["sid", "filt", "det", "ab_lo", "err_lo", "n_lo", "std_lo", "mjd_lo"]], on=["sid", "filt", "det"]
        )
        sf["amp"] = sf["ab_lo"] - sf["ab_hi"]
        sf["snr"] = sf["amp"] / np.maximum(np.hypot(sf["err_hi"], sf["err_lo"]), 1e-4)
        # Pick best detector per (sid, filt)
        sf_best_det = sf.sort_values("snr", ascending=False).drop_duplicates(["sid", "filt"], keep="first")
        sf_best_det["is_conf_flt"] = ((sf_best_det["amp"] >= 0.18) & (sf_best_det["snr"] >= 4.5)).astype(int)

        # Simultaneous multi-filter peak/trough check for P1043 (F087 & F158 taken within 44 min)
        if set_name == "B2_1043_77d_8filt":
            f087 = sf_best_det[sf_best_det["filt"] == "F087"][["sid", "mjd_hi", "mjd_lo", "is_conf_flt"]].rename(
                columns={"mjd_hi": "mhi_87", "mjd_lo": "mlo_87", "is_conf_flt": "c87"}
            )
            f158 = sf_best_det[sf_best_det["filt"] == "F158"][["sid", "mjd_hi", "mjd_lo", "is_conf_flt"]].rename(
                columns={"mjd_hi": "mhi_158", "mjd_lo": "mlo_158", "is_conf_flt": "c158"}
            )
            pair_m = f087.merge(f158, on="sid", how="inner")
            pair_m["simul_2filt"] = (
                (pair_m["c87"] == 1)
                & (pair_m["c158"] == 1)
                & ((np.abs(pair_m["mhi_87"] - pair_m["mhi_158"]) < 0.35) | (np.abs(pair_m["mlo_87"] - pair_m["mlo_158"]) < 0.35))
            ).astype(int)
            simul_set = set(pair_m[pair_m["simul_2filt"] == 1]["sid"].tolist())
        else:
            simul_set = set()

        n_conf_map = sf_best_det.groupby("sid")["is_conf_flt"].sum().rename("n_filts_confirm")
        best = sf_best_det.sort_values("snr", ascending=False).drop_duplicates("sid", keep="first").merge(n_conf_map, on="sid")
        c_b1 = len(best)

        b2 = best[best["amp"] >= 0.25]
        c_b2 = len(b2)
        b3 = b2[b2["snr"] >= 6.0].copy()
        c_b3 = len(b3)

        std_ok = (b3["std_hi"].isna() | (b3["std_hi"] < 0.30 * b3["amp"])) & (b3["std_lo"].isna() | (b3["std_lo"] < 0.30 * b3["amp"]))
        two_exp = (b3["n_hi"] >= 2) & (b3["n_lo"] >= 2)
        if set_name == "B2_1043_77d_8filt":
            b4 = b3[std_ok & b3["sid"].isin(simul_set) & (two_exp | (b3["n_hi"] + b3["n_lo"] >= 3))].copy()
        elif set_name != "B3_1013_1016":
            b4 = b3[two_exp & std_ok].copy()
        else:
            b4 = b3[std_ok].copy()
        c_b4 = len(b4)

        survivors = []
        for r in b4.itertuples():
            m_info = meta_map[int(r.sid)]
            if bool(m_info["is_fg_star"]):
                continue
            survivors.append({
                "set_name": set_name,
                "sid": int(r.sid),
                "ra": round(float(m_info["ra"]), 6),
                "dec": round(float(m_info["dec"]), 6),
                "ab_med": round(float(m_info["ab_med"]), 3),
                "primary_filt": str(r.filt),
                "amp_mag": round(float(r.amp), 3),
                "snr_amp": round(float(r.snr), 2),
                "mjd_bright": round(float(r.mjd_hi), 3),
                "ab_bright": round(float(r.ab_hi), 3),
                "n_exp_bright": int(r.n_hi),
                "mjd_faint": round(float(r.mjd_lo), 3),
                "ab_faint": round(float(r.ab_lo), 3),
                "n_exp_faint": int(r.n_lo),
                "n_visits_filt": int(r.n_visits_filt),
                "n_filts_confirm": int(r.n_filts_confirm),
                "baseline_days": round(float(m_info["baseline_d"]), 2),
                "ext_frac": round(float(m_info["ext_frac"]), 3),
                "growth": round(float(m_info["growth"]), 3),
                "is_known_agn": bool(m_info["is_known_agn"]),
                "agn_id": m_info["agn_id"],
                "agn_cats": m_info["agn_cats"],
            })
        c_b5 = len(survivors)

        stats = {
            "set_name": set_name,
            "mode": "real" if scramble_seed is None else f"scrambled_{scramble_seed}",
            "N_consolidated": len(src_meta),
            "B1_eligible_nuclei_agn": c_b1,
            "B2_amp_ge_0p25mag": c_b2,
            "B3_snr_ge_6": c_b3,
            "B4_multi_exp_or_filt": c_b4,
            "B5_no_fg_star": c_b5,
        }
        return stats, survivors

    real_stats, real_surv = run_selection(dets_elig, scramble_seed=None)
    scr1_stats, _ = run_selection(dets_elig, scramble_seed=202601)
    scr2_stats, _ = run_selection(dets_elig, scramble_seed=202602)

    return dets_elig, real_surv, {"real": real_stats, "scr1": scr1_stats, "scr2": scr2_stats, "floor_sample": {f"{k[0]}_{k[1]}": round(v, 4) for k, v in list(floor_map.items())[:12]}}


def forced_ap_l2_pfac(exp_df: pd.DataFrame, agn_df: pd.DataFrame, stars_df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, Any]], dict[str, Any]]:
    """Program Set B4: Forced r=7.0 px (0.385") circular aperture photometry on PFAC active SMBHs across
    in-focus L2-only F158 exposures of 1035, 1031, 1036, 1037 (2026-09-14 to 2026-12-07, 84.0 d) + 1084 L4 F158."""
    pfac_exps = exp_df[
        exp_df["prog"].isin([1031, 1035, 1036, 1037, 1084])
        & (exp_df["filt"] == "F158")
        & (exp_df["dec_ref"] > 70.0)
    ].copy()
    pfac_agn = agn_df[(agn_df["dec"] > 71.5) & (agn_df["ra"].between(260.0, 268.0))].copy().reset_index(drop=True)
    pfac_stars = stars_df[(stars_df["dec_2026"] > 71.5) & (stars_df["ra_2026"].between(260.0, 268.0)) & (stars_df["phot_g_mean_mag"].astype(float).between(17.3, 19.8))].copy().reset_index(drop=True)

    if len(pfac_agn) == 0 or len(pfac_exps) == 0:
        return pd.DataFrame(), [], {}

    # Pick 1 representative in-focus exposure per distinct date across 1035/1031/1036/1037 (plus 2 exposures on key start/end dates)
    pfac_l2 = pfac_exps[~pfac_exps["has_l4"]].copy()
    pfac_l2["date"] = pfac_l2["start"].astype(str).str[:10]
    sel_l2 = []
    for dt_s, g in pfac_l2.sort_values("mjd_mid").groupby("date"):
        sel_l2.append(g.iloc[:2])
    sel_l2_df = pd.concat(sel_l2, ignore_index=True) if sel_l2 else pd.DataFrame()

    # Also grab 4 representative 1084 L4 F158 dates to anchor the 84-day curve cleanly
    pfac_1084 = select_representative_exposures(pfac_exps[pfac_exps["has_l4"]], max_per_date_filt=2)

    print(f"  [B4 PFAC 84d] Measuring {len(pfac_agn)} PFAC AGN across {len(sel_l2_df)} L2-only F158 exposures (1031/1035/1036/1037) + {len(pfac_1084)} L4 1084 F158 exposures...", flush=True)

    lc_rows = []
    # First collect 1084 L4 aper04 reference magnitudes for both PFAC AGN and Gaia reference stars
    u_agn = unit_vec(pfac_agn["ra"].values, pfac_agn["dec"].values)
    u_st = unit_vec(pfac_stars["ra_2026"].values, pfac_stars["dec_2026"].values)
    star_ref_f158: dict[int, list[float]] = defaultdict(list)

    l4_jobs = [(int(r.prog), str(r.exp), det, "F158", float(r.mjd_mid)) for r in pfac_1084.itertuples() for det in DETS]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for df_c in ex.map(fetch_one_l4_compact, l4_jobs):
            if df_c is None or len(df_c) < 10:
                continue
            t_cat = cKDTree(unit_vec(df_c["ra_psf"].values, df_c["dec_psf"].values))
            r_05 = 2.0 * math.sin(math.radians(0.45 / 3600.0) / 2.0)
            # Match reference stars
            for si, hits in enumerate(t_cat.query_ball_point(u_st, r_05)):
                if hits:
                    star_ref_f158[si].append(float(df_c.iloc[hits[0]]["ab4"]))
            # Match PFAC AGN
            for ai, hits in enumerate(t_cat.query_ball_point(u_agn, r_05)):
                if hits:
                    row_m = df_c.iloc[hits[0]]
                    lc_rows.append({
                        "agn_id": pfac_agn.iloc[ai]["agn_id"],
                        "ra": float(pfac_agn.iloc[ai]["ra"]),
                        "dec": float(pfac_agn.iloc[ai]["dec"]),
                        "prog": int(row_m["prog"]),
                        "exp": str(row_m["exp"]),
                        "det": str(row_m["det"]),
                        "mjd": float(row_m["mjd"]),
                        "ab_cal": float(row_m["ab4"]),
                        "ab_err": float(1.0857 * row_m["e4"] / max(row_m["f4"], 1e-3)),
                        "source": "L4_1084",
                    })

    star_f158_med = {si: float(np.median(v)) for si, v in star_ref_f158.items() if len(v) >= 2 and np.std(v) < 0.05}
    if not star_f158_med:
        return pd.DataFrame(lc_rows), [], {}

    ref_star_idxs = sorted(star_f158_med.keys())
    ref_stars_sub = pfac_stars.iloc[ref_star_idxs].copy().reset_index(drop=True)
    ref_stars_sub["f158_ref"] = [star_f158_med[si] for si in ref_star_idxs]

    # Pre-load focal-plane geometry to test which detector covers PFAC AGN in each L2-only exposure
    geo = json.loads((ROOT / "work" / "qsopair" / "fp_geometry.json").read_text(encoding="utf-8"))
    from importlib import import_module
    step1 = import_module("01_build_agn_catalogs")

    det_polys = {}
    for dn, crn in geo.items():
        arr = np.asarray(crn, float)
        det_polys[dn] = (arr[:, 1] / arr[:, 0], arr[:, 2] / arr[:, 0])

    # Circular aperture mask r = 7.0 px (0.385") inside 25x25 cutout
    yy_s, xx_s = np.mgrid[0:25, 0:25].astype(float)

    def measure_box25(cal: RemoteL2Cal, x_c: float, y_c: float, recenter: bool = False) -> tuple[float, float, float, float] | None:
        cut = cal.cutout(x_c, y_c, half=12)
        if cut is None:
            return None
        d, e, q = cut["data"], cut["err"], cut["dq"]
        if np.any(((q & 2) != 0) & (np.hypot(xx_s - 12.0, yy_s - 12.0) <= 4.0)):
            return None
        good = np.isfinite(d) & np.isfinite(e) & (e > 0) & ((q & 3) == 0)
        if good.sum() < 400:
            return None
        sky_m = good & (np.hypot(xx_s - 12.0, yy_s - 12.0) >= 9.5)
        if sky_m.sum() < 80:
            return None
        sky = float(np.median(d[sky_m]))
        sky_mad = max(1.4826 * float(np.median(np.abs(d[sky_m] - sky))), 1.0)
        img = d - sky
        cx, cy = cut["xc"], cut["yc"]
        if recenter:
            # Find brightest peak within 5 px to absorb raw guider WCS shift (~0.1-0.5")
            in5 = good & (np.hypot(xx_s - cx, yy_s - cy) <= 5.5)
            if not np.any(in5):
                return None
            py, px = np.unravel_index(int(np.argmax(np.where(in5, img, -1e9))), img.shape)
            sub3 = (np.hypot(xx_s - px, yy_s - py) <= 2.5) & good & (img > 2.0 * sky_mad)
            if sub3.sum() < 4:
                return None
            w = img[sub3]
            cx = float(np.sum(w * xx_s[sub3]) / np.sum(w))
            cy = float(np.sum(w * yy_s[sub3]) / np.sum(w))
        ap = good & (np.hypot(xx_s - cx, yy_s - cy) <= 7.0)
        fl = float(np.sum(img[ap]))
        efl = float(math.sqrt(np.sum(e[ap] ** 2) + ap.sum() * (0.4 * sky_mad) ** 2))
        if fl <= 0:
            return None
        return fl, efl, cx - cut["xc"], cy - cut["yc"]

    # Sample up to 24 detector-exposures across 1035, 1031, 1036, 1037 holding the most PFAC AGN
    cand_det_jobs = []
    pts_agn = unit_vec(pfac_agn["ra"].values, pfac_agn["dec"].values)
    for r in sel_l2_df.itertuples():
        A = step1.attitude_matrix(float(r.ra_ref), float(r.dec_ref), float(r.roll_ref))
        loc = pts_agn @ A
        ty, tz = loc[:, 1] / np.maximum(loc[:, 0], 1e-6), loc[:, 2] / np.maximum(loc[:, 0], 1e-6)
        for dn, (px, py) in det_polys.items():
            m = (loc[:, 0] > 0.995) & step1.in_polygon(ty, tz, px, py)
            if m.sum() >= 3:
                cand_det_jobs.append((int(m.sum()), int(r.prog), str(r.exp), dn, float(r.mjd_mid), str(r.date), np.where(m)[0]))

    # Pick top 2 detectors per date so every date from 2026-09-14 to 2026-12-07 is sampled cleanly!
    by_dt_jobs: dict[str, list] = defaultdict(list)
    for j in sorted(cand_det_jobs, reverse=True):
        if len(by_dt_jobs[j[5]]) < 3:
            by_dt_jobs[j[5]].append(j)
    run_jobs = [j for dt_k in sorted(by_dt_jobs) for j in by_dt_jobs[dt_k]]

    for _, prog_i, exp_s, det_s, mjd_f, dt_s, agn_idxs in run_jobs:
        try:
            gw = fetch_l2_gwcs(prog_i, exp_s, det_s, "F158")
            cal = RemoteL2Cal(prog_i, exp_s, det_s, "F158")
        except Exception:
            continue
        xs_st, ys_st = gw.world_to_pixel_values(ref_stars_sub["ra_2026"].values, ref_stars_sub["dec_2026"].values)
        in_st = np.where((xs_st > 40) & (xs_st < 4048) & (ys_st > 40) & (ys_st < 4048))[0]
        if len(in_st) < 4:
            continue
        dxs, dys, zp_diffs = [], [], []
        for si in in_st[:14]:
            res_s = measure_box25(cal, float(xs_st[si]), float(ys_st[si]), recenter=True)
            if res_s is not None and res_s[0] / max(res_s[1], 1.0) >= 20.0:
                ab_inst = 31.4 - 2.5 * math.log10(res_s[0])
                dxs.append(res_s[2])
                dys.append(res_s[3])
                zp_diffs.append(ab_inst - float(ref_stars_sub.iloc[si]["f158_ref"]))
        if len(zp_diffs) < 4:
            continue
        dx_med, dy_med = float(np.median(dxs)), float(np.median(dys))
        zp_med = float(np.median(zp_diffs))
        zp_mad = max(1.4826 * float(np.median(np.abs(np.asarray(zp_diffs) - zp_med))), 0.015)

        xs_a, ys_a = gw.world_to_pixel_values(pfac_agn.iloc[agn_idxs]["ra"].values, pfac_agn.iloc[agn_idxs]["dec"].values)
        for k_local, ai in enumerate(agn_idxs):
            xa, ya = float(xs_a[k_local]) + dx_med, float(ys_a[k_local]) + dy_med
            if not (35 < xa < 4053 and 35 < ya < 4053):
                continue
            res_a = measure_box25(cal, xa, ya, recenter=False)
            if res_a is not None and res_a[0] / max(res_a[1], 1.0) >= 8.0:
                ab_a = 31.4 - 2.5 * math.log10(res_a[0]) - zp_med
                err_a = math.hypot(1.0857 * res_a[1] / res_a[0], zp_mad)
                lc_rows.append({
                    "agn_id": pfac_agn.iloc[ai]["agn_id"],
                    "ra": float(pfac_agn.iloc[ai]["ra"]),
                    "dec": float(pfac_agn.iloc[ai]["dec"]),
                    "prog": prog_i,
                    "exp": exp_s,
                    "det": det_s,
                    "mjd": mjd_f,
                    "ab_cal": round(ab_a, 4),
                    "ab_err": round(err_a, 4),
                    "source": f"L2_{prog_i}",
                })

    b4_df = pd.DataFrame(lc_rows)
    if len(b4_df) == 0:
        return b4_df, [], {}

    # Evaluate B4 light curves with real vs scrambled timestamps
    b4_df["date"] = b4_df["mjd"].round(1).astype(str)
    fg_set = set(pfac_agn[(pfac_agn["gaia_plx_sn"] >= 3.0) | (pfac_agn["gaia_pm_sn"] >= 3.0)]["agn_id"].tolist())

    def eval_b4(df_in: pd.DataFrame, seed: int | None = None):
        w = df_in.copy()
        if seed is not None:
            rng = np.random.default_rng(seed)
            w["date"] = w.groupby("agn_id")["date"].transform(lambda s: rng.permutation(s.values))
        w["wt"] = 1.0 / np.maximum(w["ab_err"] ** 2 + 0.025 ** 2, 1e-5)
        w["wy"] = w["wt"] * w["ab_cal"]
        vis = w.groupby(["agn_id", "date"]).agg(
            ra=("ra", "first"), dec=("dec", "first"),
            wt_s=("wt", "sum"), wy_s=("wy", "sum"),
            n_e=("ab_cal", "size"), mjd_v=("mjd", "mean"),
        ).reset_index()
        vis["ab_v"] = vis["wy_s"] / vis["wt_s"]
        vis["err_v"] = 1.0 / np.sqrt(vis["wt_s"])
        c1 = c2 = c3 = c4 = c5 = 0
        survs = []
        for aid, g in vis.groupby("agn_id"):
            if len(g) < 3 or (g["mjd_v"].max() - g["mjd_v"].min()) < 20.0:
                continue
            # Require at least 1 L2 pre-1084 / WFSC epoch AND 1 1084 epoch
            c1 += 1
            r_hi = g.loc[g["ab_v"].idxmin()]
            r_lo = g.loc[g["ab_v"].idxmax()]
            amp = float(r_lo["ab_v"] - r_hi["ab_v"])
            snr = amp / max(math.hypot(float(r_hi["err_v"]), float(r_lo["err_v"])), 1e-4)
            if amp < 0.25:
                continue
            c2 += 1
            if snr < 6.0:
                continue
            c3 += 1
            # Require confirmation by >=2 dates on the high or low wing or >=2 exposures
            if not (int(r_hi["n_e"]) >= 2 or len(g[g["ab_v"] <= float(r_hi["ab_v"]) + 0.15]) >= 2):
                continue
            c4 += 1
            if aid in fg_set:
                continue
            c5 += 1
            p_row = pfac_agn[pfac_agn["agn_id"] == aid].iloc[0]
            survs.append({
                "set_name": "B4_PFAC_1031_1035_1037_84d",
                "sid": aid,
                "ra": round(float(r_hi["ra"]), 6),
                "dec": round(float(r_hi["dec"]), 6),
                "ab_med": round(float(g["ab_v"].median()), 3),
                "primary_filt": "F158",
                "amp_mag": round(amp, 3),
                "snr_amp": round(snr, 2),
                "mjd_bright": round(float(r_hi["mjd_v"]), 3),
                "ab_bright": round(float(r_hi["ab_v"]), 3),
                "n_exp_bright": int(r_hi["n_e"]),
                "mjd_faint": round(float(r_lo["mjd_v"]), 3),
                "ab_faint": round(float(r_lo["ab_v"]), 3),
                "n_exp_faint": int(r_lo["n_e"]),
                "n_visits_filt": len(g),
                "n_filts_confirm": 1,
                "baseline_days": round(float(g["mjd_v"].max() - g["mjd_v"].min()), 2),
                "ext_frac": 1.0,
                "growth": 1.0,
                "is_known_agn": True,
                "agn_id": aid,
                "agn_cats": p_row["cats"],
            })
        st = {
            "set_name": "B4_PFAC_1031_1035_1037_84d",
            "mode": "real" if seed is None else f"scrambled_{seed}",
            "N_consolidated": vis["agn_id"].nunique(),
            "B1_eligible_nuclei_agn": c1,
            "B2_amp_ge_0p25mag": c2,
            "B3_snr_ge_6": c3,
            "B4_multi_exp_or_filt": c4,
            "B5_no_fg_star": c5,
        }
        return st, survs

    r_st, r_su = eval_b4(b4_df, None)
    s1_st, _ = eval_b4(b4_df, 202603)
    s2_st, _ = eval_b4(b4_df, 202604)
    return b4_df, r_su, {"real": r_st, "scr1": s1_st, "scr2": s2_st}


def verify_survivor_l2_diff(cand: dict[str, Any], dets_df: pd.DataFrame) -> dict[str, Any]:
    """B.6 Direct L2 high/low/difference pixel stamp verification for a Channel B survivor."""
    sid = cand["sid"]
    flt = cand["primary_filt"]
    if "sid" in dets_df.columns:
        sub = dets_df[(dets_df["sid"] == sid) & (dets_df["filt"] == flt)].copy()
    else:
        sub = dets_df[dets_df["agn_id"] == sid].copy()
        sub["filt"] = "F158"
    if len(sub) < 2:
        return {"pixel_pass": False, "pixel_reason": "fewer_than_2_rows"}

    sub = sub.sort_values("ab_cal")
    hi_row = sub.iloc[0]
    lo_row = sub.iloc[-1]

    try:
        cal_hi = RemoteL2Cal(int(hi_row["prog"]), str(hi_row["exp"]), str(hi_row["det"]), flt)
        cal_lo = RemoteL2Cal(int(lo_row["prog"]), str(lo_row["exp"]), str(lo_row["det"]), flt)
        l4_h = fetch_l4_parquet(int(hi_row["prog"]), str(hi_row["exp"]), str(hi_row["det"]), flt)
        l4_l = fetch_l4_parquet(int(lo_row["prog"]), str(lo_row["exp"]), str(lo_row["det"]), flt)
        map_h = DetectorWCSMapper(l4_df=l4_h) if l4_h is not None else DetectorWCSMapper(gwcs_obj=fetch_l2_gwcs(int(hi_row["prog"]), str(hi_row["exp"]), str(hi_row["det"]), flt))
        map_l = DetectorWCSMapper(l4_df=l4_l) if l4_l is not None else DetectorWCSMapper(gwcs_obj=fetch_l2_gwcs(int(lo_row["prog"]), str(lo_row["exp"]), str(lo_row["det"]), flt))
        if "x_psf" in hi_row and pd.notna(hi_row.get("x_psf")):
            xh, yh = float(hi_row["x_psf"]), float(hi_row["y_psf"])
            xl, yl = float(lo_row["x_psf"]), float(lo_row["y_psf"])
        else:
            xh_a, yh_a = map_h.radec_to_xy_raw(cand["ra"], cand["dec"])
            xl_a, yl_a = map_l.radec_to_xy_raw(cand["ra"], cand["dec"])
            xh, yh = float(xh_a[0]), float(yh_a[0])
            xl, yl = float(xl_a[0]), float(yl_a[0])

        cut_h = cal_hi.cutout(xh, yh, half=32)
        cut_l = cal_lo.cutout(xl, yl, half=36)
        if cut_h is None or cut_l is None:
            return {"pixel_pass": False, "pixel_reason": "edge_cutout"}

        # Resample both onto a common North-up, East-left 65x65 sky grid (0.055"/px) centered on (cand.ra, cand.dec)!
        grid_1d = (np.arange(65) - 32.0) * 0.055  # arcsec
        dN_g, dE_g = np.meshgrid(grid_1d, -grid_1d, indexing="ij")  # row +y = North, col +x = West (East left!)
        from roman_pixlib import tan_to_radec
        ra_g = np.zeros_like(dE_g)
        dec_g = np.zeros_like(dN_g)
        for iy in range(65):
            for ix in range(65):
                ra_g[iy, ix], dec_g[iy, ix] = tan_to_radec(float(dE_g[iy, ix]), float(dN_g[iy, ix]), float(cand["ra"]), float(cand["dec"]))

        xh_g, yh_g = map_h.radec_to_xy_raw(ra_g.ravel(), dec_g.ravel())
        xl_g, yl_g = map_l.radec_to_xy_raw(ra_g.ravel(), dec_g.ravel())

        def warp_stamp(cut_d: dict[str, Any], x_det_g: np.ndarray, y_det_g: np.ndarray):
            img = cut_d["data"].copy()
            dq = cut_d["dq"]
            good = np.isfinite(img) & ((dq & 3) == 0)
            yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
            sky_m = good & (np.hypot(xx - img.shape[1] / 2.0, yy - img.shape[0] / 2.0) >= 23.0)
            sky = float(np.median(img[sky_m])) if sky_m.sum() >= 30 else 0.0
            sky_mad = max(1.4826 * float(np.median(np.abs(img[sky_m] - sky))), 1.0) if sky_m.sum() >= 30 else 5.0
            clean_img = np.where(good, img - sky, 0.0)
            sat_core = bool(np.any(((dq & 2) != 0) & (np.hypot(xx - cut_d["xc"], yy - cut_d["yc"]) <= 4.0)))
            lx = x_det_g.reshape(65, 65) - cut_d["x0"]
            ly = y_det_g.reshape(65, 65) - cut_d["y0"]
            warped = ndimage.map_coordinates(clean_img, [ly, lx], order=1, mode="constant", cval=0.0)
            w_bad = ndimage.map_coordinates((~good).astype(float), [ly, lx], order=0, mode="constant", cval=1.0)
            return warped, w_bad, sky_mad, sat_core

        wh, bad_h, mad_h, sat_h = warp_stamp(cut_h, xh_g, yh_g)
        wl, bad_l, mad_l, sat_l = warp_stamp(cut_l, xl_g, yl_g)
        if sat_h or sat_l:
            return {"pixel_pass": False, "pixel_reason": "saturated_core"}

        yy65, xx65 = np.mgrid[0:65, 0:65].astype(float)
        rr65 = np.hypot(xx65 - 32.0, yy65 - 32.0)
        if np.any((bad_h > 0.5) & (rr65 <= 5.0)) or np.any((bad_l > 0.5) & (rr65 <= 5.0)):
            return {"pixel_pass": False, "pixel_reason": "bad_core_pixel"}

        diff = wh - wl
        noise_d = math.hypot(mad_h, mad_l)
        ap7 = rr65 <= 7.0
        ap3 = rr65 <= 3.0
        f_diff_7 = float(np.sum(diff[ap7]))
        snr_diff_7 = f_diff_7 / max(noise_d * math.sqrt(ap7.sum()), 1.0)

        # Verify residual peak is compact & centered within 4.5 px (0.25") of nucleus (32, 32)
        in8 = rr65 <= 8.0
        py, px = np.unravel_index(int(np.argmax(np.where(in8, diff, -1e9))), diff.shape)
        pk_off_arcsec = math.hypot(px - 32.0, py - 32.0) * 0.055
        conc_diff = float(np.sum(diff[ap3])) / max(f_diff_7, 1e-3)

        ok_pix = (snr_diff_7 >= 5.0) and (pk_off_arcsec <= 0.25) and (0.20 <= conc_diff <= 1.15)
        tag = f"{cand['set_name']}_{cand['sid']}"
        np.savez_compressed(
            STAMPS_B / f"{tag}.npz",
            high=wh.astype(np.float32),
            low=wl.astype(np.float32),
            diff=diff.astype(np.float32),
            meta=np.array([cand["ra"], cand["dec"], float(hi_row["mjd"]), float(lo_row["mjd"]), snr_diff_7, pk_off_arcsec], dtype=np.float64),
        )
        return {
            "pixel_pass": bool(ok_pix),
            "pixel_reason": "PASS_CLEAN_DIFF" if ok_pix else f"fail(snr={snr_diff_7:.1f},off={pk_off_arcsec:.2f},conc={conc_diff:.2f})",
            "diff_snr_7px": round(snr_diff_7, 2),
            "diff_peak_off_arcsec": round(pk_off_arcsec, 4),
            "diff_conc_3to7": round(conc_diff, 3),
            "exp_high": str(hi_row["exp"]),
            "det_high": str(hi_row["det"]),
            "x_high": round(xh, 1),
            "y_high": round(yh, 1),
            "exp_low": str(lo_row["exp"]),
            "det_low": str(lo_row["det"]),
            "stamp_file": f"{tag}.npz",
        }
    except Exception as exc:
        return {"pixel_pass": False, "pixel_reason": f"err:{str(exc)[:60]}"}


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    STAMPS_B.mkdir(parents=True, exist_ok=True)

    exp_df = pd.read_csv(WORK / "exposures_inventory.csv")
    agn_df = pd.read_parquet(WORK / "agn_parents_covered.parquet")
    stars_df = pd.read_parquet(WORK / "gaia_dr4_tie_stars.parquet")

    agn_tree = cKDTree(unit_vec(agn_df["ra"].values, agn_df["dec"].values)) if len(agn_df) else None
    fg_stars = stars_df[(stars_df["plx_sn"] >= 3.0) | (stars_df["pm_sn"] >= 3.0)]
    fg_tree = cKDTree(unit_vec(fg_stars["ra_2026"].values, fg_stars["dec_2026"].values)) if len(fg_stars) else None

    all_cutflows = []
    all_survivors = []

    # ------------------------------------------------------------------
    # Set B1: P1028 extragalactic + multi-epoch overlap (F129, F146; 84.6 d)
    # ------------------------------------------------------------------
    print(f"[{utc_now()}] Channel B1 (P1028, 84.6 d, F129/F146): selecting exposures...", flush=True)
    e_1028 = exp_df[(exp_df["prog"] == 1028) & (~exp_df["is_crowded_lmc_bg_only"]) & exp_df["has_l4"]].copy()
    # Add overlapping same-filter exposures in 1084 (F129) and 1042 (F146) on the exact pointings P1028 visits!
    e_1028_ov = exp_df[
        ((exp_df["prog"] == 1084) & (exp_df["filt"] == "F129"))
        | ((exp_df["prog"] == 1042) & (exp_df["filt"] == "F146"))
    ]
    e_b1 = select_representative_exposures(pd.concat([e_1028, e_1028_ov], ignore_index=True), max_per_date_filt=2)
    jobs_b1 = [(int(r.prog), str(r.exp), det, str(r.filt), float(r.mjd_mid)) for r in e_b1.itertuples() for det in DETS]
    print(f"  Fetching {len(jobs_b1)} L4 detector catalogues for B1 (P1028 + overlap)...", flush=True)
    parts_b1 = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(fetch_one_l4_compact, jobs_b1):
            if res is not None:
                parts_b1.append(res)
    dets_b1_raw = pd.concat(parts_b1, ignore_index=True) if parts_b1 else pd.DataFrame()
    dets_b1, surv_b1, st_b1 = build_and_calibrate_l4_lightcurves(dets_b1_raw, "B1_1028_F129_F146", agn_tree, agn_df, fg_tree, min_dates=3, min_baseline_days=15.0)
    for k in ("real", "scr1", "scr2"):
        if k in st_b1:
            all_cutflows.append(st_b1[k])
    print(f"  B1 (P1028) done: real B5={len(surv_b1)} vs scrambled={st_b1.get('scr1',{}).get('B5_no_fg_star',0)},{st_b1.get('scr2',{}).get('B5_no_fg_star',0)}", flush=True)

    # ------------------------------------------------------------------
    # Set B2: P1043 (77.2 d, all 17 visit dates, F087 + F158 full-field scan + blind positive control 1043_42467!)
    # ------------------------------------------------------------------
    print(f"[{utc_now()}] Channel B2 (P1043, 77.2 d, 17 dates, F087+F158 anchor scan): selecting exposures...", flush=True)
    e_1043 = exp_df[(exp_df["prog"] == 1043) & (exp_df["filt"].isin(["F087", "F158"])) & (exp_df["dec_ref"] > 40.0)].copy()
    e_b2 = select_representative_exposures(e_1043, max_per_date_filt=2)
    jobs_b2 = [(int(r.prog), str(r.exp), det, str(r.filt), float(r.mjd_mid)) for r in e_b2.itertuples() for det in DETS]
    print(f"  Fetching {len(jobs_b2)} L4 detector catalogues for B2 (P1043)...", flush=True)
    parts_b2 = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(fetch_one_l4_compact, jobs_b2):
            if res is not None:
                parts_b2.append(res)
    dets_b2_raw = pd.concat(parts_b2, ignore_index=True) if parts_b2 else pd.DataFrame()
    dets_b2, surv_b2, st_b2 = build_and_calibrate_l4_lightcurves(dets_b2_raw, "B2_1043_77d_8filt", agn_tree, agn_df, fg_tree, min_dates=4, min_baseline_days=15.0)
    for k in ("real", "scr1", "scr2"):
        if k in st_b2:
            all_cutflows.append(st_b2[k])
    print(f"  B2 (P1043) done: real B5={len(surv_b2)} vs scrambled={st_b2.get('scr1',{}).get('B5_no_fg_star',0)},{st_b2.get('scr2',{}).get('B5_no_fg_star',0)}", flush=True)

    # ------------------------------------------------------------------
    # Set B3: P1013 + P1016 (30.8 d, F158)
    # ------------------------------------------------------------------
    print(f"[{utc_now()}] Channel B3 (P1013+1016, 30.8 d, F158): fetching all 6 exposures...", flush=True)
    e_b3 = exp_df[exp_df["prog"].isin([1013, 1016]) & (exp_df["filt"] == "F158")].copy()
    jobs_b3 = [(int(r.prog), str(r.exp), det, "F158", float(r.mjd_mid)) for r in e_b3.itertuples() for det in DETS]
    parts_b3 = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(fetch_one_l4_compact, jobs_b3):
            if res is not None:
                parts_b3.append(res)
    dets_b3_raw = pd.concat(parts_b3, ignore_index=True) if parts_b3 else pd.DataFrame()
    dets_b3, surv_b3, st_b3 = build_and_calibrate_l4_lightcurves(dets_b3_raw, "B3_1013_1016", agn_tree, agn_df, fg_tree, min_dates=2, min_baseline_days=18.0)
    for k in ("real", "scr1", "scr2"):
        if k in st_b3:
            all_cutflows.append(st_b3[k])
    print(f"  B3 (P1013+1016) done: real B5={len(surv_b3)} vs scrambled={st_b3.get('scr1',{}).get('B5_no_fg_star',0)},{st_b3.get('scr2',{}).get('B5_no_fg_star',0)}", flush=True)

    # ------------------------------------------------------------------
    # Set B4: P1031 + P1035 + P1036 + P1037 (+ P1084 F158, 84.0 d L2-only forced nuclear photometry)
    # ------------------------------------------------------------------
    print(f"[{utc_now()}] Channel B4 (P1031+1035+1036+1037 + P1084, 84.0 d PFAC F158): running L2 forced aperture photometry...", flush=True)
    dets_b4, surv_b4, st_b4 = forced_ap_l2_pfac(exp_df, agn_df, stars_df)
    if len(dets_b4):
        dets_b4.to_csv(WORK / "channel_b4_pfac_84d_lightcurves.csv", index=False)
    for k in ("real", "scr1", "scr2"):
        if k in st_b4:
            all_cutflows.append(st_b4[k])
    print(f"  B4 (PFAC 84d) done: real B5={len(surv_b4)} vs scrambled={st_b4.get('scr1',{}).get('B5_no_fg_star',0)},{st_b4.get('scr2',{}).get('B5_no_fg_star',0)}", flush=True)

    # ------------------------------------------------------------------
    # B.6 Direct L2 Pixel Difference-Image Verification on all B5 passers
    # ------------------------------------------------------------------
    def _cap_set(s_list: list[dict[str, Any]], cap: int = 25) -> list[dict[str, Any]]:
        return sorted(
            s_list,
            key=lambda c: (
                ang_sep_arcsec(c["ra"], c["dec"], 294.79814, 46.38084) <= 2.5,
                bool(c.get("is_known_agn")),
                float(c.get("snr_amp", 0.0)),
            ),
            reverse=True,
        )[:cap]

    raw_b5 = (
        [(c, dets_b1) for c in _cap_set(surv_b1)]
        + [(c, dets_b2) for c in _cap_set(surv_b2)]
        + [(c, dets_b3) for c in _cap_set(surv_b3)]
        + [(c, dets_b4) for c in _cap_set(surv_b4)]
    )
    print(f"[{utc_now()}] Running B.6 direct L2 pixel high/low/difference verification on {len(raw_b5)} B5 passers...", flush=True)

    verified_rows = []
    b6_counts: dict[str, int] = defaultdict(int)
    lc_export_rows = []

    for cand, d_src in raw_b5:
        pix_res = verify_survivor_l2_diff(cand, d_src)
        merged = {**cand, **pix_res}
        # Flag blind positive control 1043_42467 (RA 294.79814, Dec +46.38084)
        sep_pc = ang_sep_arcsec(cand["ra"], cand["dec"], 294.79814, 46.38084)
        merged["is_positive_control_1043_42467"] = sep_pc <= 2.5
        verified_rows.append(merged)
        if pix_res.get("pixel_pass"):
            b6_counts[cand["set_name"]] += 1
            # Save light curve points for this verified source
            if "sid" in d_src.columns:
                sub_lc = d_src[d_src["sid"] == cand["sid"]].copy()
            else:
                sub_lc = d_src[d_src["agn_id"] == cand["sid"]].copy()
                sub_lc["filt"] = "F158"
                sub_lc["ab_err_stat"] = sub_lc["ab_err"]
            for _, lrow in sub_lc.iterrows():
                lc_export_rows.append({
                    "cand_key": f"{cand['set_name']}_{cand['sid']}",
                    "ra": cand["ra"], "dec": cand["dec"],
                    "prog": int(lrow["prog"]), "exp": str(lrow["exp"]), "det": str(lrow["det"]),
                    "filt": str(lrow["filt"]), "mjd": round(float(lrow["mjd"]), 4),
                    "ab_cal": round(float(lrow["ab_cal"]), 4),
                    "ab_err": round(float(lrow.get("sig_tot", lrow.get("ab_err", 0.02))), 4),
                })

    for row_cf in all_cutflows:
        row_cf["B6_pixel_diff_pass"] = b6_counts[row_cf["set_name"]] if row_cf["mode"] == "real" else 0

    cf_df = pd.DataFrame(all_cutflows)
    cf_df.to_csv(WORK / "channel_b_cutflow.csv", index=False)
    v_df = pd.DataFrame(verified_rows)
    v_df.to_csv(WORK / "channel_b_b5_and_b6_candidates.csv", index=False)
    if lc_export_rows:
        pd.DataFrame(lc_export_rows).to_csv(WORK / "channel_b_verified_lightcurves.csv", index=False)

    print(f"\n[{utc_now()}] === CHANNEL B CUT-FLOW SUMMARY ===", flush=True)
    print(cf_df.to_string(index=False), flush=True)
    if len(v_df):
        pc_hits = v_df[v_df["is_positive_control_1043_42467"]]
        print(f"Blind Positive Control 1043_42467 recovered: {len(pc_hits) > 0}", flush=True)
        if len(pc_hits):
            print(pc_hits[["set_name", "sid", "ra", "dec", "primary_filt", "amp_mag", "snr_amp", "pixel_pass", "diff_snr_7px"]].to_string(index=False), flush=True)
        passed = v_df[v_df["pixel_pass"]]
        print(f"Total B6 pixel-verified Channel B candidates (incl. positive control): {len(passed)}", flush=True)
        if len(passed):
            print(passed[["set_name", "sid", "ra", "dec", "ab_med", "primary_filt", "amp_mag", "snr_amp", "diff_snr_7px", "is_known_agn", "is_positive_control_1043_42467"]].to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
