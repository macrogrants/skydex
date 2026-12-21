#!/usr/bin/env python3
"""Offline pure-stdlib verification script for the Gaia DR4 bright GC & Sgr A* escaper census null result.

Reads frozen derived tables in this directory, recomputes every headline metric
(selection funnel, geometric chance-flyby ratios, 95% CL Poisson upper limits,
40-finalist forensic checks, blind synthetic N=40 ROC/5-class matrix, real-sky
N=29 control ROC & sim-vs-real gap, bidirectional transfer, leakage invariance,
and canonical SHA-256 commitment of the sealed modeling experiment), and asserts
full table-to-claim consistency.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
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


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def main() -> int:
    census = json.loads((HERE / "census_summary.json").read_text(encoding="utf-8"))
    ctrl = json.loads((HERE / "controls_and_blind_summary.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    receipt = json.loads((HERE / "modeling_audit_receipt.json").read_text(encoding="utf-8"))

    with (HERE / "finalists_summary.csv").open("r", encoding="utf-8", newline="") as fh:
        finalists = list(csv.DictReader(fh))

    # 1. Whole-sky census funnel & target systems
    funnel = census["selection_funnel"]
    targets = census["target_systems"]
    assert funnel["gaia_dr4_rvs_scanned"] == 84325724
    assert funnel["clean_search_sample"] == 2207909
    assert targets["gc_complete_6d"] == 165
    assert targets["gc_priority_top45"] == 45

    # 2. Geometric chance-flyby background proof
    bg = census["empirical_background"]
    r_gc_azim = bg["top45_gc_real_past"] / bg["top45_gc_azim_pm30_avg"]
    r_gc_fut = bg["top45_gc_real_past"] / bg["top45_gc_real_future"]
    r_sgra_fut = bg["sgra_past_vej500_d150"] / bg["sgra_future_vej500_d150"]
    r_n6388_fut = bg["ngc6388_real_past"] / bg["ngc6388_real_future"]
    r_n6388_azim = bg["ngc6388_real_past"] / bg["ngc6388_azim_pm30_avg"]
    assert abs(r_gc_azim - bg["top45_gc_past_to_azim_ratio"]) < 1e-3
    assert abs(r_gc_fut - bg["top45_gc_past_to_future_ratio"]) < 1e-3
    assert abs(r_sgra_fut - bg["sgra_past_to_future_ratio"]) < 1e-3
    assert abs(r_n6388_fut - bg["ngc6388_past_to_future_ratio"]) < 1e-3
    assert abs(r_n6388_azim - bg["ngc6388_past_to_azim_ratio"]) < 1e-3

    # 3. Spectroscopic vetting & 40-finalist forensic checks
    spec = census["spectroscopy_and_vetting"]
    assert spec["apogee_dr17_clean"] == 104
    assert spec["galah_dr4_clean"] == 72
    assert spec["cross_gc_bound_member_impostors_filtered"] == 40
    assert spec["top10_faint_bulge_sgra_rvs_artifacts_high_outp"] == 10
    assert len(finalists) == 40

    n_epoch_rv = sum(1 for r in finalists if int(r["epoch_n_valid"]) > 0)
    assert n_epoch_rv == 36, f"Expected 36/40 raw epoch RV series, got {n_epoch_rv}"

    confirmed = [r for r in finalists if r["final_verdict"].startswith("CONFIRM")]
    weak_leads = [r for r in finalists if r["final_verdict"].startswith("OPEN_LEAD")]
    assert len(confirmed) == 0, "Expected 0 confirmed discoveries"
    assert len(weak_leads) == 1 and weak_leads[0]["source_id"] == "1160377499113263360"

    by_sid = {r["source_id"]: r for r in finalists}
    for sid in ("4043921067455961984", "6030509880377640192"):
        assert float(by_sid[sid]["f_unbound_pw22"]) <= 0.007
    for sid in ("5913377738409430656", "6695764026309243392"):
        assert float(by_sid[sid]["p_esc_raw_plx"]) < 0.5
        assert float(by_sid[sid]["al_fe"]) < 0.30
    assert float(by_sid["1160377499113263360"]["al_fe"]) < 0.20

    # 4. Blind synthetic challenge (N=40) recomputation
    b_items = ctrl["blind_challenge"]["items"]
    assert len(b_items) == 40
    b_tp = sum(1 for x in b_items if x["true_positive"] and x["predicted_positive"])
    b_fn = sum(1 for x in b_items if x["true_positive"] and not x["predicted_positive"])
    b_fp = sum(1 for x in b_items if not x["true_positive"] and x["predicted_positive"])
    b_tn = sum(1 for x in b_items if not x["true_positive"] and not x["predicted_positive"])
    b_auc = compute_roc_auc(
        [x["score"] for x in b_items if x["true_positive"]],
        [x["score"] for x in b_items if not x["true_positive"]],
    )
    assert (b_tp, b_fn, b_fp, b_tn) == (17, 3, 0, 20)
    assert abs(b_auc - 0.995) < 1e-6

    cm5 = ctrl["blind_challenge"]["confusion_matrix_5class"]
    diag5 = sum(cm5[k][k] for k in cm5)
    tot5 = sum(sum(row.values()) for row in cm5.values())
    assert diag5 == 36 and tot5 == 40

    # 5. Real-sky controls (N=29) recomputation & sim_vs_real_gap
    r_items = ctrl["real_controls"]["items"]
    assert len(r_items) == 29
    r_tp = sum(1 for x in r_items if x["is_positive"] and x["predicted_positive"])
    r_p = sum(1 for x in r_items if x["is_positive"])
    r_fp = sum(1 for x in r_items if not x["is_positive"] and x["predicted_positive"])
    r_n = sum(1 for x in r_items if not x["is_positive"])
    r_auc = compute_roc_auc(
        [x["score"] for x in r_items if x["is_positive"]],
        [x["score"] for x in r_items if not x["is_positive"]],
    )
    assert (r_tp, r_p, r_fp, r_n) == (5, 13, 4, 16)
    assert abs(r_auc - 0.6106) < 5e-4

    r_by_id = {x["control_id"]: x for x in r_items}
    assert r_by_id["POS_S5_HVS1"]["score"] == 1.0
    assert abs(r_by_id["POS_J0731_M15"]["score"] - 0.974397) < 1e-4
    assert r_by_id["POS_J0731_M15"]["best_gc_joint"] == "NGC_7078"

    tpr_gap = (b_tp / (b_tp + b_fn)) - (r_tp / r_p)
    fpr_gap = (r_fp / r_n) - (b_fp / (b_fp + b_tn))
    assert abs(tpr_gap - ctrl["sim_vs_real_gap"]["tpr_gap"]) < 1e-5
    assert abs(fpr_gap - ctrl["sim_vs_real_gap"]["fpr_gap"]) < 1e-5

    # 6. 95% CL Poisson upper limits
    ul = census["verdict_and_upper_limits"]
    assert ul["confirmed_new_discoveries"] == 0
    assert ul["prior_art_overlap_count"] == 0
    n95_raw = -math.log(0.05)
    n95_blind = n95_raw / (b_tp / (b_tp + b_fn))
    n95_recent = n95_raw / (4.0 / 6.0)
    assert abs(n95_raw - ul["poisson_n95_raw"]) < 1e-3
    assert abs(n95_blind - ul["n95_blind_85pct_eff"]) < 0.01
    assert abs(n95_recent - ul["n95_recent_real_66p7pct_eff"]) < 0.01

    # 7. Bidirectional transfer, leakage invariance, and sealed experiment integrity
    bt = exp["bidirectional_transfer"]
    fwd_margin = bt["forward"]["hypothesis_score"] - max(bt["forward"]["rivals"].values())
    rev_margin = bt["reverse"]["hypothesis_score"] - max(bt["reverse"]["rivals"].values())
    assert fwd_margin > 0.68 and rev_margin > 2.24
    assert float(exp["leakage_check"]["max_abs_prediction_delta"]) == 0.0

    recorded_sha = exp["experiment_sha256"]
    computed_sha = canonical_sha256({k: v for k, v in exp.items() if k != "experiment_sha256"})
    assert computed_sha == recorded_sha, "Sealed modeling_experiment.json hash mismatch"
    assert receipt["source"]["experiment_sha256"] == recorded_sha
    assert receipt["run"]["verdict"] == "vetoed"

    print("=== Gaia DR4 Bright GC & Sgr A* Escaper Census — Offline Verification ===")
    print(f"Census funnel:      {funnel['gaia_dr4_rvs_scanned']:,} RVS -> {funnel['clean_search_sample']:,} clean stars across {targets['gc_complete_6d']} 6D GCs + Sgr A*")
    print(f"Chance-flyby null:  Top-45 GC past/azim = {r_gc_azim:.4f} ({bg['top45_gc_real_past']:,} vs {bg['top45_gc_azim_pm30_avg']:,.1f}); past/future = {r_gc_fut:.4f} ({bg['top45_gc_real_future']:,})")
    print(f"                    Sgr A* past/future  = {r_sgra_fut:.4f} ({bg['sgra_past_vej500_d150']:,} vs {bg['sgra_future_vej500_d150']:,}); NGC 6388 = {r_n6388_fut:.3f}x future / {r_n6388_azim:.3f}x azim")
    print(f"Spectroscopy:       {spec['apogee_dr17_clean']} clean APOGEE DR17 + {spec['galah_dr4_clean']} clean GALAH DR4 + {n_epoch_rv}/40 Gaia DR4 epoch RVs; {spec['cross_gc_bound_member_impostors_filtered']} cross-GC impostors & 10/10 bulge RVS artifacts vetoed")
    print(f"Blind challenge:    {b_tp}/20 TP, {b_fp}/20 FP, ROC AUC = {b_auc:.3f}, 5-class = {diag5}/{tot5} ({100*diag5/tot5:.1f}%)")
    print(f"Real-sky controls:  {r_tp}/{r_p} TP ({100*r_tp/r_p:.1f}%), {r_fp}/{r_n} FP ({100*r_fp/r_n:.1f}%), ROC AUC = {r_auc:.4f} (S5-HVS1 P=1.000, J0731/M15 P=0.974)")
    print(f"Sim-vs-real gap:    dTPR = +{tpr_gap:.4f}, dFPR = +{fpr_gap:.4f}")
    print(f"Bidirectional dL:   Orbit->Chem = +{fwd_margin:.3f}, Chem->Orbit = +{rev_margin:.3f} | Leakage = {exp['leakage_check']['max_abs_prediction_delta']}")
    print(f"95% CL limits:      0 confirmed discoveries -> N95 < {n95_raw:.2f} (raw), < {n95_blind:.2f} (85% blind), < {n95_recent:.2f} (66.7% recent real); 0 prior-art overlap")
    print("ALL TABLE-TO-CLAIM ASSERTIONS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
