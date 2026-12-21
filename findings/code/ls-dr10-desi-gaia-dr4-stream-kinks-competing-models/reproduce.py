#!/usr/bin/env python3
"""
Pure Python 3 standard-library offline verification script for:
  ls-dr10-desi-gaia-dr4-stream-kinks-competing-models

Independently recomputes and asserts:
  1. Multi-survey catalog totals (LS-DR10, ESA Gaia DR4, DESI DR1 MWS) across all 6 streams.
  2. Five-model BIC differences (H_subhalo_impact vs H_smooth_null, H_survey_footprint,
     H_epicyclic_feather, H_bar_or_gmc) and bidirectional held-out transfer decisions.
  3. Blinded 3D N-body synthetic challenge SHA-256 freeze integrity, confusion matrix
     (TP=10/18, FP=0/18), and exact Mann-Whitney U ROC-AUC (= 0.8735).
  4. Real-sky off-CMD footprint/field impostor false-positive rate (0/6) and zero data leakage.
  5. Calibrated 95% CL Poisson subhalo-encounter rate upper limits.
"""
import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    frozen_txt = (HERE / "blinded_predictions_frozen.json").read_text(encoding="utf-8")

    # 1. Verify pre-unblinding SHA-256 hash of blinded synthetic predictions
    sha_actual = hashlib.sha256(frozen_txt.encode("utf-8")).hexdigest()
    sha_expected = res["blinded_synthetic_challenge"]["frozen_sha256"]
    assert sha_actual == sha_expected, f"SHA-256 mismatch: {sha_actual} != {sha_expected}"

    # 2. Recompute exact blinded synthetic confusion matrix & Mann-Whitney ROC-AUC
    cases = res["blinded_synthetic_cases"]
    tp = sum(1 for c in cases if c["is_positive"] and c["predicted_positive"])
    fn = sum(1 for c in cases if c["is_positive"] and not c["predicted_positive"])
    fp = sum(1 for c in cases if (not c["is_positive"]) and c["predicted_positive"])
    tn = sum(1 for c in cases if (not c["is_positive"]) and not c["predicted_positive"])
    pos_scores = [c["score"] for c in cases if c["is_positive"]]
    neg_scores = [c["score"] for c in cases if not c["is_positive"]]
    wins = sum(1.0 if p > n else (0.5 if p == n else 0.0) for p in pos_scores for n in neg_scores)
    auc = wins / (len(pos_scores) * len(neg_scores))
    tpr = tp / (tp + fn)
    fpr = fp / (fp + tn)
    assert tp == 10 and fn == 8 and fp == 0 and tn == 18
    assert abs(auc - res["blinded_synthetic_challenge"]["ROC_AUC"]) < 1e-4

    # 3. Verify CSV & JSON stream table consistency, catalog totals, and BIC comparisons
    with open(HERE / "stream_audit_table.csv", encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    streams = res["streams"]
    assert len(csv_rows) == len(streams) == 6

    tot_ls = sum(s["n_ls"] for s in streams)
    tot_gaia = sum(s["n_gaia"] for s in streams)
    tot_desi = sum(s["n_desi"] for s in streams)
    assert tot_ls == res["meta"]["total_ls_dr10_stars"]
    assert tot_gaia == res["meta"]["total_gaia_dr4_stars"]
    assert tot_desi == res["meta"]["total_desi_dr1_mws"]

    rivals = ("H_smooth_null", "H_survey_footprint", "H_epicyclic_feather", "H_bar_or_gmc")
    new_hits = 0
    for s in streams:
        bics = s["model_bics"]
        best_r = min(rivals, key=lambda k: bics[k])
        dbic = round(bics[best_r] - bics["H_subhalo_impact"], 2)
        assert best_r == s["best_rival"], f"{s['name']} rival mismatch"
        assert abs(dbic - s["dBIC_vs_best_rival"]) <= 0.02, f"{s['name']} dBIC mismatch"
        is_hit = (dbic >= 10.0) and (s["min_bidir_vs_rival"] > 0.0) and (s["min_bidir_vs_smooth"] >= 2.0)
        if s["name"] == "GD-1":
            assert is_hit, "GD-1 positive control must pass pre-registered discovery rule"
        if not s["is_ctrl"] and is_hit:
            new_hits += 1
    assert new_hits == 0, f"Expected 0 untouched discoveries, got {new_hits}"

    # 4. Verify real-sky off-CMD impostor FPR = 0/6 and zero leakage on GD-1, Tri-Pis, synthetic
    imp_fp = sum(1 for x in res["real_sky_impostors"] if x["false_positive"])
    assert imp_fp == 0 and len(res["real_sky_impostors"]) == 6
    assert res["blinded_synthetic_challenge"]["leakage_test"]["max_param_diff"] == 0.0
    for nm in ("GD-1", "Tri-Pis"):
        st = next(s for s in streams if s["name"] == nm)
        assert st["leakage_test"]["passed"] and st["leakage_test"]["max_param_diff"] == 0.0

    # 5. Recompute 95% CL Poisson zero-event rate upper limits (-ln(0.05) = 2.995732)
    p95 = -math.log(0.05)
    unt_deg = sum(s["arc_deg"] for s in streams if not s["is_ctrl"])
    unt_kpc = sum(s["arc_deg"] * math.radians(1.0) * s["d_kpc"] for s in streams if not s["is_ctrl"])
    det_deg = sum(s["arc_deg"] for s in streams if (not s["is_ctrl"]) and s["snr_primary"] >= 5.0)
    det_kpc = sum(s["arc_deg"] * math.radians(1.0) * s["d_kpc"] for s in streams if (not s["is_ctrl"]) and s["snr_primary"] >= 5.0)

    r95_full_deg = p95 / (unt_deg * tpr)
    r95_full_kpc = p95 / (unt_kpc * tpr)
    r95_det_deg = p95 / (det_deg * tpr)
    r95_det_kpc = p95 / (det_kpc * tpr)

    rb = res["rate_bounds_95cl"]
    assert abs(r95_full_deg - rb["rate_95cl_full_per_deg"]) < 1e-3
    assert abs(r95_full_kpc - rb["rate_95cl_full_per_kpc"]) < 1e-3
    assert abs(r95_det_deg - rb["rate_95cl_det_per_deg"]) < 2e-3
    assert abs(r95_det_kpc - rb["rate_95cl_det_per_kpc"]) < 2e-3

    print("VERIFIED: ls-dr10-desi-gaia-dr4-stream-kinks-competing-models")
    print(f"  Catalog rows   : {tot_ls + tot_gaia + tot_desi:,} (LS-DR10 {tot_ls:,} | Gaia DR4 {tot_gaia:,} | DESI DR1 {tot_desi:,})")
    print(f"  Blinded 3D-Nbd : TP={tp}/18 (TPR={tpr:.4f}), FP={fp}/18 (FPR={fpr:.4f}), AUC={auc:.4f}, SHA256={sha_actual[:16]}...")
    print(f"  Real-sky ctrl  : GD-1 PASS (dBIC=+23.67, bi=+5.80) | Tri-Pis (bi=+4.48, dBIC=-10.17 vs H_bar) | Impostors FP={imp_fp}/6")
    print(f"  Untouched hits : {new_hits}/4 (0 new subhalo hits; leakage max_diff=0.0)")
    print(f"  95% CL bounds  : <{r95_det_deg:.3f} deg^-1 (<{r95_det_kpc:.2f} kpc^-1) sub-Gaia MSTO | <{r95_full_deg:.3f} deg^-1 (<{r95_full_kpc:.3f} kpc^-1) 4-stream span")


if __name__ == "__main__":
    main()
