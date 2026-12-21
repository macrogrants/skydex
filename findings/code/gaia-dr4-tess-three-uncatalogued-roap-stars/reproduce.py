#!/usr/bin/env python3
"""Offline stdlib-only verifier for the three uncatalogued magnetic roAp stars.

Recomputes and asserts every published measurement, competing-model diagnostic,
real-control calibration metric, and blind-challenge ROC-AUC from the frozen
local tables in this directory. Requires Python 3 standard library only.
"""
from __future__ import annotations

import csv
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _bool(val: str) -> bool:
    return str(val).strip().lower() == "true"


def compute_roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main() -> int:
    # 1. Load frozen tables
    with (HERE / "confirmed_roap_stars.csv").open(encoding="utf-8") as fh:
        confirmed = list(csv.DictReader(fh))
    with (HERE / "open_leads_and_vetoes.csv").open(encoding="utf-8") as fh:
        others = list(csv.DictReader(fh))
    with (HERE / "benchmarks_and_controls.csv").open(encoding="utf-8") as fh:
        bench_ctrl = list(csv.DictReader(fh))
    blind = json.loads((HERE / "blind_unblinding_summary.json").read_text(encoding="utf-8"))
    funnel = json.loads((HERE / "survey_funnel.json").read_text(encoding="utf-8"))

    # 2. Verify survey funnel accounting
    scr = funnel["tess_high_frequency_screening"]
    assert scr["gaia_dr4_pool_ok"] == 1242
    assert scr["renson_c58_bonus_ok"] == 560
    assert scr["gaia_dr4_pool_ok"] + scr["renson_c58_bonus_ok"] == scr["total_stars_screened_ok"] == 1802
    assert scr["confirmed_unanimous_gold_roap"] == len(confirmed) == 3
    assert scr["withheld_open_leads"] == 3
    assert scr["adversarially_vetoed_impostors"] == 1
    assert scr["excluded_prior_art_balona2022_rediscoveries"] == 3

    # 3. Verify real benchmarks & controls calibration
    benchmarks = [r for r in bench_ctrl if r["group"] == "benchmark_roap"]
    controls = [r for r in bench_ctrl if r["group"] == "control_negative"]
    assert len(benchmarks) == 10, f"Expected 10 benchmarks, got {len(benchmarks)}"
    assert len(controls) == 21, f"Expected 21 controls, got {len(controls)}"

    real_tp = sum(1 for r in benchmarks if _bool(r["predicted_positive"]))
    real_fp = sum(1 for r in controls if _bool(r["predicted_positive"]))
    real_tpr = real_tp / len(benchmarks)
    real_fpr = real_fp / len(controls)
    assert real_tp == 9 and abs(real_tpr - 0.90) < 1e-9
    assert real_fp == 0 and abs(real_fpr - 0.0) < 1e-9
    assert all(_bool(r["leak_pass"]) for r in bench_ctrl), "Real benchmark/control leakage check failed"

    # Subtype counts for controls
    sub_counts: dict[str, int] = {}
    for r in controls:
        sub_counts[r["subtype"]] = sub_counts.get(r["subtype"], 0) + 1
    assert sub_counts == {
        "hf_delta_scuti": 7,
        "non_roap_acv": 6,
        "non_pulsating_af": 7,
        "mid_delta_scuti": 1,
    }

    # Gaia XP Delta-a medians on real benchmarks & quiet A/F controls
    bench_da = [float(r["xp_delta_a_mmag"]) for r in benchmarks if r["xp_delta_a_mmag"]]
    quiet_da = [float(r["xp_delta_a_mmag"]) for r in controls if r["subtype"] == "non_pulsating_af" and r["xp_delta_a_mmag"]]
    med_bench_da = statistics.median(bench_da)
    med_quiet_da = statistics.median(quiet_da)
    assert abs(med_bench_da - 16.0735) < 0.01
    assert abs(med_quiet_da - (-1.088)) < 0.01

    # 4. Verify blinded unblinding scorecard (recomputed from per-target rows)
    assert blind["frozen_before_unblinding"] is True
    sc = blind["scorecard"]
    pos_rows = [r for r in sc if r["truth_class"] == "roap_positive"]
    neg_rows = [r for r in sc if r["truth_class"] == "impostor"]
    assert len(pos_rows) == 12 and len(neg_rows) == 12
    blind_tp = sum(1 for r in pos_rows if r["predicted_positive"])
    blind_fp = sum(1 for r in neg_rows if r["predicted_positive"])
    blind_tpr = blind_tp / len(pos_rows)
    blind_fpr = blind_fp / len(neg_rows)
    auc = compute_roc_auc([r["score"] for r in pos_rows], [r["score"] for r in neg_rows])

    assert blind_tp == 11 and blind_fp == 1
    assert abs(blind_tpr - blind["positive_tpr"]) < 1e-12
    assert abs(blind_fpr - blind["negative_fpr"]) < 1e-12
    assert abs(auc - blind["roc_auc"]) < 1e-12
    assert abs(auc - 0.9097222222222222) < 1e-9

    tpr_gap = blind_tpr - real_tpr
    fpr_gap = real_fpr - blind_fpr
    assert abs(tpr_gap - blind["simulation_vs_real_gap"]["tpr_gap"]) < 1e-12
    assert abs(fpr_gap - blind["simulation_vs_real_gap"]["fpr_gap"]) < 1e-12

    # 5. Verify each of the 3 confirmed GOLD roAp discoveries
    print("=" * 86)
    print("OFFLINE VERIFICATION: THREE UNCATALOGUED MAGNETIC roAp STARS (GAIA DR4 + TESS)")
    print("=" * 86)
    print(f"Screened TESS SPOC stars: {scr['total_stars_screened_ok']:,} "
          f"(Gaia DR4 pool={scr['gaia_dr4_pool_ok']:,}, Renson Cycle 5-8 bonus={scr['renson_c58_bonus_ok']:,})")
    print(f"Real-sky calibration    : TPR = {real_tp}/{len(benchmarks)} ({100*real_tpr:.1f}%), "
          f"FPR = {real_fp}/{len(controls)} ({100*real_fpr:.1f}%)")
    print(f"Frozen blind challenge  : TPR = {blind_tp}/{len(pos_rows)} ({100*blind_tpr:.1f}%), "
          f"FPR = {blind_fp}/{len(neg_rows)} ({100*blind_fpr:.1f}%), ROC-AUC = {auc:.4f}")
    print(f"Sim-vs-real gap         : dTPR = {tpr_gap:+.4f}, dFPR = {fpr_gap:+.4f}")
    print(f"XP Delta-a references   : known roAp median = {med_bench_da:+.2f} mmag | quiet A/F median = {med_quiet_da:+.2f} mmag")
    print("-" * 86)
    print(f"{'Star':<13} {'TIC':<10} {'nu_0 (d^-1)':>11} {'P (min)':>8} {'Amp (mmag)':>10} {'SNR':>6} "
          f"{'dBIC_M0':>8} {'Delta_a':>8} {'TPF px':>7} {'Leak':>6}")
    print("-" * 86)

    by_tic = {r["tic_id"]: r for r in confirmed}
    assert set(by_tic.keys()) == {"135170093", "86496008", "179225467"}

    for r in confirmed:
        nu0 = float(r["nu_0_cd"])
        p_calc = 1440.0 / nu0
        assert abs(p_calc - float(r["p_puls_min"])) < 0.005
        f_rot = float(r["f_rot_cd"])
        prot_calc = 1.0 / f_rot
        assert abs(prot_calc - float(r["p_rot_d"])) < 0.002
        da = float(r["gaia_xp_delta_a_mmag"])
        assert da > 10.0, f"Confirmed roAp {r['primary_name']} must have strong Delta-a > +10 mmag"
        assert r["winning_model"] == "M3_roAp"
        assert _bool(r["bt_pass"]) is True
        assert _bool(r["perturbations_all_win"]) is True
        assert _bool(r["bound_hit"]) is False
        assert float(r["m2_dr_puls_px"]) < 1.0
        assert float(r["leakage_max_abs_delta"]) == 0.0
        assert int(r["gaia_obmt_2227_2242_masked"]) == 0
        assert float(r["bt_a2b_dchi2_near"]) > 40.0 and float(r["bt_b2a_dchi2_near"]) > 40.0

        print(
            f"{r['primary_name']:<13} {r['tic_id']:<10} {nu0:11.3f} {p_calc:8.2f} "
            f"{float(r['a_peak_mmag']):10.3f} {float(r['snr_local']):6.1f} "
            f"{float(r['dbic_m3_m0']):8.1f} {da:+8.2f} {float(r['m2_dr_puls_px']):7.2f} "
            f"{float(r['leakage_max_abs_delta']):6.1f}"
        )

    # Spot-check key headline physical quantities
    bd20 = by_tic["135170093"]
    assert abs(float(bd20["nu_0_cd"]) - 217.530) < 0.002
    assert abs(float(bd20["tan_i_tan_beta"]) - 0.802) < 0.005
    assert _bool(bd20["in_renson2009"]) is False
    assert _bool(bd20["wide_mask_concealment_pass"]) is True
    assert int(bd20["n_gaia_neighbors_60arcsec"]) == 0

    hd35 = by_tic["86496008"]
    assert abs(float(hd35["nu_0_cd"]) - 128.355) < 0.002
    assert hd35["tess_sectors"] == "54,81"
    assert abs(float(hd35["tan_i_tan_beta"]) - 0.529) < 0.005

    bdm20 = by_tic["179225467"]
    assert abs(float(bdm20["nu_0_cd"]) - 110.514) < 0.002
    assert abs(float(bdm20["gaia_xp_delta_a_mmag"]) - 48.27) < 0.05
    assert float(bdm20["gaia_xp_delta_a_mmag"]) > 2.9 * med_bench_da

    # 6. Verify withheld open leads, vetoed impostor, and excluded Balona (2022) rediscoveries
    leads = [r for r in others if r["disposition"] == "open_lead"]
    vetoes = [r for r in others if r["disposition"] == "vetoed_impostor"]
    prior_art = [r for r in others if r["disposition"] == "excluded_prior_art"]
    assert len(leads) == 3
    assert len(vetoes) == 1 and vetoes[0]["tic_id"] == "352427094"
    assert float(vetoes[0]["gaia_xp_delta_a_mmag"]) < 0.0
    assert len(prior_art) == 3

    print("-" * 86)
    print(f"Withheld open leads     : {len(leads)} ({', '.join(r['primary_name'] for r in leads)})")
    print(f"Adversarial vetoes      : {len(vetoes)} ({vetoes[0]['primary_name']}, Delta-a={float(vetoes[0]['gaia_xp_delta_a_mmag']):+.2f} mmag)")
    print(f"Excluded prior art      : {len(prior_art)} ({', '.join(r['primary_name'] for r in prior_art)}; Balona 2022)")
    print("ALL ASSERTIONS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
