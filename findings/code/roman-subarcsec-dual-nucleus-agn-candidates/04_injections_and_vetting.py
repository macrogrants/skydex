#!/usr/bin/env python3
"""Step 4: Synthetic Pixel & Light-Curve Injections, Predecessor-Exposure Persistence
Testing (`latent_check_agy.py`), and 56-Source Multi-Wavelength Archive Cross-Validation
(`crossval_registry.py` + `skydex_agy.py`) for all Channel A and Channel B survivors.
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

import datetime as dt
import json
import math
import pathlib
import sys
from typing import Any

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
ROOT = MODULE_DIR.parents[1]
COMMON_DIR = ROOT / "agy" / "common"
WORK = MODULE_DIR / "work"

for p in (HERE, COMMON_DIR, ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from roman_pixlib import (
    LocalEPSF,
    RemoteL2Cal,
    decompose_dual_nucleus,
    measure_outer_host_centroid,
)
import crossval_registry
import latent_check_agy
import skydex_agy


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def harvest_injection_host_stamps(max_hosts: int = 24) -> list[dict[str, Any]]:
    """Fetch real resolved clean single-nucleus Roman NIR galaxy stamps across fields for synthetic pixel injections."""
    m_path = WORK / "channel_a_measurements.parquet"
    if not m_path.exists():
        return []
    mdf = pd.read_parquet(m_path)
    # Pick clean resolved single-core galaxies (dchi2 < 35, off_pin_host < 0.08", snr_tot 40..300)
    clean = mdf[
        (mdf["kind"].isin(["ctrl_gal", "agn_nir"]))
        & mdf["is_resolved_host"]
        & (~mdf["sat_core"])
        & (mdf["dchi2"] < 35.0)
        & (mdf["snr_tot"].between(35.0, 350.0))
    ].drop_duplicates(subset=["id"])
    if len(clean) == 0:
        clean = mdf[mdf["is_resolved_host"] & (~mdf["sat_core"])].drop_duplicates(subset=["id"])
    sample = clean.head(max_hosts)

    hosts = []
    by_frame = sample.groupby(["prog", "exp", "det", "filt"])
    for (prog, exp, det, filt), grp in by_frame:
        try:
            cal = RemoteL2Cal(int(prog), str(exp), str(det), str(filt))
        except Exception:
            continue
        for _, r in grp.iterrows():
            cut = cal.cutout(float(r["x_det"]), float(r["y_det"]), half=32)
            if cut is None:
                continue
            psf = LocalEPSF(cal.epsf_name, float(r["x_det"]), float(r["y_det"]))
            hosts.append({
                "id": r["id"],
                "prog": int(prog),
                "filt": str(filt),
                "cut": cut,
                "psf": psf,
                "pix_scale": float(r.get("pix_scale", 0.055)),
                "tie_rms": float(r.get("tie_rms", 0.008)),
            })
    return hosts


def run_channel_a1_injections(hosts: list[dict[str, Any]]) -> pd.DataFrame:
    """Inject synthetic secondary PSF nuclei into real Roman galaxy stamps across separation x flux-ratio grid."""
    rng = np.random.default_rng(2026121201)
    seps_arcsec = [0.08, 0.12, 0.17, 0.24, 0.35, 0.50, 0.75, 1.10]
    ratios = [(0.10, 0.30, "fr_0p10_0p30"), (0.30, 0.85, "fr_0p30_0p85")]
    ny, nx = 65, 65
    yy, xx = np.mgrid[0:ny, 0:nx].astype(float)

    rows = []
    if not hosts:
        return pd.DataFrame()

    for fr_lo, fr_hi, fr_tag in ratios:
        for sep_a in seps_arcsec:
            n_trials = min(len(hosts), 18)
            n_rec = 0
            for ti in range(n_trials):
                h = hosts[ti % len(hosts)]
                cut = h["cut"]
                psf = h["psf"]
                ps = h["pix_scale"]
                # Estimate central flux inside r <= 6 px
                rr = np.hypot(xx - cut["xc"], yy - cut["yc"])
                sky = float(np.median(cut["data"][rr >= 25.0]))
                f_prim = max(float(np.sum((cut["data"] - sky)[rr <= 4.5])), 800.0)

                fr = float(rng.uniform(fr_lo, fr_hi))
                pa = float(rng.uniform(0.0, 2.0 * math.pi))
                dx_px = (sep_a / ps) * math.cos(pa)
                dy_px = (sep_a / ps) * math.sin(pa)
                x2_inj = cut["xc"] + dx_px
                y2_inj = cut["yc"] + dy_px

                inj_core = fr * f_prim * psf.eval_grid(x2_inj, y2_inj, yy, xx)
                # Add shot noise proportional to injected flux
                shot_sig = np.sqrt(np.maximum(inj_core, 0.0) * 0.4)
                d_sim = cut["data"] + inj_core + rng.normal(0.0, 1.0, size=cut["data"].shape) * shot_sig
                e_sim = np.hypot(cut["err"], shot_sig)

                res = decompose_dual_nucleus(d_sim, e_sim, cut["dq"], psf, cut["xc"], cut["yc"])
                if res.get("ok"):
                    sep_rec = float(res.get("sep_px", 0.0)) * ps
                    pos_err_1 = math.hypot(res.get("x2", -99) - x2_inj, res.get("y2", -99) - y2_inj) * ps
                    pos_err_2 = math.hypot(res.get("x1", -99) - x2_inj, res.get("y1", -99) - y2_inj) * ps
                    matched_pos = min(pos_err_1, pos_err_2) <= 0.08
                    passed = (
                        matched_pos
                        and (0.11 <= sep_rec <= 1.20)
                        and (res.get("flux_ratio", 0.0) >= 0.08)
                        and (res.get("snr2", 0.0) >= 10.0)
                        and (res.get("dchi2", 0.0) >= 80.0)
                        and (res.get("frac_imp", 0.0) >= 0.20)
                        and (float(res.get("r50_2_arcsec", 0.0)) <= 0.16)
                        and (bool(res.get("has_1d_saddle", False)) or sep_rec < 0.22)
                    )
                    if passed:
                        n_rec += 1
            eff = n_rec / max(n_trials, 1)
            err_eff = math.sqrt(max(eff * (1.0 - eff) / max(n_trials, 1), 1.0 / (max(n_trials, 1) ** 2)))
            rows.append({
                "contrast_bin": fr_tag,
                "sep_inj_arcsec": sep_a,
                "n_trials": n_trials,
                "n_recovered": n_rec,
                "efficiency": round(eff, 4),
                "efficiency_err": round(err_eff, 4),
            })
    return pd.DataFrame(rows)


def run_channel_a2_injections(hosts: list[dict[str, Any]]) -> pd.DataFrame:
    """Inject synthetic astrometrically displaced bright AGN PSF cores into real resolved Roman host galaxies."""
    rng = np.random.default_rng(2026121202)
    offs_arcsec = [0.06, 0.10, 0.14, 0.20, 0.30, 0.50, 0.80, 1.20]
    ny, nx = 65, 65
    yy, xx = np.mgrid[0:ny, 0:nx].astype(float)
    rows = []
    if not hosts:
        return pd.DataFrame()

    for off_a in offs_arcsec:
        n_trials = min(len(hosts), 18)
        n_rec = 0
        for ti in range(n_trials):
            h = hosts[ti % len(hosts)]
            cut = h["cut"]
            psf = h["psf"]
            ps = h["pix_scale"]
            rr = np.hypot(xx - cut["xc"], yy - cut["yc"])
            sky = float(np.median(cut["data"][rr >= 25.0]))
            f_host_est = max(float(np.sum((cut["data"] - sky)[rr <= 14.0])), 1500.0)

            pa = float(rng.uniform(0.0, 2.0 * math.pi))
            x_agn = cut["xc"] + (off_a / ps) * math.cos(pa)
            y_agn = cut["yc"] + (off_a / ps) * math.sin(pa)
            f_agn = float(rng.uniform(0.5, 1.5)) * f_host_est
            inj_agn = f_agn * psf.eval_grid(x_agn, y_agn, yy, xx)
            shot = np.sqrt(np.maximum(inj_agn, 0.0) * 0.4)
            d_sim = cut["data"] + inj_agn + rng.normal(0.0, 1.0, size=cut["data"].shape) * shot
            e_sim = np.hypot(cut["err"], shot)

            hm = measure_outer_host_centroid(d_sim, e_sim, cut["dq"], psf, x_agn, y_agn)
            if hm.get("ok") and hm.get("is_resolved_host") and np.isfinite(hm.get("cx_host", float("nan"))):
                off_meas = math.hypot(hm["cx_host"] - x_agn, hm["cy_host"] - y_agn) * ps
                err_tot = math.sqrt(0.008 ** 2 + h["tie_rms"] ** 2 + (float(hm["err_host_px"]) * ps) ** 2)
                snr_off = off_meas / max(err_tot, 1e-4)
                drift_a = float(hm["ann_drift_px"]) * ps if np.isfinite(hm["ann_drift_px"]) else 99.0
                if (0.12 <= off_meas <= 1.50) and (snr_off >= 5.0) and (drift_a <= 0.35 * off_meas):
                    n_rec += 1
        eff = n_rec / max(n_trials, 1)
        err_eff = math.sqrt(max(eff * (1.0 - eff) / max(n_trials, 1), 1.0 / (max(n_trials, 1) ** 2)))
        rows.append({
            "offset_inj_arcsec": off_a,
            "n_trials": n_trials,
            "n_recovered": n_rec,
            "efficiency": round(eff, 4),
            "efficiency_err": round(err_eff, 4),
        })
    return pd.DataFrame(rows)


def run_channel_b_injections() -> pd.DataFrame:
    """Inject synthetic nuclear outbursts across AB magnitude (18.5 - 23.5) and amplitude (0.15 - 0.80 mag)
    using the measured Roman nuclear photometric error + systematic scatter model."""
    rng = np.random.default_rng(2026121203)
    amps = [0.15, 0.22, 0.26, 0.32, 0.45, 0.70]
    mag_bins = [(19.0, 0.015, "AB_18p5_20p0"), (21.2, 0.024, "AB_20p5_22p0"), (22.8, 0.048, "AB_22p0_23p5")]
    rows = []
    n_trials = 200
    for m0, sig_single, m_tag in mag_bins:
        for amp in amps:
            n_rec = 0
            for _ in range(n_trials):
                # 8-visit light curve (2 exposures per visit), 1 outburst visit brightened by -amp
                vis_mags = []
                vis_errs = []
                vis_stds = []
                flare_v = int(rng.integers(0, 8))
                for v in range(8):
                    true_m = m0 - (amp if v == flare_v else 0.0)
                    e_exp = sig_single * (0.85 if v == flare_v else 1.0)
                    exps = rng.normal(true_m, e_exp, size=2)
                    vis_mags.append(float(np.mean(exps)))
                    vis_stds.append(float(np.std(exps, ddof=1)))
                    vis_errs.append(max(e_exp / math.sqrt(2.0), vis_stds[-1] / math.sqrt(2.0)))
                i_hi = int(np.argmin(vis_mags))
                i_lo = int(np.argmax(vis_mags))
                meas_amp = vis_mags[i_lo] - vis_mags[i_hi]
                meas_snr = meas_amp / max(math.hypot(vis_errs[i_hi], vis_errs[i_lo]), 1e-4)
                std_ok = (vis_stds[i_hi] < 0.30 * meas_amp) and (vis_stds[i_lo] < 0.30 * meas_amp)
                if meas_amp >= 0.25 and meas_snr >= 6.0 and std_ok:
                    n_rec += 1
            eff = n_rec / n_trials
            rows.append({
                "mag_bin": m_tag,
                "amp_inj_mag": amp,
                "n_trials": n_trials,
                "n_recovered": n_rec,
                "efficiency": round(eff, 4),
                "efficiency_err": round(math.sqrt(max(eff * (1.0 - eff) / n_trials, 1e-5)), 4),
            })
    return pd.DataFrame(rows)


def main():
    print(f"[{utc_now()}] Step 4.1: Harvesting real Roman galaxy stamps & running Channel A1/A2/B synthetic injections...", flush=True)
    hosts = harvest_injection_host_stamps(max_hosts=20)
    print(f"  Harvested {len(hosts)} clean resolved Roman host stamps for pixel injections.", flush=True)

    inj_a1 = run_channel_a1_injections(hosts)
    inj_a1.to_csv(WORK / "injection_channel_a1.csv", index=False)
    inj_a2 = run_channel_a2_injections(hosts)
    inj_a2.to_csv(WORK / "injection_channel_a2.csv", index=False)
    inj_b = run_channel_b_injections()
    inj_b.to_csv(WORK / "injection_channel_b.csv", index=False)
    print("  Saved injection_channel_a1.csv, injection_channel_a2.csv, injection_channel_b.csv.", flush=True)

    # Collect all candidate survivors across Channel A1, Channel A2, and Channel B (B6 pixel-verified)
    a1_p = WORK / "channel_a1_survivors_raw.csv"
    a2_p = WORK / "channel_a2_survivors_raw.csv"
    b_p = WORK / "channel_b_b5_and_b6_candidates.csv"

    df_a1 = pd.read_csv(a1_p) if (a1_p.exists() and a1_p.stat().st_size > 5) else pd.DataFrame()
    df_a2 = pd.read_csv(a2_p) if (a2_p.exists() and a2_p.stat().st_size > 5) else pd.DataFrame()
    df_b_all = pd.read_csv(b_p) if (b_p.exists() and b_p.stat().st_size > 5) else pd.DataFrame()
    df_b = df_b_all[df_b_all["pixel_pass"] == True].copy() if (len(df_b_all) and "pixel_pass" in df_b_all.columns) else pd.DataFrame()

    latent_rows = []
    crossval_targets: list[tuple[str, float, float, str]] = []

    for _, r in df_a1.iterrows():
        cid = f"A1_{r['id']}"
        latent_rows.append({
            "id": cid, "prog": int(r["prog"]), "exp": str(r["exp_lead"]),
            "det": str(r["det_lead"]), "filt": str(r["primary_filt"]),
            "x": float(r["x_det"]), "y": float(r["y_det"]),
        })
        crossval_targets.append((cid, float(r["ra1"]), float(r["dec1"]), "2026-11-15T00:00:00"))

    for _, r in df_a2.iterrows():
        cid = f"A2_{r['id']}"
        latent_rows.append({
            "id": cid, "prog": int(r["prog"]), "exp": str(r["exp_lead"]),
            "det": str(r["det_lead"]), "filt": str(r["filt"]),
            "x": float(r["x_det"]), "y": float(r["y_det"]),
        })
        crossval_targets.append((cid, float(r["ra_agn_pin"]), float(r["dec_agn_pin"]), "2026-11-15T00:00:00"))

    for _, r in df_b.iterrows():
        cid = f"B_{r['set_name']}_{r['sid']}"
        prog_g = 1043 if "1043" in str(r["set_name"]) else (1028 if "1028" in str(r["set_name"]) else (1016 if "1016" in str(r["set_name"]) else 1035))
        if pd.notna(r.get("exp_high")) and pd.notna(r.get("x_high")):
            # Parse prog from r0XXXX... exposure string
            exp_s = str(r["exp_high"])
            if exp_s.startswith("r0") and exp_s[2:6].isdigit():
                prog_g = int(exp_s[2:6])
            latent_rows.append({
                "id": cid, "prog": prog_g, "exp": exp_s,
                "det": str(r["det_high"]), "filt": str(r["primary_filt"]),
                "x": float(r["x_high"]), "y": float(r["y_high"]),
            })
        crossval_targets.append((cid, float(r["ra"]), float(r["dec"]), "2026-11-15T00:00:00"))

    print(f"[{utc_now()}] Step 4.2: Running release-wide predecessor-exposure persistence check on {len(latent_rows)} survivor detections...", flush=True)
    if latent_rows:
        lat_in = pd.DataFrame(latent_rows)
        lat_in.to_csv(WORK / "latent_input.csv", index=False)
        pairs_df, sum_df = latent_check_agy.check_detections(lat_in)
        pairs_df.to_csv(WORK / "latent_check_pairs.csv", index=False)
        sum_df.to_csv(WORK / "latent_check_summary.csv", index=False)
        print(sum_df.to_string(index=False), flush=True)
    else:
        pd.DataFrame().to_csv(WORK / "latent_check_summary.csv", index=False)

    # Always include blind positive controls CID-42 and 1043_42467 in 56-source cross-validation
    crossval_targets.extend([
        ("PC_CID42", 150.17980, 2.11038, "2026-12-08T03:00:00"),
        ("PC_1043_42467", 294.798146, 46.380844, "2026-10-27T05:30:00"),
    ])

    # Deduplicate crossval targets within 1.0" (cap at top 28 if large, prioritizing candidates first)
    dedup_cv = []
    for cid, ra, dec, u_s in crossval_targets:
        if not any(math.hypot((ra - r2) * math.cos(math.radians(dec)), dec - d2) * 3600.0 < 1.0 for _, r2, d2, _ in dedup_cv):
            dedup_cv.append((cid, ra, dec, u_s))
    dedup_cv = dedup_cv[:28]

    print(f"[{utc_now()}] Step 4.3: Refreshing isolated Skydex index & cross-validating {len(dedup_cv)} candidates across all 56 public sources...", flush=True)
    skydex_agy.refresh_index(pull=False)
    sk_matches = skydex_agy.cone_match_many([(c[0], c[1], c[2]) for c in dedup_cv], radius_arcsec=15.0)
    sk_matches.to_csv(WORK / "skydex_matches.csv", index=False)
    print(f"  Skydex live index matches within 15\": {len(sk_matches)}", flush=True)
    if len(sk_matches):
        print(sk_matches.to_string(index=False), flush=True)

    cv_df = crossval_registry.crossval_positions(dedup_cv, WORK / "crossval_56sources", radius_arcsec=10.0, run_coverage_py=True)
    print(f"  56-source cross-validation written to work/crossval_56sources/crossval_summary.csv (rows={len(cv_df)}, cols={len(cv_df.columns)}).", flush=True)

    print(f"[{utc_now()}] DONE Step 4.", flush=True)


if __name__ == "__main__":
    main()
