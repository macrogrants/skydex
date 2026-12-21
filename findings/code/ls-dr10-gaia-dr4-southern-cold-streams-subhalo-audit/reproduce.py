#!/usr/bin/env python3
"""Pure-stdlib offline verifier for the Southern Cold Streams Six-Model Subhalo Audit."""
import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(obj):
    body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def roc_auc(pos_scores, neg_scores):
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main():
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    frozen = json.loads((HERE / "blind_predictions_frozen.json").read_text(encoding="utf-8"))
    truth = json.loads((HERE / "truth_key_sealed.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))

    # 1. Verify pre-unblinding SHA-256 of frozen blind predictions
    f_core = {k: v for k, v in frozen.items() if k != "predictions_sha256"}
    f_sha = canonical_sha256(f_core)
    assert f_sha == frozen["predictions_sha256"], "Frozen blind predictions SHA-256 mismatch"
    assert f_sha == res["blind_challenge"]["predictions_sha256"], "Results SHA-256 mismatch"

    # 2. Verify modeling_experiment.json SHA-256
    e_core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    e_sha = canonical_sha256(e_core)
    assert e_sha == exp["experiment_sha256"], "Modeling experiment SHA-256 mismatch"
    assert e_sha == res["modeling_experiment_sha256"], "Recorded experiment SHA-256 mismatch"

    # 3. Independently recompute Blind48 TP, FP, TPR, FPR, ROC-AUC
    labels = truth["labels"]
    pos_s, neg_s = [], []
    tp = fp = 0
    for row in frozen["predictions"]:
        is_pos = bool(labels[row["id"]])
        pred = bool(row["predicted_positive"])
        sc = float(row["score"])
        if is_pos:
            pos_s.append(sc)
            tp += int(pred)
        else:
            neg_s.append(sc)
            fp += int(pred)
    auc = roc_auc(pos_s, neg_s)
    assert tp == 17 and len(pos_s) == 24, f"Unexpected TP: {tp}/{len(pos_s)}"
    assert fp == 3 and len(neg_s) == 24, f"Unexpected FP: {fp}/{len(neg_s)}"
    assert abs(auc - res["blind_challenge"]["roc_auc"]) < 1e-6

    # 4. Verify real-sky negative controls (0/12 FP) & zero leakage sentinel
    neg_fps = sum(1 for r in res["real_negative_controls"] if r["false_positive"])
    assert neg_fps == 0 and len(res["real_negative_controls"]) == 12
    assert res["leakage_check"]["max_abs_prediction_delta"] == 0.0
    assert res["leakage_check"]["max_abs_param_delta"] == 0.0

    # 5. Verify 9-stream CSV table, AAU control recovery, and 0/6 fresh target hits
    with open(HERE / "stream_audit_table.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 9
    rmap = {r["stream"]: r for r in rows}
    assert rmap["AAU"]["passes_gate"] == "True"
    targets = ["Jet", "Elqui", "Indus", "Orinoco", "Ravi", "Wambelong"]
    assert all(rmap[t]["passes_gate"] == "False" for t in targets)

    # 6. Independently recompute 95% CL Poisson upper bounds
    ul95 = -math.log(0.05)
    eps_blind = tp / len(pos_s)
    eps_real = res["real_controls"]["positive_wins"] / res["real_controls"]["positive_total"]
    tot6_deg = sum(float(rmap[t]["arc_deg"]) for t in targets)
    tot6_kpc = sum(float(rmap[t]["len_kpc"]) for t in targets)
    unt5 = ["Jet", "Elqui", "Orinoco", "Ravi", "Wambelong"]
    tot5_deg = sum(float(rmap[t]["arc_deg"]) for t in unt5)
    tot5_kpc = sum(float(rmap[t]["len_kpc"]) for t in unt5)

    r6_b_deg = ul95 / (tot6_deg * eps_blind)
    r6_r_deg = ul95 / (tot6_deg * eps_real)
    r6_b_kpc = ul95 / (tot6_kpc * eps_blind)
    r6_r_kpc = ul95 / (tot6_kpc * eps_real)
    r5_b_deg = ul95 / (tot5_deg * eps_blind)
    r5_r_deg = ul95 / (tot5_deg * eps_real)

    b6 = res["rate_bounds"]["all_6_fresh_targets"]
    assert abs(r6_b_deg - b6["rate95_blind_per_deg"]) < 1e-3
    assert abs(r6_r_deg - b6["rate95_real_per_deg"]) < 1e-3
    assert abs(r6_b_kpc - b6["rate95_blind_per_kpc"]) < 1e-3
    assert abs(r6_r_kpc - b6["rate95_real_per_kpc"]) < 1e-3

    # 7. Verify AAU perturbation sweep count (11/12 wins)
    aau_wins = sum(1 for p in res["perturbations"]["AAU"] if p["hypothesis_wins"])
    assert aau_wins == 11 and len(res["perturbations"]["AAU"]) == 12

    print("VERIFIED: Southern Cold Streams Six-Model Subhalo Audit")
    print(f"  Catalog rows       : {res['totals']['n_combined_rows']:,} (LS-DR10={res['totals']['n_ls_dr10_psf_rows']:,}, Gaia DR4={res['totals']['n_gaia_dr4_rows']:,})")
    print(f"  Blind48 SHA-256    : {f_sha[:16]}... | TP={tp}/24 ({eps_blind:.1%}), FP={fp}/24, ROC-AUC={auc:.4f}")
    print(f"  Real controls      : Pos=1/3 ({eps_real:.1%}, AAU PASS, 11/12 perts), Neg={neg_fps}/12 FP, Sim-Real dTPR=+{(eps_blind-eps_real)*100:.1f} pp")
    print(f"  Leakage sentinel   : max_abs_prediction_delta = {res['leakage_check']['max_abs_prediction_delta']}")
    print(f"  Fresh targets (6)  : 0/6 hits across {tot6_deg:.1f} deg ({tot6_kpc:.2f} kpc)")
    print(f"  95% CL (6 targets) : < {r6_b_deg:.4f} deg^-1 (< {r6_b_kpc:.4f} kpc^-1) [blind eff]; < {r6_r_deg:.4f} deg^-1 (< {r6_r_kpc:.4f} kpc^-1) [real-ctrl eff]")
    print(f"  95% CL (5 untouch) : < {r5_b_deg:.4f} deg^-1 [blind eff]; < {r5_r_deg:.4f} deg^-1 [real-ctrl eff] across {tot5_deg:.1f} deg ({tot5_kpc:.2f} kpc)")
    print(f"  Experiment SHA-256 : {e_sha[:16]}...")


if __name__ == "__main__":
    main()
