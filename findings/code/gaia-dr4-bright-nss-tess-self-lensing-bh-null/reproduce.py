#!/usr/bin/env python3
"""Pure-stdlib offline verification script for the Bright Gaia DR4 NSS x TESS Self-Lensing BH Audit.

Loads the frozen local CSV/JSON tables in this directory, recomputes every summary
metric from first principles, asserts every numerical claim quoted in the finding,
and verifies canonical SHA-256 integrity of the sealed modeling experiment bundle.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_csv_rows(name: str) -> list[dict[str, str]]:
    with (HERE / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def compute_roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main() -> None:
    limits = read_csv_rows("bright_nss_limits_134.csv")
    passers = read_csv_rows("passer_forensics_5.csv")
    comp = read_csv_rows("completeness_grid_5model.csv")
    fup = read_csv_rows("vetted_followup_2027_2029.csv")
    summary = json.loads((HERE / "benchmark_and_blind_summary.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))

    # 1. Verify sealed modeling_experiment.json canonical SHA-256
    recorded_exp_sha = exp["experiment_sha256"]
    computed_exp_sha = canonical_sha256({k: v for k, v in exp.items() if k != "experiment_sha256"})
    assert computed_exp_sha == recorded_exp_sha, "modeling_experiment.json SHA-256 mismatch"

    # 2. Verify Gaia DR4 J2017.5 epoch convention on Gaia BH1, BH2, BH3
    ep = summary["epoch_convention"]
    assert ep["gaia_dr4_ref_bjd"] == 2457936.875
    assert ep["gaia_dr4_ref_btjd"] == 936.875
    bh_map = {r["name"]: r for r in ep["bh_epoch_verification"]}
    assert abs((2457936.875 + bh_map["Gaia-BH1"]["t_periastron_j2017p5_d"]) - 2457946.4691) < 0.01
    assert abs((2457936.875 + bh_map["Gaia-BH2"]["t_periastron_j2017p5_d"] + bh_map["Gaia-BH2"]["period_d"]) - 2458714.5698) < 0.01
    assert abs((2457936.875 + bh_map["Gaia-BH3"]["t_periastron_j2017p5_d"]) - 2458177.7333) < 0.01

    # 3. Verify selection funnel & 134 covered bright targets
    fn = summary["selection_funnel"]
    assert fn["bright_g_lt_13p5_disjoint_unique"] == 19155
    assert fn["harvested_tess_lcs"] == 140
    assert fn["harvested_by_subsample"] == {
        "B_Astro_edgeon_M2": 50,
        "A_SB1_high_fM": 45,
        "B_BhTwoBodyOrbit": 25,
        "C_MultiOrbit": 20,
    }
    assert fn["harvested_13p0_to_13p5_gap"] == 59
    assert fn["harvested_orbital_270_mirror_branch"] == 23

    assert len(limits) == 134, f"Expected 134 covered targets, got {len(limits)}"
    n_conj90 = sum(int(r["n_conj_90"]) for r in limits)
    n_conj270 = sum(int(r["n_conj_270"]) for r in limits)
    assert n_conj90 == 312 and n_conj270 == 44 and (n_conj90 + n_conj270) == 356
    n_novel = sum(1 for r in limits if r["novelty_flag"] == "novel")
    assert n_novel == 125
    n_gap_cov = sum(1 for r in limits if 13.0 <= float(r["g_mag"]) < 13.5)
    assert n_gap_cov == 56
    n_orb270_cov = sum(1 for r in limits if int(r["is_pure_orbital"]) == 1 and int(r["n_conj_270"]) > 0)
    assert n_orb270_cov == 22

    # 4. Verify 95% CL upper limits and MS/subgiant vs giant split
    df95_vals = [float(r["deltaf_95_ppm"]) for r in limits if r["deltaf_95_ppm"]]
    m295_vals = [float(r["m2_95_msun"]) for r in limits if r["m2_95_msun"]]
    med_df95 = statistics.median(df95_vals)
    med_m295 = statistics.median(m295_vals)
    assert abs(med_df95 - 3626.1) < 1.0, f"median deltaf_95 mismatch: {med_df95}"
    assert abs(med_m295 - 11.39) < 0.05, f"median m2_95 mismatch: {med_m295}"

    tot_lt10 = sum(1 for x in m295_vals if x < 10.0)
    tot_lt5 = sum(1 for x in m295_vals if x < 5.0)
    tot_lt1p4 = sum(1 for x in m295_vals if x < 1.4)
    assert (tot_lt10, tot_lt5, tot_lt1p4) == (64, 43, 21)

    ms_sub = [r for r in limits if float(r["r_star_rsun"]) <= 2.0]
    giants = [r for r in limits if float(r["r_star_rsun"]) > 2.0]
    assert len(ms_sub) == 65 and len(giants) == 69
    ms_lt10 = sum(1 for r in ms_sub if float(r["m2_95_msun"]) < 10.0)
    ms_lt5 = sum(1 for r in ms_sub if float(r["m2_95_msun"]) < 5.0)
    giant_unconstr = sum(1 for r in giants if float(r["m2_95_msun"]) >= 10.0)
    assert ms_lt10 == 51 and ms_lt5 == 37 and giant_unconstr == 56

    by_tic = {int(r["tic_id"]): r for r in limits}
    r_293 = by_tic[293321936]
    r_180 = by_tic[180625528]
    excl_293 = float(r_293["df_nom_ppm"]) / float(r_293["deltaf_95_ppm"])
    excl_180 = float(r_180["df_nom_ppm"]) / float(r_180["deltaf_95_ppm"])
    assert abs(excl_293 - 8.956) < 0.02 and abs(excl_180 - 6.590) < 0.02

    # 5. Verify real positive/negative controls and blind challenge unblinding
    pos = summary["real_positive_controls"]
    neg = summary["real_negative_controls"]
    bc = summary["blind_challenge"]
    assert pos["manifest_passed"] == 6 and pos["manifest_total"] == 7 and pos["exact_epoch_recovered"] == 7
    slb6 = next(c for c in pos["controls"] if c["id"] == "TIC_382044802")
    assert slb6["passed_slb_gate"] is True and slb6["n_cycles"] == 15
    assert abs(slb6["m3_amp_ppm"] - 283.21) < 0.1 and abs(slb6["delta_bic_vs_best_rival"] - 17.116) < 0.05
    slb5_ex = pos["slb5_exact_epoch_kawahara2026"]
    assert slb5_ex["n_cycles"] == 2 and abs(slb5_ex["stacked_amp_ppm"] - 1155.6) < 0.2 and abs(slb5_ex["stacked_snr"] - 14.95) < 0.05

    assert neg["n_total"] == 24 and neg["n_false_positives"] == 0
    assert sum(1 for c in neg["controls"] if c["passed_slb_gate"]) == 0

    pos_scores = [float(c["score"]) for c in bc["cases"] if c["truth_positive"]]
    neg_scores = [float(c["score"]) for c in bc["cases"] if not c["truth_positive"]]
    tp = sum(1 for c in bc["cases"] if c["truth_positive"] and c["predicted_positive"])
    fp = sum(1 for c in bc["cases"] if (not c["truth_positive"]) and c["predicted_positive"])
    auc = compute_roc_auc(pos_scores, neg_scores)
    assert len(pos_scores) == 20 and len(neg_scores) == 20
    assert tp == 11 and fp == 0 and abs(auc - 0.8125) < 1e-6
    combined_fp = neg["n_false_positives"] + fp
    combined_neg = neg["n_total"] + len(neg_scores)
    assert combined_fp == 0 and combined_neg == 44

    # 6. Verify zero-leakage invariance & 5/5 science passer refutations
    v21 = summary["v21_verification"]
    assert v21["leakage_tests_checked"] == 11
    assert v21["max_abs_param_diff"] == 0.0 and v21["max_abs_pred_diff"] == 0.0

    assert len(passers) == 5
    for p in passers:
        assert p["final_verdict"] == "REFUTED"
        a2b = float(p["transfer_a_to_b_dchi2_rival"])
        b2a = float(p["transfer_b_to_a_dchi2_rival"])
        assert not (a2b > 0 and b2a > 0), f"Passer {p['tic_id']} unexpectedly passed bidirectional transfer"
    p_by_tic = {int(p["tic_id"]): p for p in passers}
    assert abs(float(p_by_tic[314941330]["tesscut_bg_sigma"]) - 100.82) < 0.1
    assert abs(float(p_by_tic[314941330]["tesscut_centroid_sigma"]) - 47.56) < 0.1
    assert abs(float(p_by_tic[373844472]["transfer_a_to_b_dchi2_rival"]) - (-57.32)) < 0.1
    assert abs(float(p_by_tic[373844472]["transfer_b_to_a_dchi2_rival"]) - (-100.79)) < 0.1
    assert abs(float(p_by_tic[373844472]["gams_p_tr"]) - 1.0) < 1e-4

    # 7. Verify 288-trial 5-model completeness grid
    assert len(comp) == 24
    tot_trials = sum(int(r["n_trials"]) for r in comp)
    tot_det = sum(int(r["n_detected_5model"]) for r in comp)
    assert tot_trials == 288 and tot_det == 96
    hi_cells = [
        float(r["completeness_5model"])
        for r in comp
        if float(r["m2_msun"]) in (10.0, 15.0) and float(r["period_d"]) >= 250.0
    ]
    assert max(hi_cells) >= 0.833 and any(abs(x - 0.75) < 1e-4 for x in hi_cells)

    # 8. Verify 2027-2029 vetted follow-up ephemeris
    assert len(fup) == 947
    fup_targets = {r["source_id"] for r in fup}
    assert len(fup_targets) == 25
    b90 = sum(1 for r in fup if r["branch"] == "conj_90_sup")
    b270 = sum(1 for r in fup if r["branch"] == "conj_270_alt")
    assert b90 == 447 and b270 == 500
    assert all(r["epoch_ref"] == "J2017.5_BJD2457936.875" for r in fup)

    # Print crisp verification table
    rows = [
        ("Gaia DR4 J2017.5 epoch (BH1-BH3)", "BJD 2457936.875 / BTJD 936.875", "PASS"),
        ("Bright disjoint -> harvested -> covered", f"19,155 -> 140 -> {len(limits)} ({n_novel} novel)", "PASS"),
        ("Conjunction windows fit (90 / 270 deg)", f"{n_conj90 + n_conj270} ({n_conj90} / {n_conj270})", "PASS"),
        ("Real controls (SLBs / impostors)", f"6/7 manifest (7/7 exact-epoch); 0/24 FP", "PASS"),
        ("Blind challenge (frozen unblind)", f"{tp}/20 TP, {fp}/20 FP, AUC={auc:.4f}, 0/{combined_neg} comb. FP", "PASS"),
        ("Data-leakage sentinel invariance", f"0.0 param & pred delta ({v21['leakage_tests_checked']}/11)", "PASS"),
        ("Initial science passers refuted", f"{len(passers)}/5 REFUTED (0 confirmed BHs)", "PASS"),
        ("5-model completeness (288 trials)", f"{tot_det}/{tot_trials} overall; 75.0-83.3% at 10-15 Msun, 250-1000 d", "PASS"),
        ("MS/subgiants (R<=2 Rsun, N=65)", f"{ms_lt10}/65 ({100*ms_lt10/65:.1f}%) <10 Msun; {ms_lt5}/65 ({100*ms_lt5/65:.1f}%) <5 Msun", "PASS"),
        ("Giants (R>2 Rsun, N=69)", f"{giant_unconstr}/69 ({100*giant_unconstr/69:.1f}%) unconstraining (>=10 Msun)", "PASS"),
        ("Strongest novel exclusions", f"TIC 293321936 ({excl_293:.2f}x), TIC 180625528 ({excl_180:.2f}x)", "PASS"),
        ("2027-2029 vetted follow-up ephemeris", f"{len(fup_targets)} targets, {len(fup)} windows ({b90} 90d / {b270} 270d)", "PASS"),
        ("Modeling experiment bundle seal", f"SHA-256 verified ({recorded_exp_sha[:12]}...)", "PASS"),
    ]
    print("BRIGHT GAIA DR4 NSS x TESS SELF-LENSING BH NULL AUDIT — OFFLINE VERIFICATION")
    print("-" * 92)
    for k, v, st in rows:
        print(f"{k:<42} | {v:<40} | {st}")
    print("-" * 92)
    print("ALL ASSERTIONS PASSED (EXIT 0)")


if __name__ == "__main__":
    main()
