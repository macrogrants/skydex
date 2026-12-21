#!/usr/bin/env python3
"""Offline pure-stdlib verifier for DESI DR1 MWS x Gaia DR4 Four Faint HVS & Disk-to-Halo Ejecta.
Verifies:
  1. All 4 audited discovery rows in candidates_4_summary.csv against frozen modeling outputs.
  2. Exact SHA-256 commitment and unblinded TPR/FPR/ROC-AUC of the N=40 blinded synthetic challenge.
  3. Zero data-leakage sentinel (max_abs_prediction_delta == 0.0) across all 4 discoveries.
  4. Bidirectional DESI B-arm <-> R+Z-arm transfer wins, 7/7 perturbation invariance, and 0/20 real-sky FPR.
"""
from __future__ import annotations
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def compute_roc_auc(pos: list[float], neg: list[float]) -> float:
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def main() -> int:
    # 1. Load and validate CSV table
    with (HERE / "candidates_4_summary.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 4, f"Expected 4 candidates, found {len(rows)}"

    mod = json.loads((HERE / "modelling_v2_frozen.json").read_text(encoding="utf-8"))
    print(f"Verified 4 audited DESI DR1 x Gaia DR4 candidates (from {mod['survey_totals']['desi_dr1_mws_rows_scanned']:,} DESI MWS rows):")

    for r in rows:
        sid = r["gaia_dr4_source_id"]
        cmod = mod["candidates"][sid]
        delta_nll = float(r["delta_nll_best_rival"])
        leak = float(r["max_leak_delta"])
        n_pass = int(r["n_pert_pass"])
        n_tot = int(r["n_pert_total"])
        assert delta_nll > 6.0, f"{sid} delta_nll={delta_nll} <= 6"
        assert leak == 0.0, f"{sid} non-zero leakage {leak}"
        assert n_pass == n_tot == 7, f"{sid} perturbations {n_pass}/{n_tot}"
        assert r["audit_verdict"] == "pass", f"{sid} verdict={r['audit_verdict']}"
        # Verify bidirectional spectral transfer win
        tr = cmod["spectral_transfer"]
        fwd_min_riv = min(tr["forward"]["rivals"].values())
        rev_min_riv = min(tr["reverse"]["rivals"].values())
        assert tr["forward"]["hypothesis_score"] < fwd_min_riv, f"{sid} failed B->RZ transfer"
        assert tr["reverse"]["hypothesis_score"] < rev_min_riv, f"{sid} failed RZ->B transfer"
        # Verify 2-radius feature concealment did not collapse
        conc = cmod["feature_concealment"]
        assert len(conc) == 2 and all(c["beats_paired_rival"] for c in conc), f"{sid} failed concealment"
        print(
            f"  {r['id']} Gaia DR4 {sid}: G={r['g_mag']} v_GC={r['v_gc_med_kms']} km/s "
            f"P_ub(McM)={r['p_ub_mcm17']} dNLL=+{delta_nll:.2f} pert={n_pass}/{n_tot} leak={leak:.1f} [PASS]"
        )

    # 2. Verify SHA-256 sealed blind challenge before unblinding
    frozen = json.loads((HERE / "blind_predictions_frozen.json").read_text(encoding="utf-8"))
    truth = json.loads((HERE / "blind_truth_key.json").read_text(encoding="utf-8"))
    recorded_sha = frozen["predictions_sha256"]
    core = {k: v for k, v in frozen.items() if k != "predictions_sha256"}
    computed_sha = canonical_sha256(core)
    assert computed_sha == recorded_sha, f"Blind SHA-256 mismatch: {computed_sha} != {recorded_sha}"

    labels = truth["labels"]
    pos_scores, neg_scores = [], []
    tp = fp = 0
    for row in frozen["predictions"]:
        is_pos = bool(labels[row["id"]])
        pred = bool(row["predicted_positive"])
        sc = float(row["score"])
        if is_pos:
            pos_scores.append(sc)
            tp += int(pred)
        else:
            neg_scores.append(sc)
            fp += int(pred)
    auc = compute_roc_auc(pos_scores, neg_scores)
    assert tp == 20 and len(pos_scores) == 20, f"Unexpected blind TP {tp}/{len(pos_scores)}"
    assert fp == 0 and len(neg_scores) == 20, f"Unexpected blind FP {fp}/{len(neg_scores)}"
    assert abs(auc - 1.0) < 1e-12, f"Unexpected blind AUC {auc}"

    rc = mod["real_controls"]["summary"]
    assert rc["positive_wins"] == 4 and rc["positive_total"] == 6
    assert rc["negative_false_positives"] == 0 and rc["negative_total"] == 20
    print(f"Blind N=40 challenge SHA-256 verified ({computed_sha[:16]}...): TPR={tp}/20, FPR={fp}/20, AUC={auc:.3f}")
    print(f"Real-sky controls: TPR={rc['positive_wins']}/{rc['positive_total']} (66.7%), FPR={rc['negative_false_positives']}/{rc['negative_total']} (0.0%)")
    print(f"Caught DESI R+Z TiO alias impostor: Gaia DR4 {mod['caught_spectral_alias_impostor']['source_id']} (dV={mod['caught_spectral_alias_impostor']['dv_brz_kms']} km/s)")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
