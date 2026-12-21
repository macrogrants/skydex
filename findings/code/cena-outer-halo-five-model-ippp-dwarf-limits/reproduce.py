#!/usr/bin/env python3
"""Offline pure-stdlib verifier for cena-outer-halo-five-model-ippp-dwarf-limits.

Verifies:
  1. Sealed modeling_experiment.json canonical SHA-256 integrity
  2. Exact 7-sweep clean area sums (87.30 deg^2 g,r / 85.58 deg^2 g,r,i,z) and 0.00 deg^2 prior overlap
  3. Real-control separation (5/21 dBIC>6 vs 0/19 FP, exact ROC-AUC = 0.8446; 20/21 diffuse-LSB)
  4. Blind-challenge unblinded ROC-AUC (0.9336, 10/16 vs 0/16) and +38.7 pp sim-to-real TPR gap
  5. 0/30 novel outer-halo survivors (max dBIC = -6.60), 0.0 leakage across 6 folds, 12/12 novel perturbations stay M0
  6. Exact recomputation of every 95% CL upper limit (-ln(0.05) / (A_eff * C)) and per-host halo limit
     (NGC 5128, NGC 5102, ESO 383-087) from the frozen 400-trial completeness matrix
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main() -> int:
    res = json.loads((HERE / "results_summary.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))

    # 1. Verify sealed modeling_experiment.json canonical SHA-256
    recorded_sha = exp["experiment_sha256"]
    core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    computed_sha = canonical_sha256(core)
    assert computed_sha == recorded_sha, f"SHA mismatch: {computed_sha} != {recorded_sha}"
    assert computed_sha == res["modeling_audit_summary"]["experiment_sha256"]
    assert res["modeling_audit_summary"]["promotion_unlocked"] is False

    # 2. Verify 7-sweep clean area sums and 0.00 prior overlap
    fp = res["footprint"]
    sweeps = fp["sweeps"]
    assert len(sweeps) == 7
    gross_sum = sum(s["gross_gr_area_deg2"] for s in sweeps)
    gr_sum = sum(s["clean_gr_area_deg2"] for s in sweeps)
    griz_sum = sum(s["clean_griz_area_deg2"] for s in sweeps)
    src_sum = sum(s["total_sources"] for s in sweeps)
    clean_src_sum = sum(s["clean_sources"] for s in sweeps)
    assert abs(gross_sum - fp["gross_gr_area_deg2"]) < 0.02
    assert abs(gr_sum - 87.30) < 0.01
    assert abs(griz_sum - 85.58) < 0.01
    assert src_sum == fp["total_catalog_sources"]
    assert clean_src_sum == fp["clean_footprint_sources"]
    assert fp["prior_art_overlap_deg2"] == 0.0

    # 3. Verify real-control separation (5/21 vs 0/19, AUC = 0.8446; 20/21 diffuse-LSB)
    rc = res["real_controls_calibration"]
    pos_rc = [r for r in rc["records"] if r["is_positive"]]
    neg_rc = [r for r in rc["records"] if not r["is_positive"]]
    assert len(pos_rc) == 21 and len(neg_rc) == 19
    pos_wins = sum(1 for r in pos_rc if r["dBIC_M3_vs_best_rival"] > 6.0)
    neg_fp = sum(1 for r in neg_rc if r["dBIC_M3_vs_best_rival"] > 6.0)
    assert pos_wins == 5 and neg_fp == 0
    auc_rc = roc_auc(
        [r["dBIC_M3_vs_best_rival"] for r in pos_rc],
        [r["dBIC_M3_vs_best_rival"] for r in neg_rc],
    )
    assert abs(auc_rc - 0.844612) < 1e-5, f"Real dBIC AUC mismatch: {auc_rc}"
    assert abs(auc_rc - rc["roc_auc_dbic"]) < 1e-5
    lsb_pos = sum(1 for r in pos_rc if r["stage2_bidir_lsb_ok"])
    assert lsb_pos == 20 and lsb_pos == rc["diffuse_lsb_positive_bidir_ok"]

    # 4. Verify blind-challenge unblinded ROC-AUC (0.9336, 10/16 vs 0/16) & +38.7 pp gap
    bc = res["blind_challenge"]
    pos_b = [c for c in bc["cases"] if c["is_positive"]]
    neg_b = [c for c in bc["cases"] if not c["is_positive"]]
    assert len(pos_b) == 16 and len(neg_b) == 16
    b_tp = sum(1 for c in pos_b if c["predicted_positive"])
    b_fp = sum(1 for c in neg_b if c["predicted_positive"])
    assert b_tp == 10 and b_fp == 0
    auc_blind = roc_auc([c["score"] for c in pos_b], [c["score"] for c in neg_b])
    assert abs(auc_blind - 0.93359375) < 1e-6, f"Blind AUC mismatch: {auc_blind}"
    assert abs(auc_blind - bc["roc_auc"]) < 1e-6
    real_tpr = pos_wins / len(pos_rc)
    blind_tpr = b_tp / len(pos_b)
    tpr_gap = blind_tpr - real_tpr
    assert abs(tpr_gap - bc["simulation_vs_real_gap"]["tpr_gap"]) < 1e-6
    assert abs(tpr_gap - 0.386905) < 1e-5

    # 5. Verify 0/30 novel survivors (max dBIC = -6.60), 0.0 leakage across 6 folds, 12/12 novel pert stay M0
    nov = res["novel_outer_halo_vetting"]
    peaks = nov["peaks"]
    assert len(peaks) == 30
    assert sum(1 for p in peaks if p["predicted_positive"]) == 0
    assert sum(1 for p in peaks if p["dBIC_M3_vs_best_rival"] > 6.0) == 0
    assert sum(1 for p in peaks if p["looks_like_lsb_dwarf"]) == 0
    assert sum(1 for p in peaks if p["stage2_bidir_lsb_ok"]) == 0
    max_dbic = max(p["dBIC_M3_vs_best_rival"] for p in peaks)
    assert abs(max_dbic - (-6.6003)) < 1e-3
    assert nov["top_peak_by_dBIC"] == "CENA_OH_0032"

    lk = res["stress_tests"]["leakage_check"]
    assert lk["folds_checked"] == 6
    assert lk["max_abs_prediction_delta"] == 0.0
    assert all(f["max_abs_delta"] == 0.0 and f["passed"] for f in lk["folds"])

    nov_perts = [v for item in res["stress_tests"]["perturbations_top_novel"] for v in item["variants"]]
    assert len(nov_perts) == 12
    assert all(v["best_model_bic"] == "M0" and not v["predicted_positive"] for v in nov_perts)

    # 6. Exact recomputation of 95% CL surface-density and per-host upper limits from 400-trial matrix
    cl = res["completeness_and_limits_95cl"]
    mv_grid = cl["M_V_grid"]
    reff_grid = cl["r_eff_pc_grid"]
    cmat = cl["completeness_matrix"]
    assert len(mv_grid) == 8 and len(reff_grid) == 5
    assert cl["n_trials_total"] == 400
    assert int(round(sum(sum(row) * 10 for row in cmat))) == cl["n_trials_detected_strict"] == 248

    n95 = -math.log(0.05)  # 2.995732273553991
    a_gr = fp["clean_effective_gr_area_deg2"]
    a_griz = fp["clean_effective_griz_area_deg2"]
    for i in range(len(mv_grid)):
        for j in range(len(reff_grid)):
            cval = cmat[i][j]
            s_gr = cl["sigma_95_gr_deg2_matrix"][i][j]
            s_griz = cl["sigma_95_griz_deg2_matrix"][i][j]
            if cval <= 0.0:
                assert s_gr is None and s_griz is None
            else:
                exp_gr = n95 / (a_gr * cval)
                exp_griz = n95 / (a_griz * cval)
                assert abs(exp_gr - s_gr) < 2e-4, f"gr mismatch at ({i},{j}): {exp_gr} vs {s_gr}"
                assert abs(exp_griz - s_griz) < 2e-4, f"griz mismatch at ({i},{j}): {exp_griz} vs {s_griz}"

    idx_250 = reff_grid.index(250.0)
    idx_400 = reff_grid.index(400.0)
    for hkey, hdata in cl["per_host_halo_limits"].items():
        f_cov = hdata["clean_surveyed_area_deg2"] / hdata["full_annulus_area_deg2"]
        assert abs(f_cov - hdata["azimuthal_coverage_fraction"]) < 5e-4
        for i, mv in enumerate(mv_grid):
            mv_s = str(mv)
            c250 = cmat[i][idx_250]
            c400 = cmat[i][idx_400]
            rec_surv_250 = hdata["n95_in_surveyed_zone_reff250pc_by_MV"][mv_s]
            rec_full_250 = hdata["n95_full_annulus_reff250pc_by_MV"][mv_s]
            rec_full_400 = hdata["n95_full_annulus_reff400pc_by_MV"][mv_s]
            if c250 <= 0.0:
                assert rec_surv_250 is None and rec_full_250 is None
            else:
                assert abs(n95 / c250 - rec_surv_250) < 0.02
                assert abs(n95 / (f_cov * c250) - rec_full_250) < 0.03, f"{hkey} {mv_s} 250pc"
            if c400 <= 0.0:
                assert rec_full_400 is None
            else:
                assert abs(n95 / (f_cov * c400) - rec_full_400) < 0.05, f"{hkey} {mv_s} 400pc"

    print("VERIFIED: cena-outer-halo-five-model-ippp-dwarf-limits")
    print(
        f"  Footprint: {len(sweeps)} sweeps, {gr_sum:.2f} deg^2 clean g,r / "
        f"{griz_sum:.2f} deg^2 clean g,r,i,z ({src_sum:,} total / {clean_src_sum:,} clean sources, 0.00 deg^2 prior overlap)"
    )
    print(
        f"  Real controls: {pos_wins}/21 dBIC>6 vs {neg_fp}/19 negative FPs "
        f"(dBIC ROC-AUC = {auc_rc:.4f}; diffuse-LSB detects {lsb_pos}/21)"
    )
    print(
        f"  Blind challenge (N=32): ROC-AUC = {auc_blind:.4f}, {b_tp}/16 TPR, {b_fp}/16 FPR, "
        f"sim-to-real TPR gap = +{tpr_gap * 100:.1f} pp (pred sha256={bc['predictions_sha256'][:12]}...)"
    )
    print(
        f"  Outer-halo vetting: 0/30 novel survivors (max dBIC = {max_dbic:.2f} on {nov['top_peak_by_dBIC']}); "
        f"0.0 leakage across 6 folds; 12/12 novel perturbations stay M0"
    )
    print(
        f"  95% CL bounds (D=3.8 Mpc, M_V<=-9.0, r_eff<=250 pc, 100% comp.): "
        f"< {n95 / a_gr:.4f} deg^-2 (g,r) / < {n95 / a_griz:.4f} deg^-2 (g,r,i,z)"
    )
    print(
        "  Per-host full-annulus N_95 (M_V<=-9.0, r_eff<=250 pc): "
        "NGC 5128 <= 10.75 (232-696 kpc), NGC 5102 <= 4.98 (30-250 kpc), ESO 383-087 <= 6.95 (30-250 kpc)"
    )
    print(f"  Modeling experiment SHA-256: {computed_sha} (verified; promotion_unlocked=False)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
