#!/usr/bin/env python3
"""Pure-stdlib offline verifier for WDJ122822.88-024737.07 (DESI DR1 x Gaia DR4 DAZ).

Runs completely offline with Python 3 standard library only (zero external packages).
Verifies:
  1. Canonical SHA-256 integrity of modeling_experiment.json and blind_predictions_frozen.json.
  2. Pixel-level recomputation of all 10 zero-refit bidirectional transfer scores (M_A <-> M_B
     across 5 competing physical models) directly from wdj122822_transfer_windows.csv.
  3. Direct Ca II K (3934.8 A) and Ca II H (3969.6 A) absorption EW & chi2 improvement from
     native DESI DR1 pixels in wdj122822_full_windows.csv.
  4. Table-to-model consistency for all 3 vetted WDs in candidates_summary.csv.
  5. Real-control calibration (N=82 DESI DR1 WDs: TPR, FPR, exact Mann-Whitney ROC AUC) and
     blind synthetic challenge (N=50: TPR, FPR, ROC AUC, simulation-to-real calibration gap).
  6. Leakage sentinel (0.0), dual-mask Ca II H concealment, and 7-perturbation stress suite.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    total = len(pos_scores) * len(neg_scores)
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / max(total, 1)


def main() -> int:
    # 1. Load & verify sealed modeling_experiment.json + blind_predictions_frozen.json
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    exp_core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    calc_exp_sha = canonical_sha256(exp_core)
    assert calc_exp_sha == exp["experiment_sha256"], (
        f"experiment_sha256 mismatch: {calc_exp_sha} != {exp['experiment_sha256']}"
    )

    bpred = json.loads((HERE / "blind_predictions_frozen.json").read_text(encoding="utf-8"))
    bpred_core = {k: v for k, v in bpred.items() if k != "predictions_sha256"}
    calc_bpred_sha = canonical_sha256(bpred_core)
    unblind = json.loads((HERE / "audit_unblind_receipt.json").read_text(encoding="utf-8"))
    assert calc_bpred_sha == bpred["predictions_sha256"] == exp["blind_challenge"]["predictions_sha256"] == unblind["predictions_sha256"], (
        f"blind predictions_sha256 mismatch: {calc_bpred_sha}"
    )
    print(f"[OK] Sealed modeling_experiment.json SHA-256 verified ({calc_exp_sha[:16]}...)")
    print(f"[OK] Frozen blind_predictions_frozen.json SHA-256 verified ({calc_bpred_sha[:16]}...)")

    # 2. Pixel-level zero-refit bidirectional transfer verification (M_A <-> M_B)
    split_rows: dict[str, list[dict]] = {"M_A": [], "M_B": []}
    with open(HERE / "wdj122822_transfer_windows.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            split_rows[row["split"]].append(row)

    assert len(split_rows["M_A"]) > 100 and len(split_rows["M_B"]) > 100
    models = ("polluted_wd", "pure_wd", "narrow_ism", "wd_mdwarf", "spline_null")
    for split_name, fold_key in [("M_B", "forward"), ("M_A", "reverse")]:
        rows = split_rows[split_name]
        exp_fold = exp["bidirectional_transfer"][fold_key]
        scores = {}
        for m in models:
            chi2 = 0.0
            for r in rows:
                fl = float(r["flux_norm"])
                iv = float(r["ivar_cal"])
                pr = float(r[f"pred_{m}"])
                chi2 += ((fl - pr) ** 2) * iv
            scores[m] = chi2 / len(rows)
        assert abs(scores["polluted_wd"] - exp_fold["hypothesis_score"]) < 5e-4, (
            f"{fold_key} polluted_wd mismatch: {scores['polluted_wd']} vs {exp_fold['hypothesis_score']}"
        )
        for riv in ("pure_wd", "narrow_ism", "wd_mdwarf", "spline_null"):
            assert abs(scores[riv] - exp_fold["rivals"][riv]) < 5e-4, (
                f"{fold_key} {riv} mismatch: {scores[riv]} vs {exp_fold['rivals'][riv]}"
            )
            assert scores["polluted_wd"] < scores[riv], f"{fold_key} failed to beat {riv}"
        best_riv = min(("pure_wd", "narrow_ism", "wd_mdwarf", "spline_null"), key=lambda k: scores[k])
        margin = scores[best_riv] - scores["polluted_wd"]
        print(
            f"[OK] Transfer {fold_key:7s} ({len(rows)} held-out px): polluted_wd={scores['polluted_wd']:.5f} "
            f"< best rival {best_riv}={scores[best_riv]:.5f} (margin=+{margin:.5f})"
        )

    # 3. Direct Ca II K + H&K window check from native DESI DR1 pixels
    hk_rows = []
    with open(HERE / "wdj122822_full_windows.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["window"] == "caii_hk":
                hk_rows.append(r)

    z0 = exp["primary_fit"]["v_rad"] / 299792.458
    k_center = 3934.78 * (1.0 + z0)
    k_ew = 0.0
    chi2_da_hk = 0.0
    chi2_daz_hk = 0.0
    min_flux_k = 9.9
    for idx, r in enumerate(hk_rows):
        w = float(r["wave_vac_a"])
        fl = float(r["flux_norm"])
        iv = float(r["ivar_cal"])
        f_daz = float(r["fit_polluted_wd"])
        f_da = float(r["fit_pure_wd"])
        chi2_da_hk += ((fl - f_da) ** 2) * iv
        chi2_daz_hk += ((fl - f_daz) ** 2) * iv
        if abs(w - k_center) <= 6.0:
            dw = 0.8 if idx == 0 else (w - float(hk_rows[idx - 1]["wave_vac_a"]))
            k_ew += ((f_da - fl) / max(f_da, 1e-6)) * dw
            if fl / max(f_da, 1e-6) < min_flux_k:
                min_flux_k = fl / max(f_da, 1e-6)
    dchi2_hk = chi2_da_hk - chi2_daz_hk
    assert dchi2_hk > 180.0 and k_ew > 1.2 and min_flux_k < 0.60, (
        f"Unexpected Ca II H&K pixel metrics: dchi2={dchi2_hk:.1f}, ew={k_ew:.2f}, min_rel={min_flux_k:.2f}"
    )
    print(
        f"[OK] Native DESI Ca II H&K pixels ({len(hk_rows)} px): dChi2(DA->DAZ)=+{dchi2_hk:.1f}, "
        f"Ca II K EW={k_ew:.2f} A, core depth={(1.0 - min_flux_k)*100:.1f}%"
    )

    # 4. Assert candidates_summary.csv matches modeling_experiment.json
    cands = list(csv.DictReader(open(HERE / "candidates_summary.csv", newline="", encoding="utf-8")))
    assert len(cands) == 3
    prim_csv = cands[0]
    assert prim_csv["wdj_name"] == exp["candidate_id"]
    assert int(prim_csv["gaia_dr4_source_id"]) == exp["gaia_dr4_source_id"]
    assert int(prim_csv["desi_targetid"]) == exp["desi_targetid"]
    assert abs(float(prim_csv["dbic_vs_ism"]) - exp["primary_fit"]["dbic"]) < 1e-2
    assert abs(float(prim_csv["dchi2_vs_pure"]) - exp["primary_fit"]["dchi2_vs_pure"]) < 1e-1
    assert abs(float(prim_csv["v_rad_joint_kms"]) - exp["primary_fit"]["v_rad"]) < 1e-2
    for row, supp in zip(cands[1:], exp["supporting_open_leads"]):
        assert row["wdj_name"] == supp["wdj"]
        assert abs(float(row["dbic_vs_pure"]) - supp["rival_dbics"]["pure_wd"]) < 1e-2
        assert abs(float(row["dbic_vs_ism"]) - supp["rival_dbics"]["narrow_ism"]) < 1e-2
    print(f"[OK] candidates_summary.csv (3 vetted WDs: 1 primary + 2 supporting leads) matches sealed model fits")

    # 5. Real-control calibration (N=82) & Blind synthetic challenge (N=50)
    rc_rows = list(csv.DictReader(open(HERE / "real_controls_summary.csv", newline="", encoding="utf-8")))
    rc_pos = [float(r["score"]) for r in rc_rows if r["pool"] == "ctrl_known_z"]
    rc_neg = [float(r["score"]) for r in rc_rows if r["pool"] != "ctrl_known_z"]
    rc_tp = sum(1 for r in rc_rows if r["pool"] == "ctrl_known_z" and r["predicted_positive"] == "True")
    rc_fp = sum(1 for r in rc_rows if r["pool"] != "ctrl_known_z" and r["predicted_positive"] == "True")
    rc_auc = roc_auc(rc_pos, rc_neg)
    assert len(rc_pos) == 30 and len(rc_neg) == 52 and rc_tp == 12 and rc_fp == 0
    assert abs(rc_auc - exp["real_controls"]["rank_fraction"]) < 1e-3
    print(f"[OK] Real DESI DR1 controls (N=82): TPR={rc_tp}/30 ({rc_tp/30:.3f}), FPR={rc_fp}/52 (0.000), ROC AUC={rc_auc:.4f}")

    bl_rows = list(csv.DictReader(open(HERE / "blind_challenge_summary.csv", newline="", encoding="utf-8")))
    bl_pos = [float(r["score"]) for r in bl_rows if r["true_positive"] == "True"]
    bl_neg = [float(r["score"]) for r in bl_rows if r["true_positive"] == "False"]
    bl_tp = sum(1 for r in bl_rows if r["true_positive"] == "True" and r["predicted_positive"] == "True")
    bl_fp = sum(1 for r in bl_rows if r["true_positive"] == "False" and r["predicted_positive"] == "True")
    bl_auc = roc_auc(bl_pos, bl_neg)
    tpr_gap = (bl_tp / len(bl_pos)) - (rc_tp / len(rc_pos))
    fpr_gap = (bl_fp / len(bl_neg)) - (rc_fp / len(rc_neg))
    assert len(bl_pos) == 25 and len(bl_neg) == 25 and bl_tp == 22 and bl_fp == 0
    assert abs(bl_auc - 1.0) < 1e-6
    assert abs(tpr_gap - unblind["simulation_vs_real_gap"]["tpr_gap"]) < 1e-3
    print(
        f"[OK] Blind independent-generator challenge (N=50): TPR={bl_tp}/25 ({bl_tp/25:.3f}), "
        f"FPR={bl_fp}/25 (0.000), ROC AUC={bl_auc:.4f}, Sim-Real TPR gap=+{tpr_gap:.3f}, FPR gap={fpr_gap:.3f}"
    )

    # 6. Leakage sentinel, dual-mask Ca II H concealment, and 7-perturbation stress suite
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0
    fc = exp["feature_concealment"]
    assert len(fc) == 2 and all(x["beats_paired_rival"] for x in fc)
    assert fc[1]["predicted_to_observed_flux_ratio"] > 0.5 * fc[0]["predicted_to_observed_flux_ratio"]
    perts = exp["perturbations"]
    n_pass = sum(1 for p in perts if p["hypothesis_wins"])
    n_bound = sum(1 for p in perts if p["bound_hit"])
    assert len(perts) == 7 and n_pass == 6 and n_bound == 0
    print(
        f"[OK] Leakage sentinel={exp['leakage_check']['max_abs_prediction_delta']:.1e}, "
        f"dual-mask Ca II H concealment=2/2 (ratios {fc[0]['predicted_to_observed_flux_ratio']:.3f} / {fc[1]['predicted_to_observed_flux_ratio']:.3f}), "
        f"stress suite={n_pass}/7 pass, {n_bound}/7 bound hits (open_lead: continuum_deg_2 fwd=-0.0050)"
    )
    print("ALL OFFLINE VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
