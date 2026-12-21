#!/usr/bin/env python3
"""Pure Python 3 standard-library offline verifier for roman-nep-3prog-competing-model-lens-search."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def roc_auc(y_true, y_score):
    pos = [s for y, s in zip(y_true, y_score) if y == 1]
    neg = [s for y, s in zip(y_true, y_score) if y == 0]
    wins = sum((1.0 if p > n else (0.5 if p == n else 0.0)) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def main():
    val = json.loads((HERE / "validation_and_stress.json").read_text(encoding="utf-8"))
    with (HERE / "blinded_epl_challenge_28.csv").open(encoding="utf-8") as f:
        blind_rows = list(csv.DictReader(f))
    with (HERE / "real_sky_63_targets.csv").open(encoding="utf-8") as f:
        real_rows = list(csv.DictReader(f))

    # 1. Verify blinded independent-generator EPL challenge metrics
    assert len(blind_rows) == 28, f"Expected 28 blind rows, got {len(blind_rows)}"
    y_true = [int(r["is_lens"]) for r in blind_rows]
    y_bidir = [float(r["bidir_min_vs_h3"]) for r in blind_rows]
    auc = roc_auc(y_true, y_bidir)
    lenses_pass = sum(1 for r in blind_rows if int(r["is_lens"]) == 1 and int(r["passed_gate"]) == 1)
    lenses_tot = sum(1 for r in blind_rows if int(r["is_lens"]) == 1)
    imps_fp = sum(1 for r in blind_rows if int(r["is_lens"]) == 0 and int(r["passed_gate"]) == 1)
    imps_tot = sum(1 for r in blind_rows if int(r["is_lens"]) == 0)
    assert abs(auc - val["blinded_challenge"]["roc_auc_bidir_h2_vs_h3"]) < 1e-3
    assert lenses_pass == 4 and lenses_tot == 14
    assert imps_fp == 0 and imps_tot == 14

    # 2. Verify real-sky controls & virgin LRG rejection breakdown
    pos = [r for r in real_rows if r["role"].startswith("pos_control")]
    neg = [r for r in real_rows if r["role"] == "neg_control"]
    virg = [r for r in real_rows if r["role"] == "virgin_lrg"]
    assert len(pos) == 4 and len(neg) == 23 and len(virg) == 36
    neg_fp = sum(1 for r in neg if float(r["bidir_min_h2_signal"]) >= 15.0 and float(r["bidir_min_vs_h3"]) >= 2.0)
    assert neg_fp == 0, f"Expected 0 real negative-control FPs, got {neg_fp}"
    n_h3 = sum(1 for r in virg if r["verdict"] == "rejected_H3_ring_spiral")
    n_h4 = sum(1 for r in virg if r["verdict"] == "rejected_H4_unrelated_pair")
    n_vis = sum(1 for r in virg if r["verdict"] == "rejected_visual_red_pair")
    assert n_h3 + n_h4 + n_vis == len(virg)

    # 3. Verify bitwise 0.0 corrupt-hidden-data leakage sentinel
    leaks = val["leakage_sentinel"]
    assert len(leaks) >= 5
    for lk in leaks:
        assert lk["max_param_diff_corrupt_red"] == 0.0 and lk["max_param_diff_corrupt_blue"] == 0.0 and lk["passed"]

    # 4. Verify calibrated 95% CL upper limits (Poisson N=0 -> -ln(0.05) = 2.995732)
    n95 = -math.log(0.05)
    area = val["survey"]["valid_3program_area_deg2"]
    n_def = val["survey"]["n_red_deflectors_screened"]
    ul_all = n95 / (area * (lenses_pass / lenses_tot))
    ul_pk = n95 / (area * 0.40)
    assert abs(ul_all - val["upper_limits_95cl"]["upper_limit_overall_deg2"]) < 0.2
    assert abs(ul_pk - val["upper_limits_95cl"]["upper_limit_peak_095_135_deg2"]) < 0.2

    print("VERIFIED ALL METRICS OFFLINE:")
    print(f"  Survey: {val['survey']['n_skycells']} full-fill 3-program skycells, valid_area={area:.4f} deg^2, {n_def} red deflectors screened")
    print(f"  Blinded N=28 EPL Challenge: ROC-AUC={auc:.4f}, TPR={lenses_pass}/{lenses_tot} ({100*lenses_pass/lenses_tot:.1f}%), FPR={imps_fp}/{imps_tot} (0.0%)")
    print(f"  Real-Sky Controls: {len(pos)} published benchmarks/in-field controls, {neg_fp}/{len(neg)} (0.0%) real disk/ring negative-control FPs")
    print(f"  Virgin LRGs ({len(virg)} top screened): {n_h3} rejected by H3, {n_h4} rejected by H4, {n_vis} visual red pair -> 0 strict lenses")
    print(f"  Leakage Sentinel: {len(leaks)}/{len(leaks)} targets bitwise max_param_diff = 0.0")
    print(f"  95% CL Upper Bounds: < {ul_all:.1f} deg^-2 (0.55-1.85 arcsec), < {ul_pk:.1f} deg^-2 (0.95-1.35 arcsec)")


if __name__ == "__main__":
    main()
