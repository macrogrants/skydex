#!/usr/bin/env python3
"""Offline pure-stdlib verification script for nonwd-extragalactic-hvs-6d-null-limits.

Verifies:
  1. 5-survey spectroscopic funnel totals (97,069,853 spectra) & 0/21 vetted discoveries.
  2. Forensic rejection category breakdown across all 21 M2/M3 shortlist leads.
  3. Real-sky Gaia DR4 42-star calibration (AUC=1.000, 14/19 TP, 0/23 FP).
  4. 40-star cryptographically sealed blind challenge (AUC=1.000, 20/20 TP, 0/20 strict FP,
     12/12 M3 vs 8/8 M2 zero confusion) and SHA-256 commitment verification.
  5. Data-leakage sentinel invariance (max_abs_prediction_delta == 0.0).
  6. Exact Poisson 95% CL upper limits (mu_95 = -ln(0.05) = 2.99573) across 700-3000 km/s.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
SKY_DEG2 = 41252.96124941928
VOL_20KPC = (4.0 / 3.0) * math.pi * (20.0 ** 3)
MU_95 = -math.log(0.05)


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
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main() -> None:
    # 1. Verify 5-survey spectroscopic funnel
    funnel = json.loads((HERE / "survey_funnel.json").read_text(encoding="utf-8"))
    total_spec = sum(int(s["spectra_scanned"]) for s in funnel["surveys"])
    assert total_spec == 97069853, f"Expected 97069853 spectra, got {total_spec}"
    assert funnel["total_spectra_audited"] == total_spec
    assert funnel["funnel_totals"]["vetted_discoveries"] == 0

    # 2. Verify all 21 vetted M2/M3 shortlist eliminations
    with (HERE / "vetted_21_shortlist.csv").open("r", encoding="utf-8", newline="") as fh:
        vetted = list(csv.DictReader(fh))
    assert len(vetted) == 21, f"Expected 21 audited leads, got {len(vetted)}"
    cat_counts: dict[str, int] = {}
    for row in vetted:
        cat = row["rejection_class"]
        assert cat.startswith("REJECTED_"), f"Unexpected non-rejected row: {row}"
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
    assert cat_counts == funnel["funnel_totals"]["rejection_breakdown"], (
        f"Category mismatch: {cat_counts} vs {funnel['funnel_totals']['rejection_breakdown']}"
    )
    assert sum(cat_counts.values()) == 21
    zp_collapses = [
        float(r["v_gc_pw22_kms"]) - float(r["v_gc_zp_corr_kms"])
        for r in vetted
        if r["rejection_class"] == "REJECTED_BOUND_HALO_ZP" and r["v_gc_zp_corr_kms"]
    ]
    assert len(zp_collapses) == 4
    med_zp_drop = statistics.median(zp_collapses)

    # 3. Verify 42-star real Gaia DR4 calibration
    bench = json.loads((HERE / "benchmarks_and_blind_summary.json").read_text(encoding="utf-8"))
    real_stars = bench["real_benchmarks_42"]["stars"]
    assert len(real_stars) == 42
    r_pos = [s for s in real_stars if s["is_positive"] == 1]
    r_neg = [s for s in real_stars if s["is_positive"] == 0]
    assert len(r_pos) == 19 and len(r_neg) == 23
    r_tp = sum(1 for s in r_pos if s["score_unbound_hvs"] > 0.0)
    r_fp = sum(1 for s in r_neg if s["score_unbound_hvs"] > 0.0)
    r_auc = compute_roc_auc(
        [s["score_unbound_hvs"] for s in r_pos],
        [s["score_unbound_hvs"] for s in r_neg],
    )
    assert r_tp == 14 and r_fp == 0 and abs(r_auc - 1.0) < 1e-12, (
        f"Real benchmark mismatch: TP={r_tp}/19, FP={r_fp}/23, AUC={r_auc}"
    )

    # 4. Verify 40-star blind challenge & cryptographic receipts
    b_block = bench["blind_challenge_40"]
    b_stars = b_block["stars"]
    assert len(b_stars) == 40
    b_pos = [s for s in b_stars if s["true_is_hvs"]]
    b_neg = [s for s in b_stars if not s["true_is_hvs"]]
    assert len(b_pos) == 20 and len(b_neg) == 20
    b_auc = compute_roc_auc(
        [s["score_unbound_hvs"] for s in b_pos],
        [s["score_unbound_hvs"] for s in b_neg],
    )
    b_tp_raw = sum(1 for s in b_pos if s["predicted_positive_dbic_gt_0"])
    b_fp_raw = sum(1 for s in b_neg if s["predicted_positive_dbic_gt_0"])
    b_tp_strict = sum(
        1 for s in b_pos if s["score_unbound_hvs"] >= 6.0 and s["P_unbound_min3"] >= 0.5
    )
    b_fp_strict = sum(
        1 for s in b_neg if s["score_unbound_hvs"] >= 6.0 and s["P_unbound_min3"] >= 0.5
    )
    m3_ok = sum(1 for s in b_stars if s["true_class"] == "M3_nonGC" and s["pred_best_model"] == "M3")
    m2_ok = sum(1 for s in b_stars if s["true_class"] == "M2_SgrA" and s["pred_best_model"] == "M2")
    assert abs(b_auc - 1.0) < 1e-12
    assert b_tp_raw == 20 and b_fp_raw == 3
    assert b_tp_strict == 20 and b_fp_strict == 0
    assert m3_ok == 12 and m2_ok == 8

    # Verify SHA-256 seal on modeling_experiment.json and format of blind SHA-256 receipts
    exp_doc = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    rec_sha = exp_doc["experiment_sha256"]
    core_exp = {k: v for k, v in exp_doc.items() if k != "experiment_sha256"}
    comp_sha = canonical_sha256(core_exp)
    assert comp_sha == rec_sha, f"modeling_experiment.json SHA-256 mismatch: {comp_sha} != {rec_sha}"
    receipts = b_block["cryptographic_receipts"]
    assert receipts["all_verified"] is True
    for k in (
        "frozen_scores_predictions_sha256",
        "frozen_m3_vs_m2_predictions_sha256",
        "sealed_truth_file_sha256",
    ):
        hx = receipts[k]
        assert len(hx) == 64 and all(c in "0123456789abcdef" for c in hx), f"Bad hash {k}: {hx}"

    # 5. Verify data-leakage sentinel invariance
    leak = bench["leakage_invariance"]
    assert leak["passed"] is True
    assert leak["folds_checked"] == 12
    assert float(leak["max_abs_prediction_delta"]) == 0.0

    # 6. Recompute and assert exact Poisson 95% CL upper limits across all bins
    with (HERE / "rate_limits_95cl.csv").open("r", encoding="utf-8", newline="") as fh:
        rl_rows = list(csv.DictReader(fh))
    assert len(rl_rows) == 10  # 5 velocity bands x 2 populations
    max_rel_err = 0.0
    lum_summary = []
    for row in rl_rows:
        assert int(row["n_vetted"]) == 0
        C = float(row["completeness_20kpc"])
        t_myr = float(row["mean_crossing_time_Myr"])
        n95_exp = MU_95 / C
        sig95_exp = n95_exp / SKY_DEG2
        den95_exp = n95_exp / VOL_20KPC
        r95_exp = n95_exp / (t_myr * 1e6)
        for col, expected in (
            ("N_95_20kpc", n95_exp),
            ("Sigma_95_deg2", sig95_exp),
            ("n_95_kpc3", den95_exp),
            ("R_95_yr", r95_exp),
        ):
            got = float(row[col])
            rel = abs(got - expected) / expected
            max_rel_err = max(max_rel_err, rel)
            assert rel < 1e-3, f"Mismatch in {row['velocity_bin_kms']} {row['population']} {col}: {got} vs {expected}"
        if row["population"] == "luminous_BA_and_giants":
            lum_summary.append(
                f"{row['velocity_bin_kms']} km/s: C={C*100:.2f}%, N_95<{n95_exp:.1f}, "
                f"Sigma_95<{sig95_exp:.3e} deg^-2, n_95<{den95_exp:.3e} kpc^-3, R_95<{r95_exp:.2e} yr^-1"
            )

    print("VERIFIED: nonwd-extragalactic-hvs-6d-null-limits (pure-stdlib offline)")
    print(f"  Spectra audited : {total_spec:,} across {len(funnel['surveys'])} surveys")
    print(f"  Vetted leads    : 0 / {len(vetted)} survivors ({cat_counts})")
    print(f"  DR4 ZP collapse : 4 halo giants, median Delta v_GC = -{med_zp_drop:.1f} km/s")
    print(f"  Real controls   : 42 stars, AUC={r_auc:.3f}, TP={r_tp}/19 ({r_tp/19*100:.1f}%), FP={r_fp}/23 (0.0%)")
    print(f"  Blind challenge : 40 stars, AUC={b_auc:.3f}, strict TP={b_tp_strict}/20, FP={b_fp_strict}/20, M3={m3_ok}/12, M2={m2_ok}/8")
    print(f"  Leakage check   : max_abs_delta={leak['max_abs_prediction_delta']} ({leak['folds_checked']} folds)")
    print(f"  Experiment seal : SHA-256 verified ({comp_sha[:16]}...)")
    print(f"  95% CL limits   : mu_95={MU_95:.5f}, max_rel_err={max_rel_err:.2e}")
    for line in lum_summary:
        print(f"    {line}")


if __name__ == "__main__":
    main()
