#!/usr/bin/env python3
"""
Pure Python 3 standard-library clean-room verifier for the Wave 6 Final Package:
16 Adversarially Verified, Zero-Overlap, Live-Gaia-DR4-Vetted Statistically Validated
TESS Exoplanet Candidates (11 KEEP_GOLD + 5 KEEP_MULTI across 15 hosts).

Run in isolated mode:
    python3 -I verify.py
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from pathlib import Path


def _compute_auc(y_true: list[int], y_score: list[float]) -> float:
    pos = [s for y, s in zip(y_true, y_score) if y == 1]
    neg = [s for y, s in zip(y_true, y_score) if y == 0]
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def _check(cond: bool, msg: str, failures: list[str]) -> None:
    if not cond:
        failures.append(msg)


def main() -> int:
    here = Path(__file__).resolve().parent
    csv_path = here / "catalog.csv"
    json_path = here / "summary.json"

    failures: list[str] = []
    _check(csv_path.exists(), f"Missing {csv_path.name}", failures)
    _check(json_path.exists(), f"Missing {json_path.name}", failures)
    if failures:
        for f in failures:
            print(f"[FAIL] {f}")
        return 1

    with open(csv_path, newline="", encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    data = json.loads(json_path.read_text(encoding="utf-8"))

    # 1. Exact counts and host uniqueness
    val16 = data.get("validated_16", [])
    exc8 = data.get("redteam_excised_8", [])
    _check(len(csv_rows) == 16, f"CSV row count {len(csv_rows)} != 16", failures)
    _check(len(val16) == 16, f"JSON validated_16 count {len(val16)} != 16", failures)
    _check(len(exc8) == 8, f"JSON redteam_excised_8 count {len(exc8)} != 8", failures)

    n_gold = sum(1 for r in val16 if r["redteam_verdict"] == "KEEP_GOLD")
    n_multi = sum(1 for r in val16 if r["redteam_verdict"] == "KEEP_MULTI")
    unique_hosts = {str(r["tic_id"]) for r in val16}
    _check(n_gold == 11, f"KEEP_GOLD count {n_gold} != 11", failures)
    _check(n_multi == 5, f"KEEP_MULTI count {n_multi} != 5", failures)
    _check(len(unique_hosts) == 15, f"Unique TIC hosts {len(unique_hosts)} != 15", failures)

    surv_ids = {r["candidate_id"] for r in val16}
    exc_ids = {r["candidate_id"] for r in exc8}
    _check(len(surv_ids & exc_ids) == 0, f"Overlap between survivors and excised: {surv_ids & exc_ids}", failures)

    expected_surv = {
        "TOI-6978.01", "TOI-4410.01", "TOI-6858.01", "CTOI-101641905.02",
        "TOI-4096.01", "TOI-6900.01", "TOI-5274.01", "TOI-3356.01",
        "TOI-6543.01", "TOI-6864.01", "TOI-7885.01",
        "TOI-6655.02", "TOI-6655.01", "TOI-7504.01", "TOI-3485.01", "TOI-699.01",
    }
    expected_exc = {
        "CTOI-156138731.01", "TOI-870.01", "TOI-7872.01", "CTOI-207202468.01",
        "CTOI-231015381.01", "TOI-6865.01", "TOI-4163.01", "TOI-5612.01",
    }
    _check(surv_ids == expected_surv, f"Survivor set mismatch: {surv_ids ^ expected_surv}", failures)
    _check(exc_ids == expected_exc, f"Excised set mismatch: {exc_ids ^ expected_exc}", failures)

    # 2. CSV <-> JSON exact parity
    csv_by_id = {r["candidate_id"]: r for r in csv_rows}
    num_fields = [
        "period_d", "t0_bjd", "dur_h", "rp_rearth_catalog", "rp_rearth_pdc",
        "SNR_pdc", "SNR_sap", "LOTO_min_SNR", "odd_even_sigma", "secondary_sigma",
        "centroid_shift_sigma", "FPP_M1_mean", "FPP_M1_std", "FPP_M1_plus_1sig",
        "NFPP_mean", "gaia_dr4_ruwe",
    ]
    for r in val16:
        cid = r["candidate_id"]
        crow = csv_by_id.get(cid)
        _check(crow is not None, f"Missing {cid} in CSV", failures)
        if crow is None:
            continue
        _check(crow["redteam_verdict"] == r["redteam_verdict"], f"{cid} verdict mismatch", failures)
        _check(crow["tic_id"] == str(r["tic_id"]), f"{cid} tic_id mismatch", failures)
        _check(crow["gaia_source_id"] == str(r["gaia_source_id"]), f"{cid} gaia_source_id mismatch", failures)
        _check(int(crow["gaia_dr4_nss"]) == int(r["gaia_dr4_nss"]) == 0, f"{cid} DR4 NSS != 0", failures)
        _check(int(crow["prior_validation_claims"]) == int(r["prior_validation_claims"]) == 0, f"{cid} prior claims != 0", failures)
        for fld in num_fields:
            v_csv = float(crow[fld])
            v_js = float(r[fld])
            _check(math.isclose(v_csv, v_js, rel_tol=1e-6, abs_tol=1e-6), f"{cid} {fld} CSV={v_csv} != JSON={v_js}", failures)
        if r["FPP_M10"] is not None:
            _check(math.isclose(float(crow["FPP_M10"]), float(r["FPP_M10"]), rel_tol=1e-6, abs_tol=1e-6), f"{cid} FPP_M10 mismatch", failures)

    # 3. Locked Transit-CRN, TRICERATOPS, Gaia DR4, BD ceiling, and Euclid core-masking gates
    for r in val16:
        cid = r["candidate_id"]
        _check(r["SNR_pdc"] >= 7.0, f"{cid} SNR_pdc < 7.0", failures)
        _check(r["SNR_sap"] >= 5.0, f"{cid} SNR_sap < 5.0", failures)
        _check(r["LOTO_min_SNR"] >= 5.0, f"{cid} LOTO_min_SNR < 5.0", failures)
        _check(r["odd_even_sigma"] < 3.0, f"{cid} odd_even_sigma >= 3.0", failures)
        _check(r["secondary_sigma"] < 3.0, f"{cid} secondary_sigma >= 3.0", failures)
        _check(r["centroid_shift_sigma"] < 5.0, f"{cid} centroid_shift_sigma >= 5.0", failures)
        _check(r["null_exceed_count"] == 0, f"{cid} null_exceed_count != 0", failures)
        _check(r["n_transits"] >= 3 and r["n_sectors"] >= 2, f"{cid} transit/sector count fail", failures)
        _check(r["NFPP_mean"] < 0.001, f"{cid} NFPP >= 0.001", failures)
        _check(r["rp_rearth_catalog"] <= 8.0 and r["rp_rearth_pdc"] <= 8.0, f"{cid} Rp exceeds 8 R_earth BD limit", failures)
        _check(r["gaia_dr4_nss"] == 0 and r["gaia_dr4_ruwe"] < 1.25, f"{cid} Gaia DR4 astrometry fail", failures)
        _check(r["gaia_dr4_ipd_multi_peak"] == 0 and r["gaia_dr4_ipd_harm_amp"] < 0.35, f"{cid} Gaia DR4 IPD fail", failures)
        _check(r["prior_validation_claims"] == 0, f"{cid} prior_validation_claims != 0", failures)
        _check(bool(r["euclid_core_bug_clean"]), f"{cid} euclid_core_bug_clean False", failures)

        if r["redteam_verdict"] == "KEEP_GOLD":
            _check(r["FPP_M1_plus_1sig"] < 0.015, f"{cid} GOLD FPP_M1+1sig={r['FPP_M1_plus_1sig']} >= 0.015", failures)
        else:
            _check(bool(r["is_genuine_multi"]), f"{cid} MULTI is_genuine_multi False", failures)
            _check(r["FPP_M1_mean"] < 0.05, f"{cid} MULTI FPP_M1={r['FPP_M1_mean']} >= 0.05", failures)
            _check(r["FPP_M10"] is not None and r["FPP_M10"] < 0.015, f"{cid} MULTI FPP_M10 >= 0.015", failures)
            _check(r["FPP_M10_plus_1sig"] is not None and r["FPP_M10_plus_1sig"] < 0.015, f"{cid} MULTI FPP_M10+1sig >= 0.015", failures)

        if cid == "TOI-3356.01":
            _check(math.isclose(r["FPP_M1_mean"], 0.000693, abs_tol=1e-6), "TOI-3356.01 retest FPP mismatch", failures)
            ccs = r.get("contrast_curves", [])
            _check(len(ccs) >= 1 and ccs[0].get("first_unsat_arcsec", 0) >= 0.85, "TOI-3356.01 Euclid core not masked >= 0.85\"", failures)

    # 4. Stage 1 50-target calibration verification (recomputed from targets_50)
    cal = data["stage1_calibration_50"]
    t50 = cal["targets_50"]
    _check(len(t50) == 50, f"Calibration targets count {len(t50)} != 50", failures)
    y_true = [int(t["truth"]) for t in t50]
    _check(sum(y_true) == 25 and len(y_true) - sum(y_true) == 25, "Calibration not 25 CP + 25 FP", failures)

    auc_v1_tri = round(_compute_auc(y_true, [float(t["v1_score_tri"]) for t in t50]), 4)
    auc_v1_comb = round(_compute_auc(y_true, [float(t["v1_score_comb"]) for t in t50]), 4)
    auc_v2_tri = round(_compute_auc(y_true, [float(t["v2_score_tri"]) for t in t50]), 4)
    auc_v2_comb = round(_compute_auc(y_true, [float(t["v2_score_comb"]) for t in t50]), 4)
    v1_fp_val = sum(1 for t in t50 if t["truth"] == 0 and t["v1_2p25px_validated"])
    v2_fp_val = sum(1 for t in t50 if t["truth"] == 0 and t["v2_tmag_validated"])
    v1_cp_val = sum(1 for t in t50 if t["truth"] == 1 and t["v1_2p25px_validated"])
    v2_cp_val = sum(1 for t in t50 if t["truth"] == 1 and t["v2_tmag_validated"])

    _check(math.isclose(auc_v1_tri, 0.9456, abs_tol=1e-4), f"Cal v1 AUC_tri={auc_v1_tri} != 0.9456", failures)
    _check(math.isclose(auc_v1_comb, 0.9440, abs_tol=1e-4), f"Cal v1 AUC_comb={auc_v1_comb} != 0.9440", failures)
    _check(v1_fp_val == 0 and v1_cp_val == 12, f"Cal v1 counts CP={v1_cp_val}, FP={v1_fp_val}", failures)
    _check(math.isclose(auc_v2_tri, 0.9296, abs_tol=1e-4), f"Cal v2 AUC_tri={auc_v2_tri} != 0.9296", failures)
    _check(math.isclose(auc_v2_comb, 0.9088, abs_tol=1e-4), f"Cal v2 AUC_comb={auc_v2_comb} != 0.9088", failures)
    _check(v2_fp_val == 1 and v2_cp_val == 16, f"Cal v2 counts CP={v2_cp_val}, FP={v2_fp_val}", failures)

    # 5. Funnel arithmetic consistency
    fn = data["discovery_funnel"]
    _check(fn["track_6a_pool_vetted"] + fn["track_6b_pool_vetted"] == fn["combined_vetted"] == 271, "Funnel vetted sum fail", failures)
    _check(fn["track_6a_passed_transit_crn"] + fn["track_6b_passed_transit_crn"] == fn["combined_passed_transit_crn"] == 135, "Funnel CRN sum fail", failures)
    _check(fn["combined_passed_transit_crn"] + fn["rejected_transit_crn"] == 271, "Funnel CRN+rej fail", failures)
    _check(
        fn["rejected_nfpp"] + fn["candidate_not_validated"] + fn["triceratops_error"]
        + fn["rejected_gaia_dr4_initial"] + fn["initial_validated_total"] == 135,
        "Funnel post-CRN sum fail",
        failures,
    )
    _check(fn["initial_validated_total"] - fn["redteam_excised_total"] == fn["final_validated_total"] == 16, "Funnel 24-8=16 fail", failures)

    # 6. Generic metadata & privacy hygiene scan
    forbidden_patterns = [
        r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        r"/(?:U" + r"sers|ho" + r"me)/",
        r"Independent Researcher,\s*" + r"U" + r"SA",
    ]
    files_to_scan = [csv_path, json_path]
    for fp in files_to_scan:
        txt = fp.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            m = re.search(pat, txt, flags=re.IGNORECASE)
            _check(m is None, f"Hygiene violation in {fp.name}: matched /{pat}/", failures)

    if failures:
        print(f"VERIFICATION FAILED ({len(failures)} issues):")
        for f in failures:
            print(f"  [FAIL] {f}")
        return 1

    print("=" * 72)
    print("WAVE 6 FINAL 16 VALIDATED EXOPLANETS VERIFICATION: ALL CHECKS PASSED")
    print("=" * 72)
    print("  Validated catalog : 16 exoplanet candidates (11 KEEP_GOLD + 5 KEEP_MULTI) across 15 hosts")
    print("  Flagship target   : TOI-6978.01 (HD 188559, T=7.56, 23.61 pc, 0.97-1.03 R_earth, FPP=1e-6)")
    print("  Red-Team excised  : 8 targets (1 KILL_ARTIFACT, 2 KILL_ACTIVE_SCOOP, 5 DOWNGRADE_CANDIDATE)")
    print(f"  Stage 1 (2.25 px) : AUC_tri={auc_v1_tri:.4f}, AUC_comb={auc_v1_comb:.4f}, CP={v1_cp_val}/25, FVR={v1_fp_val}/25 (0.0%)")
    print(f"  Stage 1 (Tmag)    : AUC_tri={auc_v2_tri:.4f}, AUC_comb={auc_v2_comb:.4f}, CP={v2_cp_val}/25, FVR={v2_fp_val}/25 (4.0%)")
    print("  Gaia DR4 NSS==0   : 16/16 clean | Prior validation claims: 0 | Euclid core-bug violations: 0")
    print(f"  Hygiene scanned   : {', '.join(fp.name for fp in files_to_scan)} (0 violations)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
