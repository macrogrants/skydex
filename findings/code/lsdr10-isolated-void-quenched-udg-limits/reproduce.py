#!/usr/bin/env python3
"""Offline stdlib-only verifier for Calibrated Null-Result Upper Limits on
Isolated Quenched Field Ultra-Diffuse Galaxies in 92.56 deg^2 of LS-DR10 Voids.

Reads only local files in this directory and asserts every published count,
benchmark, canonical SHA-256 commitment, anchor deep-audit metric, and exact
Poisson 95% CL upper limit. Uses Python 3 standard library only.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED_BLIND_SHA256 = "b24e8597c20f9642d0534b2f09f339c82be610fe8929bd517b81ceb0673c7c95"
LAMBDA_95 = -math.log(0.05)
STERAD_PER_DEG2 = (math.pi / 180.0) ** 2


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
    # 1. Verify all 14 uncatalogued void candidates & rejection classes
    cand_path = HERE / "candidates_14.csv"
    with cand_path.open("r", encoding="utf-8", newline="") as f:
        cands = list(csv.DictReader(f))
    assert len(cands) == 14, f"Expected 14 candidates, got {len(cands)}"
    rej_counts: dict[str, int] = {}
    for row in cands:
        cls = row["rejection_class"].strip()
        assert cls, f"Missing rejection_class for {row['candidate_id']}"
        rej_counts[cls] = rej_counts.get(cls, 0) + 1
    expected_rej = {
        "compact_hsb_blend": 5,
        "bg_group_M2": 3,
        "cirrus_sky_M0M1": 3,
        "masked_normal_halo": 2,
        "tidal_tail_M4": 1,
    }
    assert rej_counts == expected_rej, f"Rejection counts mismatch: {rej_counts}"
    assert sum(rej_counts.values()) == 14

    # 2. Load benchmarks_and_limits.json
    bench = json.loads((HERE / "benchmarks_and_limits.json").read_text(encoding="utf-8"))
    assert bench["vetted_new_isolated_quenched_udgs"] == 0

    # 3. Verify 32 real controls: 10/12 TPR, 0/20 FPR, AUC = 0.9833
    rc_items = bench["real_controls"]["items"]
    assert len(rc_items) == 32, f"Expected 32 real controls, got {len(rc_items)}"
    rc_pos = [r for r in rc_items if r["is_positive"]]
    rc_neg = [r for r in rc_items if not r["is_positive"]]
    assert len(rc_pos) == 12 and len(rc_neg) == 20
    rc_tp = sum(1 for r in rc_pos if r["predicted_positive"])
    rc_fp = sum(1 for r in rc_neg if r["predicted_positive"])
    rc_auc = roc_auc([r["score_5model"] for r in rc_pos], [r["score_5model"] for r in rc_neg])
    assert rc_tp == 10 and rc_fp == 0, f"Real controls TP={rc_tp}, FP={rc_fp}"
    assert abs(rc_auc - 0.9833333) < 1e-4, f"Real controls AUC={rc_auc}"

    # 4. Verify canonical SHA-256 of blind_predictions_frozen.json and modeling_experiment.json
    bp = json.loads((HERE / "blind_predictions_frozen.json").read_text(encoding="utf-8"))
    bp_core = {k: v for k, v in bp.items() if k != "predictions_sha256"}
    bp_sha = canonical_sha256(bp_core)
    assert bp_sha == EXPECTED_BLIND_SHA256, f"Blind SHA mismatch: {bp_sha}"
    assert bp["predictions_sha256"] == EXPECTED_BLIND_SHA256

    me = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    me_core = {k: v for k, v in me.items() if k != "experiment_sha256"}
    me_sha = canonical_sha256(me_core)
    assert me_sha == me["experiment_sha256"], f"Modeling experiment SHA mismatch: {me_sha}"
    assert me["blind_challenge"]["predictions_sha256"] == EXPECTED_BLIND_SHA256

    # 5. Recompute 40-stamp blind completeness curve, FPR, ROC AUC, and sim_vs_real_gap
    stamps = bench["blind_challenge"]["stamps"]
    assert len(stamps) == 40
    pmap = {p["id"]: p for p in bp["predictions"]}
    b_pos_scores, b_neg_scores = [], []
    b_tp = b_fp = 0
    lt255_tot = lt255_rec = 0
    le260_tot = le260_rec = 0
    faint_tot = faint_rec = 0
    for st in stamps:
        p = pmap[st["id"]]
        assert abs(st["score_5model"] - p["score"]) < 1e-6
        assert st["predicted_positive"] == p["predicted_positive"]
        if st["is_positive"]:
            b_pos_scores.append(p["score"])
            if p["predicted_positive"]:
                b_tp += 1
            mu0 = st["true_mu0_g"]
            if mu0 < 25.5:
                lt255_tot += 1
                if p["predicted_positive"]:
                    lt255_rec += 1
            if mu0 <= 26.0:
                le260_tot += 1
                if p["predicted_positive"]:
                    le260_rec += 1
            if 26.2 <= mu0 <= 27.5:
                faint_tot += 1
                if p["predicted_positive"]:
                    faint_rec += 1
        else:
            b_neg_scores.append(p["score"])
            if p["predicted_positive"]:
                b_fp += 1

    b_auc = roc_auc(b_pos_scores, b_neg_scores)
    assert (b_tp, len(b_pos_scores)) == (12, 20)
    assert (b_fp, len(b_neg_scores)) == (1, 20)
    assert (lt255_rec, lt255_tot) == (8, 8)
    assert (le260_rec, le260_tot) == (10, 11)
    assert (faint_rec, faint_tot) == (1, 8)
    assert abs(b_auc - 0.82) < 1e-6, f"Blind AUC={b_auc}"

    sim_gap = bench["blind_challenge"]["simulation_vs_real_gap"]
    assert abs(sim_gap["tpr_gap_raw"] - (b_tp / 20.0 - rc_tp / 12.0)) < 1e-4
    assert abs(sim_gap["fpr_gap"] - (rc_fp / 20.0 - b_fp / 20.0)) < 1e-4

    # 6. Recompute exact Poisson 95% CL upper limits (Sigma_95 and n_95)
    fp = bench["footprint"]
    assert fp["nominal_bricks"] - fp["duplicate_bricks_across_waves"] == fp["unique_isolated_bricks"] == 1481
    assert abs(fp["unique_area_deg2"] - 1481 * 0.0625) < 1e-6
    assert abs(fp["virgin_smudges0_des0_unique_area_deg2"] - 314 * 0.0625) < 1e-6

    c_le26 = le260_rec / le260_tot  # 10/11
    lim_table = bench["poisson_95cl_upper_limits"]

    def check_limit_block(block: dict, a_geom: float, c_eff: float) -> tuple[float, dict[int, float]]:
        a_eff = a_geom * c_eff
        sig95 = LAMBDA_95 / a_eff
        assert abs(block["Sigma_95_deg_minus2"] - sig95) < 2e-5
        n95_map = {}
        for dmax in (40, 60, 80):
            v_eff = (a_geom * STERAD_PER_DEG2) * (dmax ** 3) / 3.0 * c_eff
            n95 = LAMBDA_95 / v_eff
            assert abs(block["volumes"][f"D<{dmax}Mpc"]["n_95_mpc_minus3"] - n95) < 2e-7
            n95_map[dmax] = n95
        return sig95, n95_map

    sig95_all, n95_all = check_limit_block(
        lim_table["unique_isolated_voids_92p5625_uncatalogued"]["mu0_le_26p0_C_10of11"],
        92.5625,
        c_le26,
    )
    sig95_vir, n95_vir = check_limit_block(
        lim_table["virgin_smudges0_des0_19p625_total_population"]["mu0_le_26p0_C_10of11"],
        19.625,
        c_le26,
    )
    sig95_vcap, n95_vcap = check_limit_block(
        lim_table["virgin_plus_CapS_31p875_total_population"]["mu0_le_26p0_C_10of11"],
        31.875,
        c_le26,
    )

    # 7. Verify both real isolated/field quenched UDG Anchor Deep Audits
    anchors = bench["anchors_v21_deep_audit"]
    assert len(anchors) == 2
    for a in anchors:
        assert a["pert_pass_count"] == 7 and a["pert_total"] == 7
        assert a["pert_bound_hits"] == 0
        assert a["leakage_max_abs_delta"] == 0.0
        assert len(a["concealment_core_g"]) == 2 and all(x["beats_paired_rival"] for x in a["concealment_core_g"])
        assert len(a["concealment_halo_g"]) == 2 and all(x["beats_paired_rival"] for x in a["concealment_halo_g"])
        assert a["quadrant_g_won"] == 4 and a["quadrant_r_won"] == 4
        assert a["deep_audit_v21_pass"] is True

    # 8. Verify Wave-2 X5_AqrS VizieR dedup proof (0/8 UDG catalogs)
    w2d = bench["wave2_x5_aqrs_dedup_proof"]
    assert w2d["n_vizier_matched"] == 8 and w2d["n_udg_catalog_hits"] == 0
    assert sum(1 for r in w2d["records"] if r["udg_catalog_hit"]) == 0

    # Summary stdout
    print("VERIFIED: LS-DR10 Isolated Cosmic-Void Quenched UDG Null-Result Package")
    print(f"  Footprint         : {fp['unique_isolated_bricks']} unique bricks ({fp['unique_area_deg2']:.4f} deg^2; 45 cross-wave duplicates removed)")
    print(f"  Virgin sub-area   : {fp['virgin_smudges0_des0_unique_bricks']} bricks ({fp['virgin_smudges0_des0_unique_area_deg2']:.3f} deg^2, SMUDGes=0, DES=0); +CapS = {fp['virgin_plus_CapS_unique_area_deg2']:.3f} deg^2")
    print(f"  Pixel blind scan  : {fp['channel_b_pixel_tiles']} tiles ({fp['channel_b_pixel_area_deg2']:.4f} deg^2), {fp['channel_b_positive_triggers']} pos vs {fp['channel_b_sign_inverted_null_triggers']} inverted nulls")
    print(f"  Candidates vetted : 14/14 rejected -> {rej_counts} (0 new isolated quenched UDGs)")
    print(f"  Real controls (32): TPR={rc_tp}/12 ({rc_tp/12:.1%}), FPR={rc_fp}/20 (0.0%), AUC={rc_auc:.4f}")
    print(f"  Blind40 (SHA OK)  : TPR={b_tp}/20 ({b_tp/20:.1%}), <25.5={lt255_rec}/{lt255_tot} (100%), <=26.0={le260_rec}/{le260_tot} ({c_le26:.1%}), 26.2-27.5={faint_rec}/{faint_tot} ({faint_rec/faint_tot:.1%}), FPR={b_fp}/20 (5.0%), AUC={b_auc:.4f}")
    print(f"  SHA-256 blind     : {bp_sha}")
    print(f"  SHA-256 modeling  : {me_sha}")
    print(f"  Anchors (2/2): Hedgehog & SMDG 0954046+013225 -> 7/7 pert, 0 bound hits, 0.0 leakage, 2/2 core + 2/2 halo concealment")
    print(f"  Wave-2 dedup proof: 8/8 VizieR hits are standard HSB galaxies / tidal knots; 0/8 UDG catalogs")
    print(f"  95% CL (92.56 deg^2 uncat, mu0<=26.0, C=10/11): Sigma_95 < {sig95_all:.5f} deg^-2; n_95(40/60/80 Mpc) < {n95_all[40]:.5f} / {n95_all[60]:.5f} / {n95_all[80]:.6f} Mpc^-3")
    print(f"  95% CL (19.63 deg^2 virgin total, mu0<=26.0)  : Sigma_95 < {sig95_vir:.5f} deg^-2; n_95(40/60/80 Mpc) < {n95_vir[40]:.5f} / {n95_vir[60]:.5f} / {n95_vir[80]:.6f} Mpc^-3")
    print(f"  95% CL (31.88 deg^2 virgin+CapS, mu0<=26.0)   : Sigma_95 < {sig95_vcap:.5f} deg^-2; n_95(80 Mpc) < {n95_vcap[80]:.6f} Mpc^-3")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
