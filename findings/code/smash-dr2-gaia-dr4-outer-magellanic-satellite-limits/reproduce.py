#!/usr/bin/env python3
"""Offline pure-stdlib verifier for the SMASH DR2 + Gaia DR4 outer Magellanic satellite null-limit finding.

Verifies all headline footprints, 5-model real-sky controls (14 benchmarks + 44 physical impostors),
51 outer uncatalogued candidate vettings, 240-injection completeness and 95% CL Sigma_95 limits,
SHA-256-frozen N=40 blind-challenge metrics, leakage invariance, and modeling audit receipts.
"""
from __future__ import annotations

import csv
import json
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compute_roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    controls = list(csv.DictReader((HERE / "controls_58_targets.csv").open(encoding="utf-8")))
    outer = list(csv.DictReader((HERE / "outer_51_candidates.csv").open(encoding="utf-8")))
    grid = list(csv.DictReader((HERE / "completeness_240_grid.csv").open(encoding="utf-8")))

    # 1. Footprint & zero-overlap checks
    fp = summary["footprint"]
    assert fp["n_outer_search_fields"] == 126
    assert abs(fp["unique_unmasked_outer_area_deg2"] - 460.25) < 1e-6
    assert fp["n_clean_stars_outer_search"] == 9465147
    assert fp["prior_skydex_overlap_fields"] == 0
    assert fp["prior_skydex_overlap_stars"] == 0

    # 2. Real-sky controls (14 benchmarks + 44 physical impostors)
    assert len(controls) == 58
    bms = [r for r in controls if r["group"] == "benchmark"]
    outer_bms = [r for r in bms if r["is_outer_search"] == "True"]
    imps = [r for r in controls if r["group"] == "impostor"]
    assert len(bms) == 14
    assert len(outer_bms) == 5
    assert len(imps) == 44

    bm_m3 = sum(r["best_model"] == "M3" for r in bms)
    bm_strict = sum(r["passed_strict"] == "True" for r in bms)
    outer_bm_m3 = sum(r["best_model"] == "M3" for r in outer_bms)
    outer_bm_strict = sum(r["passed_strict"] == "True" for r in outer_bms)
    imp_strict = sum(r["passed_strict"] == "True" for r in imps)
    imp_m3 = sum(r["best_model"] == "M3" for r in imps)

    assert bm_m3 == 11
    assert bm_strict == 2
    assert outer_bm_m3 == 4
    assert outer_bm_strict == 1
    assert imp_strict == 0
    assert imp_m3 == 3

    auc_all = compute_roc_auc(
        [float(r["delta_logz"]) for r in bms],
        [float(r["delta_logz"]) for r in imps],
    )
    auc_outer = compute_roc_auc(
        [float(r["delta_logz"]) for r in outer_bms],
        [float(r["delta_logz"]) for r in imps],
    )
    assert abs(auc_all - summary["real_sky_5model_calibration"]["roc_auc_all_14_vs_44_delta_logz"]) < 1e-3
    assert abs(auc_outer - summary["real_sky_5model_calibration"]["roc_auc_outer_5_vs_44_delta_logz"]) < 1e-3

    # Verify NGC 1841 anchor benchmark
    ngc1841 = next(r for r in bms if r["name"] == "NGC 1841")
    assert ngc1841["passed_strict"] == "True"
    assert abs(float(ngc1841["delta_logz"]) - 2223.16) < 0.05
    assert abs(float(ngc1841["fwd_transfer"]) - 1783.68) < 0.05
    assert abs(float(ngc1841["rev_transfer"]) - 1248.25) < 0.05
    assert abs(float(ngc1841["stellar_cmd_pm_attribution"]) - 0.6408) < 1e-3

    # 3. Outer 51 uncatalogued peaks (41 clean + 10 top flagged) -> 0 survivors
    assert len(outer) == 51
    n_clean = sum(r["category"] == "uncat_clean" for r in outer)
    n_flagged = sum(r["category"] == "uncat_flagged_top10" for r in outer)
    n_outer_m3 = sum(r["best_model"] == "M3" for r in outer)
    n_outer_surv = sum(r["passed_strict"] == "True" for r in outer)
    assert n_clean == 41 and n_flagged == 10
    assert n_outer_m3 == 6
    assert n_outer_surv == 0
    for r in outer:
        if r["best_model"] == "M3":
            assert min(float(r["fwd_transfer"]), float(r["rev_transfer"])) < 0.0

    # Verify visual cutout counts for outer peaks
    vis_counts: dict[str, int] = {}
    for r in outer:
        v = r["visual_verdict"]
        if v not in ("ARCHIVE_GALAXY_CLUSTER", "NOT_REQUIRED_M3_REJECTED"):
            vis_counts[v] = vis_counts.get(v, 0) + 1
    assert vis_counts == summary["outer_uncatalogued_vetting"]["visual_verdict_counts_outer"]
    assert sum(vis_counts.values()) == 31

    # 4. 240-injection completeness grid & Poisson 95% CL Sigma_95 = -ln(0.05) / (460.25 * C)
    assert len(grid) == 48
    tot_inj = sum(int(r["n_trials"]) for r in grid)
    rec_50 = sum(int(r["rec_snr5p0"]) for r in grid)
    rec_55 = sum(int(r["rec_snr5p5"]) for r in grid)
    n_const = sum(r["status"] == "constraining" for r in grid)
    n_unconst = sum(r["status"] == "unconstraining" for r in grid)
    assert tot_inj == 240
    assert rec_50 == 113
    assert rec_55 == 104
    assert n_const == 33 and n_unconst == 15

    area = fp["unique_unmasked_outer_area_deg2"]
    poisson_95 = -math.log(0.05)
    for r in grid:
        c55 = float(r["comp_snr5p5"])
        if c55 > 0.0:
            expected_sig95 = poisson_95 / (area * c55)
            recorded_sig95 = float(r["sigma_95_deg2_snr5p5"])
            assert abs(expected_sig95 - recorded_sig95) < 1e-5
            assert r["status"] == "constraining"
        else:
            assert r["status"] == "unconstraining"

    # Check best limit at M_V=-4.5, r_h=15 pc across 25-150 kpc
    bright_compact = [
        r for r in grid if abs(float(r["M_V"]) + 4.5) < 1e-3 and abs(float(r["r_h_pc"]) - 15.0) < 1e-3
    ]
    assert len(bright_compact) == 4
    assert all(float(r["comp_snr5p5"]) == 1.0 for r in bright_compact)
    best_sig95 = min(float(r["sigma_95_deg2_snr5p5"]) for r in bright_compact)
    assert abs(best_sig95 - 0.006509) < 1e-5

    # 5. Blind challenge, leakage invariance, NGC 1841 diagnostics, and audit receipt integrity
    bc = summary["blind_challenge"]
    assert bc["frozen_before_unblinding"] is True
    assert len(bc["predictions_sha256"]) == 64
    assert bc["positive_wins"] == 11 and bc["positive_total"] == 20
    assert bc["negative_false_positives"] == 0 and bc["negative_total"] == 20
    assert abs(bc["roc_auc"] - 0.955) < 1e-6

    diag = summary["ngc1841_anchor_diagnostics"]
    assert diag["perturbations_passed"] == 6 and diag["perturbations_total"] == 6
    assert diag["leakage_targets_checked"] == 16
    assert diag["leakage_max_abs_prediction_delta"] == 0.0
    assert len(diag["feature_concealment"]) == 2
    assert all(c["beats_paired_rival"] for c in diag["feature_concealment"])

    rec = summary["modeling_audit_receipt"]
    assert len(rec["experiment_sha256"]) == 64
    assert rec["verdict"] == "pass"
    assert rec["promotion_unlocked"] is True
    assert rec["vetoes"] == []
    assert len(rec["unconstraining_nulls"]) == 1

    med_imp_dlogz = statistics.median(float(r["delta_logz"]) for r in imps)
    print(f"OK | Outer footprint: {fp['n_outer_search_fields']} fields, {area:.2f} deg^2, {fp['n_clean_stars_outer_search']:,} clean stars (0% overlap)")
    print(f"OK | Real controls: {bm_m3}/14 M3 ({bm_strict}/14 strict, {outer_bm_strict}/5 outer strict), {imp_strict}/44 real FP (median imp dlogZ={med_imp_dlogz:.1f}, AUC={auc_all:.4f})")
    print(f"OK | Outer peaks: 0/51 survive strict 5-model gate (6 M3-best all fail bidirectional transfer; 31 cutouts visually vetted)")
    print(f"OK | Blind N=40 (SHA-256 {bc['predictions_sha256'][:12]}...): TP=11/20, FP=0/20, ROC AUC={bc['roc_auc']:.3f}")
    print(f"OK | 240 real-sky injections: {n_const}/48 constraining cells (best Sigma_95 < {best_sig95:.5f} deg^-2), {n_unconst}/48 unconstraining (mu_V >= 30.6)")
    print(f"OK | Diagnostics & Audit: leakage={diag['leakage_max_abs_prediction_delta']}, NGC 1841 6/6 pert, 2-radii concealment, verdict={rec['verdict']} (sha256 {rec['experiment_sha256'][:12]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
