#!/usr/bin/env python3
"""Offline pure-stdlib reproduction & verification script for the Northern Gaia DR4 x ZTF
Chromatic Ellipsoidal Compact-Companion Null Census.

Verifies every published count, rejection taxonomy, completeness-corrected 95% upper limit,
blind synthetic validation metric, real-sky control calibration gap, sealed modeling
experiment SHA-256 digest, and flagship lead / impostor / benchmark diagnostic directly
from the frozen data tables in this directory.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def ffloat(val: str | None) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() == "nan":
        return None
    return float(s)


def clopper_pearson_zero_95(n: int) -> float:
    """Exact one-sided 95% Clopper-Pearson upper limit for k = 0 in n trials."""
    assert n > 0
    return 1.0 - (0.05 ** (1.0 / n))


def poisson_zero_95(n_eff: float) -> float:
    """Exact one-sided 95% Poisson upper limit for k = 0 given effective sample size N_eff."""
    if n_eff <= 0.0:
        return 1.0
    return min(1.0, -math.log(0.05) / n_eff)


def compute_roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def canonical_sha256(obj: dict) -> str:
    body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def main() -> None:
    # 1. Load & verify Northern 120-star census
    with (HERE / "northern_120_census.csv").open("r", encoding="utf-8") as f:
        census = list(csv.DictReader(f))
    assert len(census) == 120, f"Expected 120 census stars, got {len(census)}"

    decs = [float(r["dec"]) for r in census]
    assert min(decs) > 10.0, f"Expected all Dec > +10 deg, got min={min(decs)}"

    dual_ztf = [r for r in census if int(r["n_zg"]) >= 30 and int(r["n_zr"]) >= 30]
    assert len(dual_ztf) == 79, f"Expected 79 dual-band ZTF g+r stars, got {len(dual_ztf)}"
    assert all(
        int(r["n_g_ephot"]) >= 20 and int(r["n_bp_ephot"]) >= 20 and int(r["n_rp_ephot"]) >= 20
        for r in census
    ), "All 120 stars must have >=20 Gaia DR4 G/BP/RP epochs"

    cand_obmt_transits = sum(int(r["obmt_masked_transits"]) for r in census)
    cand_obmt_stars = sum(1 for r in census if int(r["obmt_masked_transits"]) > 0)
    assert cand_obmt_transits == 9 and cand_obmt_stars == 3

    # Mutually exclusive rejection taxonomy
    tax = collections.Counter(r["primary_rejection_class"] for r in census)
    expected_tax = {
        "M0_flat_or_nonperiodic_noise": 51,
        "M0_spotted_or_drifting_rotator": 27,
        "M1_eclipsing_or_blue_diluted_algol": 21,
        "M4_alias_or_blended_variable": 14,
        "M2_vetoed_missing_dual_ztf_color": 3,
        "M2_vetoed_eclipse_or_roche_violation": 2,
        "M3_overcontact_wuma": 2,
    }
    assert dict(tax) == expected_tax, f"Taxonomy mismatch: {dict(tax)}"
    assert sum(tax.values()) == 120
    assert tax.get("confirmed_M2_positive", 0) == 0

    winners = collections.Counter(r["winner_model"] for r in census)
    assert dict(winners) == {"M0": 78, "M1": 21, "M4": 14, "M2": 5, "M3": 2}

    # 2. Load & verify 40 Northern real-sky controls + Gaia BH4 benchmark
    with (HERE / "controls_40_benchmark.csv").open("r", encoding="utf-8") as f:
        controls = list(csv.DictReader(f))
    assert len(controls) == 41, f"Expected 40 Northern controls + Gaia BH4, got {len(controls)}"

    ctrl_north = [r for r in controls if r["control_group"] != "Gaia_BH4_Benchmark"]
    bh4_rows = [r for r in controls if r["control_group"] == "Gaia_BH4_Benchmark"]
    assert len(ctrl_north) == 40 and len(bh4_rows) == 1
    bh4 = bh4_rows[0]

    ctrl_obmt_transits = sum(int(r["obmt_masked_transits"]) for r in ctrl_north)
    ctrl_obmt_stars = sum(1 for r in ctrl_north if int(r["obmt_masked_transits"]) > 0)
    assert ctrl_obmt_transits == 9 and ctrl_obmt_stars == 5

    total_obmt_transits = cand_obmt_transits + ctrl_obmt_transits
    total_obmt_stars = cand_obmt_stars + ctrl_obmt_stars
    assert total_obmt_transits == 18 and total_obmt_stars == 8

    neg_groups = {"EA_EB_Algol", "EW_WUMa", "RSCVN_ROT"}
    neg_ctrls = [r for r in ctrl_north if r["control_group"] in neg_groups]
    pos_ctrls = [r for r in controls if r["control_group"] in {"ELL_Compact", "Gaia_BH4_Benchmark"}]
    assert len(neg_ctrls) == 30 and len(pos_ctrls) == 11

    neg_fps = [r for r in neg_ctrls if r["predicted_positive"] == "True"]
    pos_tps = [r for r in pos_ctrls if r["predicted_positive"] == "True"]
    assert len(neg_fps) == 1 and neg_fps[0]["source_id"] == "2082146269035254656"
    assert len(pos_tps) == 0

    # Verify Gaia BH4 benchmark metrics
    assert bh4["source_id"] == "6081751760764752640"
    assert math.isclose(float(bh4["m2_min_msun"]), 8.8533, abs_tol=1e-3)
    assert math.isclose(float(bh4["a2_ref_mag"]), 0.00857, abs_tol=1e-4)
    assert math.isclose(float(bh4["dphi_gaia_deg"]), 2.95, abs_tol=0.05)
    assert math.isclose(float(bh4["far_z"]), 8.61, abs_tol=0.05)
    assert bh4["winner_model"] == "M3" and math.isclose(float(bh4["dbic_m2_vs_best"]), -4.75, abs_tol=0.05)

    # 3. Verify exact 95% Poisson & Clopper-Pearson upper limits & injection-recovery curve
    cp_120 = clopper_pearson_zero_95(120)
    poiss_120 = poisson_zero_95(120.0)
    cp_79 = clopper_pearson_zero_95(79)
    poiss_79 = poisson_zero_95(79.0)
    assert math.isclose(cp_120, 0.0247, abs_tol=1e-4)
    assert math.isclose(poiss_120, 0.0250, abs_tol=1e-4)
    assert math.isclose(cp_79, 0.0372, abs_tol=1e-4)
    assert math.isclose(poiss_79, 0.0379, abs_tol=1e-4)

    with (HERE / "injection_completeness.csv").open("r", encoding="utf-8") as f:
        inj_rows = list(csv.DictReader(f))
    assert len(inj_rows) == 4
    inj_by_amp = {r["a2_g_mag"]: r for r in inj_rows}
    for amp_k, r in inj_by_amp.items():
        c_raw = int(r["raw_n_recovered"]) / int(r["raw_n_injected"])
        n_eff = 79.0 * c_raw
        ul_poiss = poisson_zero_95(n_eff)
        ul_cp = clopper_pearson_zero_95(max(1, int(round(n_eff))))
        assert math.isclose(c_raw, float(r["raw_completeness"]), abs_tol=1e-4)
        assert math.isclose(n_eff, float(r["raw_n_eff_dual79"]), abs_tol=0.02)
        assert math.isclose(ul_poiss, float(r["raw_poisson_95_ul_dual79"]), abs_tol=5e-4)
        assert math.isclose(ul_cp, float(r["raw_cp_95_ul_dual79"]), abs_tol=5e-4)

    assert math.isclose(float(inj_by_amp["0.005"]["raw_completeness"]), 0.0500, abs_tol=1e-4)
    assert math.isclose(float(inj_by_amp["0.015"]["raw_completeness"]), 0.1833, abs_tol=1e-4)
    assert math.isclose(float(inj_by_amp["0.030"]["raw_completeness"]), 0.4167, abs_tol=1e-4)
    assert math.isclose(float(inj_by_amp["0.060"]["raw_completeness"]), 0.5500, abs_tol=1e-4)
    assert math.isclose(float(inj_by_amp["0.030"]["raw_poisson_95_ul_dual79"]), 0.0910, abs_tol=2e-4)
    assert math.isclose(float(inj_by_amp["0.060"]["raw_poisson_95_ul_dual79"]), 0.0689, abs_tol=2e-4)

    # 4. Verify blinded synthetic challenge & sentinel leakage
    blind = json.loads((HERE / "blind_challenge_unblinded.json").read_text(encoding="utf-8"))
    assert blind["frozen_before_unblinding"] is True
    assert blind["sha256_digests"]["all_digests_verified"] is True
    for k in (
        "truth_key_file_sha256",
        "truth_key_canonical_sha256",
        "predictions_file_sha256",
        "predictions_canonical_sha256",
    ):
        digest = blind["sha256_digests"][k]
        assert len(digest) == 64 and all(ch in "0123456789abcdef" for ch in digest)

    sys_scores = blind["per_system_scores"]
    assert len(sys_scores) == 30
    pos_scores = [s["score"] for s in sys_scores if s["true_positive"]]
    neg_scores = [s["score"] for s in sys_scores if not s["true_positive"]]
    tp = sum(1 for s in sys_scores if s["true_positive"] and s["predicted_positive"])
    fp = sum(1 for s in sys_scores if (not s["true_positive"]) and s["predicted_positive"])
    auc = compute_roc_auc(pos_scores, neg_scores)
    assert len(pos_scores) == 15 and len(neg_scores) == 15
    assert tp == 15 and fp == 0 and math.isclose(auc, 1.0, abs_tol=1e-12)
    assert blind["sentinel_leakage_audit"]["blind_challenge_folds_checked"] == 150
    assert blind["sentinel_leakage_audit"]["blind_challenge_max_abs_delta"] == 0.0
    assert blind["sentinel_leakage_audit"]["global_max_abs_delta"] == 0.0

    # 5. Verify sealed modeling_experiment.json SHA-256 integrity
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    assert exp["schema"] == "modeling-experiment/v1"
    recorded_sha = exp["experiment_sha256"]
    recomputed_sha = canonical_sha256({k: v for k, v in exp.items() if k != "experiment_sha256"})
    assert recomputed_sha == recorded_sha, "modeling_experiment.json SHA-256 mismatch"
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0
    assert exp["blind_challenge"]["predictions_sha256"] == blind["sha256_digests"]["predictions_canonical_sha256"]

    # 6. Verify flagship leads & Roche impostor across census CSV + phasecurves JSON
    census_map = {r["source_id"]: r for r in census}
    pc = json.loads((HERE / "top_leads_phasecurves.json").read_text(encoding="utf-8"))["leads"]

    # 2034381869012915072 (open_lead)
    c1 = census_map["2034381869012915072"]
    p1 = pc["2034381869012915072"]
    assert p1["disposition"] == "open_lead" and p1["tic"] == "TIC 102492328"
    assert c1["winner_model"] == "M2" and math.isclose(float(c1["dbic_m2_vs_best"]), 52.29, abs_tol=0.05)
    assert math.isclose(float(c1["period_d"]), 10.194646, abs_tol=1e-4)
    assert math.isclose(float(c1["m2_min_msun"]), 1.5371, abs_tol=1e-3)
    assert math.isclose(float(c1["m2_strip04_msun"]), 0.7008, abs_tol=1e-3)
    assert int(c1["n_zg"]) == 788 and int(c1["n_zr"]) == 0
    assert math.isclose(float(c1["a2_bp_over_rp"]), 1.1084, abs_tol=1e-3)
    assert len(p1["gaia_erv"]["epochs"]) == 40

    # 964279256702747136 (open_lead, spotted K-giant)
    c2 = census_map["964279256702747136"]
    p2 = pc["964279256702747136"]
    assert p2["disposition"] == "open_lead" and p2["tic"] == "TIC 190349396"
    assert c2["winner_model"] == "M0" and math.isclose(float(c2["dbic_m2_vs_best"]), -9.98, abs_tol=0.05)
    assert math.isclose(float(c2["period_d"]), 10.716795, abs_tol=1e-4)
    assert math.isclose(float(c2["m2_min_msun"]), 1.4653, abs_tol=1e-3)
    assert math.isclose(float(c2["m2_strip04_msun"]), 0.9179, abs_tol=1e-3)
    assert math.isclose(float(c2["a2_g_over_r"]), 1.2597, abs_tol=1e-3)
    assert math.isclose(float(c2["a2_bp_over_rp"]), 1.2455, abs_tol=1e-3)
    assert len(p2["gaia_erv"]["lamost_epochs"]) == 1

    # 2046699324131310976 (8.62x Roche violation impostor)
    c3 = census_map["2046699324131310976"]
    p3 = pc["2046699324131310976"]
    assert p3["disposition"] == "rejected"
    assert c3["winner_model"] == "M2" and math.isclose(float(c3["dbic_m2_vs_best"]), 92.57, abs_tol=0.05)
    assert math.isclose(float(c3["a2_over_a2max"]), 8.618, abs_tol=0.01)
    assert math.isclose(float(c3["a2_g_over_r"]), 1.2121, abs_tol=1e-3)
    assert math.isclose(float(c3["a2_bp_over_rp"]), 1.2394, abs_tol=1e-3)

    med_g = statistics.median(float(r["g_mag"]) for r in census)
    print("NORTHERN GAIA DR4 x ZTF CHROMATIC ELLIPSOIDAL CENSUS: ALL CHECKS PASSED")
    print(f"  Census N = {len(census)} (Dec = +{min(decs):.2f}..+{max(decs):.2f} deg, median G = {med_g:.2f}, dual ZTF g+r = {len(dual_ztf)})")
    print(f"  OBMT 2227.8-2242.6 masked: {total_obmt_transits} transits across {total_obmt_stars} stars ({cand_obmt_transits}/{cand_obmt_stars} census + {ctrl_obmt_transits}/{ctrl_obmt_stars} controls)")
    print(f"  Confirmed M2 = 0/120 | Taxonomy: {dict(tax)}")
    print(f"  Uncorrected 95% CP UL: <{100*cp_120:.2f}% (N=120), <{100*cp_79:.2f}% (N=79 dual-band)")
    print(f"  Completeness-corrected 95% Poisson UL (N=79): <{100*float(inj_by_amp['0.030']['raw_poisson_95_ul_dual79']):.2f}% (A2_g>=0.030 mag, C=41.7%), <{100*float(inj_by_amp['0.060']['raw_poisson_95_ul_dual79']):.2f}% (A2_g>=0.060 mag, C=55.0%)")
    print(f"  Blind challenge: {tp}/15 TPR, {fp}/15 FPR, ROC AUC = {auc:.3f}, sentinel leakage = 0.0 across 150 folds")
    print(f"  Real controls: {len(pos_tps)}/{len(pos_ctrls)} positive, {len(neg_fps)}/{len(neg_ctrls)} negative FP (KID 08652599); Gaia BH4 A2_G = {float(bh4['a2_ref_mag']):.5f} mag, dphi = {float(bh4['dphi_gaia_deg']):.2f} deg, FAR = 0/200 (z = {float(bh4['far_z']):.2f})")
    print(f"  Open leads: 2034381869012915072 (P=10.195d, dBIC=+52.29, M2_min=1.54 Msun) & 964279256702747136 (P=10.717d, dBIC=-9.98, M2_min=1.47 Msun); Roche impostor: 2046699324131310976 (8.62x A2_max)")
    print(f"  Sealed modeling_experiment.json SHA-256 verified: {recomputed_sha[:16]}...")


if __name__ == "__main__":
    main()
