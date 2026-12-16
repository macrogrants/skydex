#!/usr/bin/env python3
"""
Zero-dependency standard-library verifier for:
  Two 9.1-Year Outer Classical KBOs Locked via Archival DECam (W84)
  (2026 ES128 and 2023 FV47)

Run:
  python3 -I -W error findings/code/two-rubin-outer-classical-kbo-decam-recoveries/verify.py
"""

from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "two-rubin-outer-classical-kbo-decam-recoveries.md"
A_NEPTUNE_AU = 30.06896348


def load_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rms_1d(rows: list[dict[str, str]]) -> float:
    s2 = sum(float(r["oc_ra_as"]) ** 2 + float(r["oc_dec_as"]) ** 2 for r in rows)
    return math.sqrt(s2 / (2.0 * len(rows)))


def approx(a: float, b: float, tol: float, label: str) -> None:
    if abs(a - b) > tol:
        raise AssertionError(f"Parity mismatch for {label}: recomputed={a} vs table={b} (tol={tol})")


def main() -> int:
    orbits = load_csv("orbits_summary.csv")
    dets = load_csv("decam_archival_detections.csv")
    all_obs = load_csv("astrometry_all_obs.csv")
    looo = load_csv("cold_start_looo.csv")
    w93_blind = load_csv("fv47_w93_blind_residuals.csv")
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))

    assert len(orbits) == 2, f"Expected 2 objects, got {len(orbits)}"
    assert len(dets) == 7, f"Expected 7 primary DECam W84 detections, got {len(dets)}"
    assert len(all_obs) == 108, f"Expected 108 total observations (31 + 77), got {len(all_obs)}"
    assert len(looo) == 6, f"Expected 6 cold-start N-body LOOO oppositions, got {len(looo)}"
    assert len(w93_blind) == 6, f"Expected 6 2023 FV47 KMTNet W93 rows, got {len(w93_blind)}"

    print("Verifying 2 outer classical KBO archival DECam (W84) recoveries (2026 ES128 & 2023 FV47)...")

    # 1. Recompute orbit-fit, residual, dynamical, diameter, branch-shift, and null metrics
    for orb in orbits:
        desig = orb["desig"]
        o_rows = [r for r in all_obs if r["desig"] == desig]
        x05_rows = [r for r in o_rows if r["obscode"] == "X05"]
        w93_rows = [r for r in o_rows if r["obscode"] == "W93"]
        w84_rows = [r for r in o_rows if r["obscode"] == "W84"]
        d_rows = [r for r in dets if r["desig"] == desig]

        assert len(o_rows) == int(orb["n_obs_total"]), f"{desig} total obs mismatch"
        assert len(x05_rows) == int(orb["n_obs_x05"]), f"{desig} X05 obs mismatch"
        assert len(w93_rows) == int(orb["n_obs_w93"]), f"{desig} W93 obs mismatch"
        assert len(w84_rows) == int(orb["n_obs_w84"]) == len(d_rows), f"{desig} W84 obs mismatch"

        years = sorted({int(r["year"]) for r in o_rows})
        assert len(years) == int(orb["n_opp"]), f"{desig} opposition count mismatch"
        assert "-".join(map(str, years)) == orb["years"], f"{desig} years mismatch"

        mjds = [float(r["mjd_utc"]) for r in o_rows]
        arc_yr = (max(mjds) - min(mjds)) / 365.25
        approx(arc_yr, float(orb["arc_yr"]), 0.002, f"{desig} arc_yr")

        # Recompute RMS_1D, RMS_2D, subgroup RMS, weighted chi2, dof, red_chi2 from raw residuals
        r_all = rms_1d(o_rows)
        r_x05 = rms_1d(x05_rows)
        r_w84 = rms_1d(w84_rows)
        dof = 2 * len(o_rows) - 6
        chi2 = sum(
            (float(r["oc_ra_as"]) / float(r["sigma_weight_as"])) ** 2
            + (float(r["oc_dec_as"]) / float(r["sigma_weight_as"])) ** 2
            for r in o_rows
        )
        red_chi2 = chi2 / dof

        approx(r_all, float(orb["rms_1d_as"]), 0.0005, f"{desig} rms_1d_as")
        approx(r_all * math.sqrt(2.0), float(orb["rms_2d_as"]), 0.0006, f"{desig} rms_2d_as")
        approx(r_x05, float(orb["x05_rms_1d_as"]), 0.0005, f"{desig} x05_rms_1d_as")
        approx(r_w84, float(orb["w84_rms_1d_as"]), 0.0005, f"{desig} w84_rms_1d_as")
        if w93_rows:
            approx(rms_1d(w93_rows), float(orb["w93_rms_1d_as"]), 0.0005, f"{desig} w93_rms_1d_as")
        assert dof == int(orb["dof"]), f"{desig} dof mismatch"
        approx(chi2, float(orb["chi2_weighted"]), 0.03, f"{desig} chi2_weighted")
        approx(red_chi2, float(orb["red_chi2"]), 0.001, f"{desig} red_chi2")

        # Recompute Keplerian identities and period ratio P / P_Neptune
        a_b = float(orb["a_bary_au"])
        e_b = float(orb["e_bary"])
        q_b = float(orb["q_bary_au"])
        Q_b = float(orb["Q_bary_au"])
        approx(a_b * (1.0 - e_b), q_b, 0.001, f"{desig} q = a(1-e)")
        approx(a_b * (1.0 + e_b), Q_b, 0.003, f"{desig} Q = a(1+e)")
        p_pn = (a_b / A_NEPTUNE_AU) ** 1.5
        approx(p_pn, float(orb["P_over_P_Neptune"]), 0.0002, f"{desig} P/P_Neptune")

        # Recompute diameter ranges for p_V in [0.20, 0.04] from both H_V and H_MPC
        hv = float(orb["H_V_x05_median"])
        hmpc = float(orb["H_mpc"])
        approx(1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * hv)), float(orb["D_km_HV_p020"]), 0.2, f"{desig} D_HV_lo")
        approx(1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * hv)), float(orb["D_km_HV_p004"]), 0.2, f"{desig} D_HV_hi")
        approx(1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * hmpc)), float(orb["D_km_HMPC_p020"]), 0.2, f"{desig} D_HMPC_lo")
        approx(1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * hmpc)), float(orb["D_km_HMPC_p004"]), 0.2, f"{desig} D_HMPC_hi")

        # Recompute Clopper-Pearson 95% upper bound for 0/200 equalized shifted-orbit nulls
        n_tr = int(orb["null_trials"])
        n_fp = int(orb["null_fp_equalized"])
        assert n_tr == 200 and n_fp == 0, f"{desig} null rate != 0/200"
        ub95 = 1.0 - (0.05 ** (1.0 / n_tr))
        approx(ub95, float(orb["null_ub95"]), 0.0001, f"{desig} null_ub95")

        # Verify per-DOF branch shift == 6D branch shift / sqrt(6) (fixed & empirical)
        approx(
            float(orb["branch_shift_6d_fixed"]) / math.sqrt(6.0),
            float(orb["branch_shift_per_dof_fixed"]),
            0.001,
            f"{desig} branch_shift_per_dof_fixed",
        )
        approx(
            float(orb["branch_shift_6d_emp"]) / math.sqrt(6.0),
            float(orb["branch_shift_per_dof_emp"]),
            0.001,
            f"{desig} branch_shift_per_dof_emp",
        )

        print(
            f"  [OK] {desig:10s} | {orb['dyn_class']:24s} | {len(years)} opp ({arc_yr:.3f} yr, "
            f"{len(o_rows)} obs, {len(w84_rows)} W84) | a={a_b:.5f} AU, q={q_b:.5f} AU | "
            f"RMS={r_all:.4f}\" (W84 {r_w84:.4f}\") | nulls=0/200"
        )

    # 2. Verify oc_tot_as == hypot(oc_ra, oc_dec) across all 108 obs + 7 W84 dets + exact W84 parity
    for r in all_obs:
        approx(
            math.hypot(float(r["oc_ra_as"]), float(r["oc_dec_as"])),
            float(r["oc_tot_as"]),
            0.0002,
            f"oc_tot_as {r['desig']} {r['date_utc']}",
        )
    w84_obs_map = {(r["desig"], r["date_utc"]): r for r in all_obs if r["obscode"] == "W84"}
    det_map = {(d["desig"], d["date_utc"]): d for d in dets}
    assert sorted(w84_obs_map.keys()) == sorted(det_map.keys()), (
        "W84 date_utc mismatch between astrometry_all_obs.csv and decam_archival_detections.csv"
    )
    for key, d in det_map.items():
        r = w84_obs_map[key]
        approx(math.hypot(float(d["oc_ra_as"]), float(d["oc_dec_as"])), float(d["oc_tot_as"]), 0.0002, f"det oc_tot {key}")
        approx(float(d["oc_ra_as"]), float(r["oc_ra_as"]), 0.0001, f"W84 oc_ra parity {key}")
        approx(float(d["oc_dec_as"]), float(r["oc_dec_as"]), 0.0001, f"W84 oc_dec parity {key}")
    print("  [OK] All 108 obs & 7 W84 rows pass oc_tot == hypot(oc_ra, oc_dec) and exact W84 date/residual parity.")

    # 3. Verify Gaia DR3 WCS zero-point sign convention & static/interloper gates on all 7 W84 detections
    for d in dets:
        n_st = int(d["gaia_n_stars"])
        assert n_st >= 45, f"Low Gaia star count on {d['desig']} {d['date_utc']}: {n_st}"
        ra_w, dec_w = float(d["ra_wcs_deg"]), float(d["dec_wcs_deg"])
        ra_g, dec_g = float(d["ra_gaia_deg"]), float(d["dec_gaia_deg"])
        dra, ddec = float(d["gaia_dRA_as"]), float(d["gaia_dDec_as"])
        cosd = math.cos(math.radians(dec_w))
        pred_ra_g = (ra_w - (dra / 3600.0) / cosd) % 360.0
        pred_dec_g = dec_w - (ddec / 3600.0)
        approx(((ra_g - pred_ra_g + 180.0) % 360.0 - 180.0) * cosd * 3600.0, 0.0, 0.002, f"Gaia RA sign {d['desig']} {d['date_utc']}")
        approx((dec_g - pred_dec_g) * 3600.0, 0.0, 0.002, f"Gaia Dec sign {d['desig']} {d['date_utc']}")
        assert int(d["ps1_n_le_3as"]) == 0, f"PS1 source <=3\" on {d['desig']} {d['date_utc']}"
        if d["skybot_nearest_le_60as_sep_as"]:
            assert float(d["skybot_nearest_le_60as_sep_as"]) > 30.0, f"SkyBoT interloper <=30\" on {d['desig']}"
    print("  [OK] All 7 DECam W84 detections pass Gaia DR3 tie sign check (45-96 stars/CCD), PS1=0, SkyBoT>30\".")

    # 4. Verify all 6 exact 80-clone N-body cold-start LOOO holdout ratios
    max_z_fix = 0.0
    for row in looo:
        med_e = float(row["blind_med_err_as"])
        sig_f = float(row["sigma_sky_fixed_as"])
        z_f = med_e / sig_f
        approx(z_f, float(row["z_fixed"]), 0.005, f"LOOO fixed z {row['desig']} {row['held_out_year']}")
        assert z_f <= 1.60, f"LOOO fixed z > 1.60 on {row['desig']} {row['held_out_year']}"
        max_z_fix = max(max_z_fix, z_f)
        if row["sigma_sky_emp_as"]:
            sig_e = float(row["sigma_sky_emp_as"])
            z_e = med_e / sig_e
            tol_e = max(0.01, (0.0006 / sig_e) * (1.0 + z_e))
            approx(z_e, float(row["z_emp"]), tol_e, f"LOOO emp z {row['desig']} {row['held_out_year']}")
    print(f"  [OK] All 6/6 exact 80-clone N-body cold-start LOOO oppositions pass (max z_fixed = {max_z_fix:.3f} sigma).")

    # 5. Verify 2023 FV47 blind X05+W84 -> 2023 KMTNet W93 table & true O - C positive outlier sign!
    fv_w93_all = [r for r in all_obs if r["desig"] == "2023 FV47" and r["obscode"] == "W93"]
    assert len(fv_w93_all) == len(w93_blind) == 6
    blind_tots = []
    outlier_checked = False
    for bw, aw in zip(w93_blind, fv_w93_all):
        approx(float(bw["mjd_utc"]), float(aw["mjd_utc"]), 0.0001, "W93 MJD parity")
        approx(math.hypot(float(bw["blind_x05_w84_oc_ra_as"]), float(bw["blind_x05_w84_oc_dec_as"])),
               float(bw["blind_x05_w84_oc_tot_as"]), 0.0002, "W93 blind hypot")
        approx(math.hypot(float(bw["weighted_4opp_oc_ra_as"]), float(bw["weighted_4opp_oc_dec_as"])),
               float(bw["weighted_4opp_oc_tot_as"]), 0.0002, "W93 weighted hypot")
        approx(math.hypot(float(bw["unweighted_4opp_oc_ra_as"]), float(bw["unweighted_4opp_oc_dec_as"])),
               float(bw["unweighted_4opp_oc_tot_as"]), 0.0002, "W93 unweighted hypot")
        approx(float(bw["weighted_4opp_oc_ra_as"]), float(aw["oc_ra_as"]), 0.0001, "W93 weighted RA parity")
        approx(float(bw["weighted_4opp_oc_dec_as"]), float(aw["oc_dec_as"]), 0.0001, "W93 weighted Dec parity")
        blind_tots.append(float(bw["blind_x05_w84_oc_tot_as"]))
        if abs(float(bw["mjd_utc"]) - 60027.19918) < 1e-4:
            # Verify true O - C = obs - pred positive sign (+0.9052" blind / +0.7170" weighted / +0.6188" unweighted)
            assert float(bw["blind_x05_w84_oc_ra_as"]) > +0.89, "Expected positive true O-C on MJD 60027.19918"
            assert float(bw["weighted_4opp_oc_ra_as"]) > +0.70, "Expected positive true O-C on MJD 60027.19918"
            assert float(bw["unweighted_4opp_oc_ra_as"]) > +0.60, "Expected positive true O-C on MJD 60027.19918"
            outlier_checked = True
    assert outlier_checked, "MJD 60027.19918 W93 outlier row missing"
    med_blind_w93 = statistics.median(blind_tots)
    approx(med_blind_w93, float(summary["objects"]["2023 FV47"]["mode_comparisons"]["mode3_x05_w84_only"]["blind_2023_w93_med_err_as"]), 0.0005, "FV47 blind W93 median")
    assert med_blind_w93 < 0.40, f"Blind W93 median {med_blind_w93}\" >= 1 KMTNet pixel (0.40\")"
    print(f"  [OK] 2023 FV47 blind X05+W84 -> 2023 W93 verified (median {med_blind_w93:.4f}\" < 0.40\"; MJD 60027.19918 true O-C > +0.90\").")

    # 6. Verify credit.observed_by proposal-ID set parity in finding markdown against decam_archival_detections.csv
    if FINDING_MD.is_file():
        md_txt = FINDING_MD.read_text(encoding="utf-8")
        m_obs = re.search(r"^\s*observed_by:\s*(.+)$", md_txt, flags=re.M)
        assert m_obs is not None, "Missing credit.observed_by in finding markdown"
        md_propids = sorted(set(re.findall(r"\b20\d{2}[AB]-\d{4}\b", m_obs.group(1))))
        csv_propids = sorted({d["propid"].strip() for d in dets if d["propid"].strip()})
        assert md_propids == csv_propids, f"credit.observed_by propid mismatch: md={md_propids} vs csv={csv_propids}"
        print(f"  [OK] credit.observed_by matches all {len(csv_propids)} unique DECam proposal IDs in CSV: {csv_propids}")

    # 7. Verify forensic cross-blanking, stress-test, and zero-pull receipts in summary.json
    es_f = summary["objects"]["2026 ES128"]["forensics"]
    assert es_f["mutual_cross_blanking_2017_03_02_vs_03"]["both_blank"] is True
    assert es_f["mutual_cross_blanking_2018_05_15_vs_16"]["both_blank"] is True
    es_drop = es_f["drop_2017_03_02_stress_test"]
    assert es_drop["n_opp_locked"] == 3 and es_drop["blind_oc_dec_as"] < 0.0 and es_drop["z_fixed"] < 1.0

    fv_f = summary["objects"]["2023 FV47"]["forensics"]
    cb17 = fv_f["cross_blanking_2017_03_26_vs_03_24_25_18_of_18"]
    assert len(cb17) == 18 and all(x["blank"] for x in cb17), "2023 FV47 18/18 cross-blanking failed"
    assert fv_f["neighbor_2019_04_05_vr_zero_pull"]["tight_core_vs_full_patch"]["shift_2d_as"] < 0.05
    assert fv_f["neighbor_2019_04_05_vr_zero_pull"]["x05_w84_only_oc_tot_as"] < 0.03
    print("  [OK] All forensic cross-blanking, drop-frame stress-test, and zero-pull receipts verified.")

    print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
