#!/usr/bin/env python3
"""Pure Python 3 standard-library offline verifier for roman-4prog-competing-model-lens-search.

Recomputes and asserts from the local frozen CSV/JSON tables:
  1. 4-program inventory (PID 1018/1054 ineligible; PID 1055 + PID 1084 Tier A/B totals: 84 cells, 0.46224 deg^2, 682 LRGs).
  2. Blind N=32 independent-generator (EPL+shear+2-clump vs 4 hard impostors) ROC-AUC, overall/peak/host-stratified TPR, and 0/16 FPR.
  3. Real-sky calibration (1/4 strict positive recovery incl. POS_1084_J173416, 0/40 real negative FPR, sim-vs-real gap).
  4. Parity-gated virgin census (0/80 fitted, 0/682 screened; P1084_0718 vetoed by opposite_parity=False and concealment collapse).
  5. Bitwise 0.0 leakage sentinel across 10 folds (5 targets) and canonical SHA-256 integrity of modeling_experiment.json.
  6. Exact Poisson 95% CL upper bounds (mu_95 = -ln(0.05) = 2.995732) across footprints and completeness calibrations.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def roc_auc(y_true: list[int], y_score: list[float]) -> float:
    pos = [s for y, s in zip(y_true, y_score) if y == 1]
    neg = [s for y, s in zip(y_true, y_score) if y == 0]
    wins = sum((1.0 if p > n else (0.5 if p == n else 0.0)) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def parse_bool(val: str) -> bool:
    return str(val).strip().lower() == "true"


def main() -> int:
    audit4 = json.loads((HERE / "four_program_audit_summary.json").read_text(encoding="utf-8"))
    val = json.loads((HERE / "validation_and_stress.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    receipt = json.loads((HERE / "modeling_audit_receipt.json").read_text(encoding="utf-8"))

    with (HERE / "blind_challenge_32.csv").open(encoding="utf-8") as f:
        blind_rows = list(csv.DictReader(f))
    with (HERE / "real_sky_124_targets.csv").open(encoding="utf-8") as f:
        real_rows = list(csv.DictReader(f))

    # 1. Verify 4-program inventory and zero prior overlap
    progs = audit4["programs_audited"]
    assert progs["1018"]["viable_for_multiband_strong_lensing"] is False
    assert progs["1018"]["filters"] == ["F146"]
    assert progs["1018"]["l3_multiband_skycells"] == 0

    assert progs["1054"]["viable_for_multiband_strong_lensing"] is False
    assert abs(progs["1054"]["gal_b_med_deg"]) < 1.5

    c1055 = progs["1055"]["searched_skycells"]
    a1055 = progs["1055"]["valid_area_deg2"]
    d1055 = progs["1055"]["deflectors_screened"]
    assert c1055 == 22 and math.isclose(a1055, 0.11949, abs_tol=1e-5) and d1055 == 82
    assert len(progs["1055"]["prior_excluded_skycells_roman_pid1089"]) == 5

    tA = progs["1084"]["tiers_searched"]["1084_TierA_4band"]
    tB = progs["1084"]["tiers_searched"]["1084_TierB_5band"]
    assert tA["searched_skycells"] == 36 and math.isclose(tA["valid_area_deg2"], 0.203788, abs_tol=1e-5) and tA["deflectors_screened"] == 324
    assert tB["searched_skycells"] == 26 and math.isclose(tB["valid_area_deg2"], 0.138958, abs_tol=1e-5) and tB["deflectors_screened"] == 276

    tot = audit4["totals_searched"]
    total_cells = c1055 + tA["searched_skycells"] + tB["searched_skycells"]
    total_area = a1055 + tA["valid_area_deg2"] + tB["valid_area_deg2"]
    total_def = d1055 + tA["deflectors_screened"] + tB["deflectors_screened"]
    assert total_cells == tot["n_skycells_streamed"] == 84
    assert math.isclose(total_area, tot["total_valid_area_deg2"], abs_tol=1e-5)
    assert math.isclose(total_area, 0.462236, abs_tol=1e-5)
    assert total_def == tot["total_deflectors_screened"] == 682

    # 2. Recompute Blind N=32 EPL+shear challenge metrics directly from CSV
    assert len(blind_rows) == 32
    y_true = [1 if parse_bool(r["is_positive"]) else 0 for r in blind_rows]
    y_pred = [1 if parse_bool(r["predicted_positive"]) else 0 for r in blind_rows]
    y_score = [float(r["score"]) for r in blind_rows]

    b_pos = [r for r in blind_rows if parse_bool(r["is_positive"])]
    b_neg = [r for r in blind_rows if not parse_bool(r["is_positive"])]
    assert len(b_pos) == 16 and len(b_neg) == 16

    auc = roc_auc(y_true, y_score)
    assert math.isclose(auc, 0.80859375, abs_tol=1e-9)

    tp_all = sum(1 for r in b_pos if parse_bool(r["predicted_positive"]))
    fp_all = sum(1 for r in b_neg if parse_bool(r["predicted_positive"]))
    tpr_all = tp_all / len(b_pos)
    fpr_all = fp_all / len(b_neg)
    assert tp_all == 8 and math.isclose(tpr_all, 0.5, abs_tol=1e-9)
    assert fp_all == 0 and fpr_all == 0.0

    b_peak = [r for r in b_pos if r["theta_E_bin"] == "0.95-1.35"]
    tp_peak = sum(1 for r in b_peak if parse_bool(r["predicted_positive"]))
    tpr_peak = tp_peak / len(b_peak)
    assert len(b_peak) == 6 and tp_peak == 4 and math.isclose(tpr_peak, 4.0 / 6.0, abs_tol=1e-9)

    b_emp = [r for r in b_pos if r["host_env"] == "empty_sky"]
    b_realh = [r for r in b_pos if r["host_env"] == "real_quiet_host"]
    tpr_emp = sum(1 for r in b_emp if parse_bool(r["predicted_positive"])) / len(b_emp)
    tpr_realh = sum(1 for r in b_realh if parse_bool(r["predicted_positive"])) / len(b_realh)
    assert len(b_emp) == 8 and math.isclose(tpr_emp, 0.75, abs_tol=1e-9)
    assert len(b_realh) == 8 and math.isclose(tpr_realh, 0.25, abs_tol=1e-9)

    # 3. Real-sky controls & virgin census directly from CSV
    assert len(real_rows) == 124
    r_pos = [r for r in real_rows if r["role"].startswith("pos_control")]
    r_neg = [r for r in real_rows if r["role"].startswith("neg_control")]
    r_vir = [r for r in real_rows if r["role"] == "science_deflector"]
    assert len(r_pos) == 4 and len(r_neg) == 40 and len(r_vir) == 80

    real_pos_hits = [r["tid"] for r in r_pos if parse_bool(r["pass1_predicted_positive"])]
    real_tpr = len(real_pos_hits) / len(r_pos)
    assert real_pos_hits == ["POS_1084_J173416"]
    assert math.isclose(real_tpr, 0.25, abs_tol=1e-9)

    real_neg_fp = [r["tid"] for r in r_neg if parse_bool(r["pass1_predicted_positive"]) or float(r["bidir_beats_all_min"]) > 0.0]
    assert len(real_neg_fp) == 0

    rg04 = next(r for r in r_neg if r["tid"] == "NEG_1084_RG04")
    assert float(rg04["bidir_min_vs_m1"]) < -70.0

    # Sim-vs-real gap
    overall_gap = tpr_all - real_tpr
    real_host_gap = tpr_realh - real_tpr
    assert math.isclose(overall_gap, 0.25, abs_tol=1e-9)
    assert math.isclose(real_host_gap, 0.0, abs_tol=1e-9)

    # Virgin parity-gated census & explicit P1084_0718 verification
    raw_exceed = [r for r in r_vir if float(r["bidir_beats_all_min"]) > 0.0]
    assert [r["tid"] for r in raw_exceed] == ["P1084_0718"]
    p0718 = raw_exceed[0]
    assert parse_bool(p0718["opposite_parity"]) is False
    assert p0718["verdict"] == "vetoed_barred_spiral_parity_and_visual"

    conc_0718 = val["counter_image_concealment_2radius"]["P1084_0718"]
    c075 = next(x for x in conc_0718 if math.isclose(x["mask_radius_arcsec"], 0.75, abs_tol=1e-6))
    assert c075["dchi2_eff_m3_vs_m1"] < -10000.0 and c075["beats_paired_rival"] is False

    parity_gated_vir = [
        r for r in r_vir
        if float(r["bidir_beats_all_min"]) > 0.0 and parse_bool(r["opposite_parity"])
    ]
    assert len(parity_gated_vir) == 0

    # 4. Leakage sentinel bitwise 0.0 & SHA-256 modeling_experiment integrity
    leak = val["leakage_sentinel_5targets"]
    assert leak["n_targets"] == 5 and leak["folds_checked"] == 10
    assert leak["max_abs_param_diff_all"] == 0.0 and leak["all_bitwise_zero"] is True
    for item in leak["per_target"]:
        assert item["max_param_diff_corrupt_red"] == 0.0
        assert item["max_param_diff_corrupt_blue"] == 0.0
        assert item["passed"] is True

    recorded_sha = exp["experiment_sha256"]
    core_exp = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    recomputed_sha = canonical_sha256(core_exp)
    assert recomputed_sha == recorded_sha
    assert receipt["source"]["experiment_sha256"] == recorded_sha
    assert receipt["checks"]["leakage_check"]["max_abs_prediction_delta"] == 0.0
    assert receipt["run"]["verdict"] == "vetoed"

    # 5. Recompute exact Poisson 95% CL upper bounds (N = 0)
    mu95 = -math.log(0.05)  # 2.995732273553991
    ul_peak_deg2 = mu95 / (total_area * tpr_peak)
    ul_epl_deg2 = mu95 / (total_area * tpr_all)
    ul_real_deg2 = mu95 / (total_area * real_tpr)

    ul_peak_pct = 100.0 * mu95 / (total_def * tpr_peak)
    ul_epl_pct = 100.0 * mu95 / (total_def * tpr_all)
    ul_real_pct = 100.0 * mu95 / (total_def * real_tpr)

    assert math.isclose(round(ul_peak_deg2, 2), 9.72, abs_tol=0.01)
    assert math.isclose(round(ul_epl_deg2, 2), 12.96, abs_tol=0.01)
    assert math.isclose(round(ul_real_deg2, 2), 25.92, abs_tol=0.01)
    assert math.isclose(round(ul_peak_pct, 3), 0.659, abs_tol=0.002)
    assert math.isclose(round(ul_epl_pct, 3), 0.879, abs_tol=0.002)
    assert math.isclose(round(ul_real_pct, 3), 1.757, abs_tol=0.002)

    print("VERIFIED: roman-4prog-competing-model-lens-search")
    print(f"  4-Program Footprint: PID 1018 (F146-only, ineligible), PID 1054 (|b|<1.5 deg, ineligible)")
    print(f"  Searched Footprint : {total_cells} skycells (1084 TierA=36, 1084 TierB=26, 1055=22), {total_area:.6f} deg^2, {total_def} LRGs")
    print(f"  Blind N=32 EPL     : ROC-AUC={auc:.4f}, TPR={tp_all}/{len(b_pos)} ({tpr_all*100:.1f}%), Peak 0.95-1.35\"={tp_peak}/{len(b_peak)} ({tpr_peak*100:.1f}%), Empty={tpr_emp*100:.1f}% vs RealHost={tpr_realh*100:.1f}%, FPR={fp_all}/{len(b_neg)} (0.0%)")
    print(f"  Real Controls      : Pos={len(real_pos_hits)}/{len(r_pos)} ({real_tpr*100:.1f}%, incl. POS_1084_J173416), Neg FPR={len(real_neg_fp)}/{len(r_neg)} (0.0%)")
    print(f"  Sim-vs-Real Gap    : +{overall_gap*100:.1f} pp overall, {real_host_gap*100:.1f} pp on real quiet hosts")
    print(f"  Virgin Census      : 0/80 fitted (0/{total_def} screened); P1084_0718 vetoed (opposite_parity=False, 0.75\" conceal={c075['dchi2_eff_m3_vs_m1']:.1f})")
    print(f"  Leakage & Integrity: bitwise 0.0 across 10 folds (5 targets); experiment_sha256={recorded_sha[:16]}... OK")
    print(f"  95% CL Upper Bounds: Peak < {ul_peak_deg2:.2f} deg^-2 (< {ul_peak_pct:.3f}%/LRG) | EPL < {ul_epl_deg2:.2f} deg^-2 (< {ul_epl_pct:.3f}%/LRG) | Real-Host < {ul_real_deg2:.2f} deg^-2 (< {ul_real_pct:.3f}%/LRG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
