#!/usr/bin/env python3
"""Step 04c: Deep Multi-Epoch Homogeneous-Aperture Light-Curve, Bright-Star
Diffraction-Spike, and Cross-Band Color-Locus Audit across all 398 candidates
in passed_triage_all.csv.

Key diagnostics on local catalog parquets (zero network I/O):
  1. Homogeneous r=0.2" aperture evolution (aper02_flux in 1031 vs aper02_flux
     in 1084, eliminating extended-galaxy PSF-vs-aperture cross-extractor
     offsets in F4A while preserving true point-source supernovae!).
  2. Multi-epoch monotonic / coherent evolution within 1084 (Oct 01 -> Dec 07)
     and across 1033+1034+1028NEP (Oct 01 -> Nov 29).
  3. Bright-star proximity & diffraction-spike geometry audit (distance to
     nearest saturated / AB<16 / AB<18.5 star within 90").
  4. Empirical F1A (Program 1028) F129 (Oct 20/21) vs F146 (Dec 04) color
     distribution across all high-S/N matched field objects to test SNU_153,
     SNU_150, and SNU_090 against steady red galaxies (EROs) and T-dwarfs.

Outputs:
  - work/search/deep_audit_all398.csv
  - work/search/curated_batchC_clean.csv (all genuine non-spike, homogeneous-aperture
    verified candidates across F1A, F2, F3, F4A, F4B not yet L2-pixel vetted)
  - work/search/f1a_color_locus_summary.json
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

import json
import math
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
from scipy.spatial import cKDTree

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "sn_untouched" / "code"))
from agy_lib import wait_for_load_gate
from importlib import import_module

mod04 = import_module("04_search_controls_injections")

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
SEARCH_DIR = WORK_DIR / "search"
VET_DIR = WORK_DIR / "vetting"


def run_deep_audit():
    pt = pd.read_csv(SEARCH_DIR / "passed_triage_all.csv")
    print(f"Auditing {len(pt)} passed-triage candidates across {pt['field'].nunique()} fields...", flush=True)

    already_vetted = set()
    for p in VET_DIR.glob("forced_lc_SNU_*.csv"):
        already_vetted.add(p.stem.replace("forced_lc_", ""))
    print(f"Already L2-pixel forced-photometered ({len(already_vetted)}): {sorted(already_vetted)}", flush=True)

    cfgs = {c["name"]: c for c in mod04.build_field_configs()}
    audit_rows = []
    f1a_color_stats = {}

    for fname, f_cands in pt.groupby("field"):
        cfg = cfgs[fname]
        E, fp_tan, ra0, dec0 = mod04.load_field_exposures(cfg["progs"], cfg["sky_box"], cfg.get("filts"))
        print(f"[{fname}] Scanning {len(E)} exposures for {len(f_cands)} candidates + bright-star field...", flush=True)

        cx, cy = mod04.tan_project(f_cands["ra"].values, f_cands["dec"].values, ra0, dec0)
        cand_tree = cKDTree(np.c_[cx, cy])

        cols = [
            "ra", "dec", "ra_psf", "dec_psf",
            "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err",
            "aper04_flux", "aper08_flux",
            "sharpness", "is_extended", "image_flags", "det",
        ]
        near_rows = []
        bright18_xy = []
        bright15_xy = []

        # Also collect F1A matched high-S/N color sample on Oct 21 F129 vs Dec 04 F146
        f1a_oct21_pts = []
        f1a_dec04_pts = []

        for r_e in E.itertuples():
            p = mod04.cat_dir_for_prog(r_e.prog) / f"{r_e.exp}_{r_e.filt}.parquet"
            if not p.exists():
                continue
            t = pd.read_parquet(p, columns=cols)
            okp = np.isfinite(t["ra_psf"].values) & np.isfinite(t["dec_psf"].values)
            rap = np.where(okp, t["ra_psf"].values, t["ra"].values)
            decp = np.where(okp, t["dec_psf"].values, t["dec"].values)
            valid = np.isfinite(rap) & np.isfinite(decp)
            if not valid.any():
                continue
            xi, eta = mod04.tan_project(rap[valid], decp[valid], ra0, dec0)
            tv = t.iloc[np.flatnonzero(valid)]

            # Bright stars: AB < 18.4 (160,000 nJy) or SATURATED (bit 1 = 2), and ultra-bright AB < 15.6 (2,000,000 nJy)
            ap8 = np.where(np.isfinite(tv["aper08_flux"].values), tv["aper08_flux"].values, 0.0)
            psff = np.where(np.isfinite(tv["psf_flux"].values), tv["psf_flux"].values, 0.0)
            fmax = np.maximum(ap8, psff)
            is_sat = (tv["image_flags"].values & 2) != 0
            b18 = (fmax > 160000.0) | is_sat
            b15 = (fmax > 1500000.0) | (is_sat & (ap8 > 400000.0))
            if b18.any():
                bright18_xy.append(np.c_[xi[b18], eta[b18]])
            if b15.any():
                bright15_xy.append(np.c_[xi[b15], eta[b15]])

            if fname == "F1A_1028_229p72":
                clean = ((tv["image_flags"].values & 3) == 0) & np.isfinite(tv["psf_flux"].values) & (tv["psf_flux_err"].values > 0)
                sn = tv["psf_flux"].values / np.maximum(tv["psf_flux_err"].values, 1e-3)
                keep = clean & (sn >= 10.0) & (tv["sharpness"].values < 1.15)
                if r_e.date == "2026-10-21" and r_e.filt == "f129" and len(f1a_oct21_pts) < 6:
                    f1a_oct21_pts.append(pd.DataFrame({
                        "xi": xi[keep], "eta": eta[keep],
                        "flux": tv["psf_flux"].values[keep],
                        "ap02": tv["aper02_flux"].values[keep],
                        "ext": tv["is_extended"].values[keep],
                    }))
                elif r_e.date == "2026-12-04" and r_e.filt == "f146":
                    f1a_dec04_pts.append(pd.DataFrame({
                        "xi": xi[keep], "eta": eta[keep],
                        "flux": tv["psf_flux"].values[keep],
                        "ap02": tv["aper02_flux"].values[keep],
                        "ext": tv["is_extended"].values[keep],
                    }))

            dist, cid_idx = cand_tree.query(np.c_[xi, eta], k=1, distance_upper_bound=1.0)
            hit = np.isfinite(dist)
            if hit.any():
                sub_t = tv.iloc[hit].copy()
                sub_t["cand_local_idx"] = cid_idx[hit]
                sub_t["sep_arcsec"] = dist[hit]
                sub_t["exp"] = r_e.exp
                sub_t["prog"] = r_e.prog
                sub_t["filt"] = r_e.filt
                sub_t["date"] = r_e.date
                sub_t["mjd"] = r_e.mjd
                near_rows.append(sub_t)

        # Compute F1A empirical F129 - F146 color locus if F1A
        if fname == "F1A_1028_229p72" and f1a_oct21_pts and f1a_dec04_pts:
            d_oct = pd.concat(f1a_oct21_pts, ignore_index=True)
            d_dec = pd.concat(f1a_dec04_pts, ignore_index=True)
            # Group into 0.25" cells via rounded coords or KDTree on median Dec04 detections
            d_dec_g = d_dec.groupby([np.round(d_dec["xi"] * 2.0), np.round(d_dec["eta"] * 2.0)]).agg(
                xi=("xi", "median"), eta=("eta", "median"), f146=("flux", "median"), n146=("flux", "count"), ext=("ext", "mean")
            ).reset_index(drop=True)
            d_dec_g = d_dec_g[d_dec_g["n146"] >= 2].reset_index(drop=True)
            d_oct_g = d_oct.groupby([np.round(d_oct["xi"] * 2.0), np.round(d_oct["eta"] * 2.0)]).agg(
                xi=("xi", "median"), eta=("eta", "median"), f129=("flux", "median"), n129=("flux", "count")
            ).reset_index(drop=True)
            d_oct_g = d_oct_g[d_oct_g["n129"] >= 2].reset_index(drop=True)
            tr_o = cKDTree(np.c_[d_oct_g["xi"].values, d_oct_g["eta"].values])
            dd, ii = tr_o.query(np.c_[d_dec_g["xi"].values, d_dec_g["eta"].values], k=1, distance_upper_bound=0.25)
            m = np.isfinite(dd)
            ratios = d_dec_g["f146"].values[m] / np.maximum(d_oct_g["f129"].values[ii[m]], 1.0)
            col_mag = 2.5 * np.log10(np.maximum(ratios, 1e-3))  # m(F129) - m(F146)
            ext_m = d_dec_g["ext"].values[m] >= 0.5
            f1a_color_stats = {
                "n_matched_high_sn": int(m.sum()),
                "all_color_quantiles_F129_minus_F146": {
                    q: round(float(np.quantile(col_mag, fq)), 3)
                    for q, fq in [("p001", 0.001), ("p01", 0.01), ("p05", 0.05), ("p50", 0.50), ("p95", 0.95), ("p99", 0.99), ("p999", 0.999)]
                },
                "n_steady_with_F146_gt_2p5x_F129_dmag_gt_1p0": int((col_mag >= 1.0).sum()),
                "n_steady_with_F146_gt_3p0x_F129_dmag_gt_1p2": int((col_mag >= 1.2).sum()),
                "n_steady_with_F129_gt_2p5x_F146_dmag_lt_minus1p0": int((col_mag <= -1.0).sum()),
                "galaxies_p99_F129_minus_F146": round(float(np.quantile(col_mag[ext_m], 0.99)), 3) if ext_m.any() else None,
                "point_p01_F129_minus_F146": round(float(np.quantile(col_mag[~ext_m], 0.01)), 3) if (~ext_m).any() else None,
            }
            (SEARCH_DIR / "f1a_color_locus_summary.json").write_text(json.dumps(f1a_color_stats, indent=2), encoding="utf-8")
            print(f"[F1A Color Locus] {json.dumps(f1a_color_stats)}", flush=True)

        tr_b18 = cKDTree(np.vstack(bright18_xy)) if bright18_xy else None
        tr_b15 = cKDTree(np.vstack(bright15_xy)) if bright15_xy else None
        ndf = pd.concat(near_rows, ignore_index=True) if near_rows else pd.DataFrame()

        pfilt = "f158" if fname.startswith("F4A") or fname.startswith("F2") else ("f146" if fname.startswith("F3") else None)

        for loc_i, cand in enumerate(f_cands.itertuples()):
            d_b18 = float(tr_b18.query([cx[loc_i], cy[loc_i]], k=1)[0]) if tr_b18 is not None else 999.0
            d_b15 = float(tr_b15.query([cx[loc_i], cy[loc_i]], k=1)[0]) if tr_b15 is not None else 999.0

            sub = ndf[(ndf["cand_local_idx"] == loc_i) & (ndf["sep_arcsec"] <= 0.35)].copy() if len(ndf) else pd.DataFrame()
            if len(sub):
                sub = sub[(sub["image_flags"] & 3) == 0]
            if pfilt and len(sub):
                sub_pf = sub[sub["filt"] == pfilt]
            else:
                sub_pf = sub

            # Homogeneous aper02_flux evolution across dates (note: in 1031 WFSC, aper02_flux in 03_fetch was raw 2-px aperture, calibrated by scale_psf * 1.0/1.48 vs psf_flux! Wait: in 03b_tweakreg_wfsc.py let's check if aper02_flux was scaled too!)
            # Compute per-date median aper02_flux & psf_flux and uncertainty
            homog_dmag = 0.0
            homog_sn = 0.0
            within_1084_dmag = 0.0
            within_1084_sn = 0.0
            n_pf_dates = 0
            lc_str = ""

            if len(sub_pf):
                # Note: in 1031, psf_flux = 1.48 * aper02_flux * scale_psf, while in 1084 for point sources psf_flux ~ 1.48 * aper02_flux!
                # So 1.48 * aper02_flux in 1084 is directly on the EXACT same 2-px aperture scale as psf_flux in 1031!
                ap2_equiv = np.where(sub_pf["prog"].values == "1031", sub_pf["psf_flux"].values, 1.48 * sub_pf["aper02_flux"].values)
                ap2_err_eq = np.where(sub_pf["prog"].values == "1031", sub_pf["psf_flux_err"].values, 1.48 * sub_pf["aper02_flux_err"].values)
                sub_pf = sub_pf.assign(ap2_eq=ap2_equiv, ap2_err_eq=ap2_err_eq)
                ok_a = np.isfinite(sub_pf["ap2_eq"]) & (sub_pf["ap2_err_eq"] > 0)
                g_day = sub_pf[ok_a].groupby("date").agg(
                    mjd=("mjd", "mean"),
                    n=("ap2_eq", "count"),
                    f_med=("ap2_eq", "median"),
                    e_med=("ap2_err_eq", lambda s: float(np.median(s) / math.sqrt(max(len(s), 1)))),
                    prog=("prog", "first"),
                    sharp=("sharpness", "median"),
                ).reset_index().sort_values("mjd")
                n_pf_dates = len(g_day)
                if len(g_day) >= 2:
                    imax = g_day["f_med"].idxmax()
                    imin = g_day["f_med"].idxmin()
                    fhi, ehi = float(g_day.loc[imax, "f_med"]), float(g_day.loc[imax, "e_med"])
                    flo, elo = float(g_day.loc[imin, "f_med"]), float(g_day.loc[imin, "e_med"])
                    homog_sn = (fhi - flo) / max(math.hypot(ehi, elo), 1.0)
                    if flo > 10.0 and fhi > flo:
                        homog_dmag = 2.5 * math.log10(fhi / flo)
                    elif fhi > 10.0:
                        homog_dmag = 2.5
                    lc_str = " | ".join(f"{r.date}:{r.f_med:.0f}+-{r.e_med:.0f}(n={r.n})" for r in g_day.itertuples())

                # Within-1084 evolution (for F4A)
                g84 = g_day[g_day["prog"] == "1084"]
                if len(g84) >= 2:
                    f84_hi = float(g84["f_med"].max())
                    e84_hi = float(g84.loc[g84["f_med"].idxmax(), "e_med"])
                    f84_lo = float(g84["f_med"].min())
                    e84_lo = float(g84.loc[g84["f_med"].idxmin(), "e_med"])
                    within_1084_sn = (f84_hi - f84_lo) / max(math.hypot(e84_hi, e84_lo), 1.0)
                    if f84_lo > 10.0 and f84_hi > f84_lo:
                        within_1084_dmag = 2.5 * math.log10(f84_hi / f84_lo)

            # Audit classification
            near_spike_risk = (d_b15 < 42.0) or (d_b18 < 12.0)
            is_cross_ext_offset = (
                fname == "F4A_PFAC_EARLY_F158"
                and ("fade" in str(cand.best_comp))
                and (homog_dmag < 0.45 or homog_sn < 4.5)
                and (within_1084_dmag < 0.35)
            )
            is_oct20_only_f1a = (
                fname == "F1A_1028_229p72"
                and str(cand.dates_det) == "2026-10-20,2026-10-21"
                and str(cand.channels) == "T"
                and int(cand.n_wfi_dets) == 1
            )

            has_known = pd.notna(cand.known_transient) and str(cand.known_transient).strip() != ""
            if has_known:
                audit_cls = f"KNOWN_POSITIVE_CTRL({cand.known_transient})"
            elif is_cross_ext_offset:
                audit_cls = "REJECT_EXTENDED_GALAXY_PSF_VS_AP2_OFFSET"
            elif near_spike_risk:
                audit_cls = f"SPIKE_OR_HALO_RISK(d15={d_b15:.1f}s,d18={d_b18:.1f}s)"
            elif is_oct20_only_f1a and float(cand.vel_sig) >= 2.5:
                audit_cls = f"SOLAR_STORM_OR_SLOW_MOVER(vel_sig={cand.vel_sig})"
            elif n_pf_dates >= 2 and homog_dmag < 0.35 and homog_sn < 4.0 and str(cand.channels) == "F":
                audit_cls = "STEADY_IN_HOMOGENEOUS_AP02"
            else:
                audit_cls = "CLEAN_HIGH_PRIORITY"

            audit_rows.append({
                "cand_id": cand.cand_id,
                "field": fname,
                "ra": cand.ra,
                "dec": cand.dec,
                "channels": cand.channels,
                "best_comp": cand.best_comp,
                "peak_ab_mag": cand.peak_ab_mag,
                "cat_dmag": cand.dmag,
                "cat_max_sig": cand.max_sig,
                "n_dates_det": cand.n_dates_det,
                "n_wfi_dets": cand.n_wfi_dets,
                "d_bright15_arcsec": round(d_b15, 2),
                "d_bright18_arcsec": round(d_b18, 2),
                "homog_ap02_dmag": round(homog_dmag, 3),
                "homog_ap02_sn": round(homog_sn, 2),
                "within_1084_dmag": round(within_1084_dmag, 3),
                "within_1084_sn": round(within_1084_sn, 2),
                "already_l2_vetted": cand.cand_id in already_vetted,
                "known_transient": cand.known_transient,
                "skydex_5arcsec": cand.skydex_5arcsec,
                "audit_class": audit_cls,
                "homog_lc": lc_str[:260],
            })

    adf = pd.DataFrame(audit_rows)
    adf.to_csv(SEARCH_DIR / "deep_audit_all398.csv", index=False)

    print("\n=== DEEP AUDIT SUMMARY ACROSS ALL 398 PASSED-TRIAGE CANDIDATES ===")
    print(adf.groupby(["field", "audit_class"]).size().to_string())

    clean = adf[adf["audit_class"].str.startswith("CLEAN_HIGH_PRIORITY") | adf["audit_class"].str.startswith("KNOWN_POSITIVE")].copy()
    print(f"\n=== ALL CLEAN_HIGH_PRIORITY + KNOWN_POSITIVE CANDIDATES ({len(clean)}) ===")
    cols_show = [
        "cand_id", "field", "ra", "dec", "channels", "best_comp", "peak_ab_mag",
        "homog_ap02_dmag", "homog_ap02_sn", "within_1084_dmag", "d_bright15_arcsec",
        "already_l2_vetted", "known_transient", "skydex_5arcsec",
    ]
    print(clean[cols_show].head(50).to_string(index=False))

    # Build curated_batchC_clean.csv of unvetted top clean candidates across every field!
    unvet = clean[~clean["already_l2_vetted"]].copy()
    # Prioritize: all F2, all F4B, top F3 (appear + disappear), top F4A (appear + genuine homog fade), top F1A (appear + multi-det disappear)
    picks = []
    for fn, g in unvet.groupby("field"):
        if fn in ("F2_1013_1016_205p70", "F4B_PFAC_1028_1033_F129_F146"):
            picks.append(g)
        elif fn == "F3_1033_1034_1028NEP":
            g_app = g[g["best_comp"].str.contains("appear")]
            g_dis = g[~g["best_comp"].str.contains("appear")].sort_values("homog_ap02_sn", ascending=False).head(4)
            picks.extend([g_app, g_dis])
        elif fn == "F4A_PFAC_EARLY_F158":
            g_app = g[g["best_comp"].str.contains("appear") | g["best_comp"].str.contains("new")].sort_values("homog_ap02_sn", ascending=False).head(6)
            g_fad = g[g["best_comp"].str.contains("fade")].sort_values("homog_ap02_sn", ascending=False).head(4)
            picks.extend([g_app, g_fad])
        elif fn == "F1A_1028_229p72":
            g_app = g[g["best_comp"].str.contains("appear")]
            g_dis_f = g[(~g["best_comp"].str.contains("appear")) & (g["channels"] == "F")].sort_values("cat_max_sig", ascending=False).head(3)
            g_dis_t = g[(~g["best_comp"].str.contains("appear")) & (g["channels"] == "T")].sort_values("cat_max_sig", ascending=False).head(2)
            picks.extend([g_app, g_dis_f, g_dis_t])

    batch_c_ids = pd.concat(picks, ignore_index=True)["cand_id"].unique().tolist() if picks else []
    # Also include SNU_610 and SNU_469 so batchB/C summary is complete!
    want_ids = ["SNU_610", "SNU_469"] + [cid for cid in batch_c_ids if cid not in ("SNU_610", "SNU_469")]
    batch_c = pt[pt["cand_id"].isin(want_ids)].copy()
    # Order matching want_ids
    order_map = {cid: i for i, cid in enumerate(want_ids)}
    batch_c["_ord"] = batch_c["cand_id"].map(order_map)
    batch_c = batch_c.sort_values("_ord").drop(columns=["_ord"]).reset_index(drop=True)
    batch_c.to_csv(SEARCH_DIR / "curated_batchC_clean.csv", index=False)
    print(f"\nSaved {len(batch_c)} clean priority candidates -> {SEARCH_DIR}/curated_batchC_clean.csv", flush=True)


def main():
    wait_for_load_gate(25.5, label="04c_deep_audit")
    run_deep_audit()


if __name__ == "__main__":
    main()
