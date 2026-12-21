#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verification script for the Gaia DR4 metal-poor
halo ultra-wide (1-15 pc) unbound sibling null result and calibrated upper limits.

Loads the frozen CSV/JSON tables in this directory, independently recomputes
all headline statistics, Fisher exact tests, Poisson 95% CL upper limits,
ROC-AUC scores, prior-art breakdowns, and Gaia DR4 systematic diagnostics,
and asserts exact numerical consistency.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fisher_one_sided_greater(k: int, n: int, k_ref: int, n_ref: int) -> float:
    """Exact one-sided Fisher test P(X >= k) using log-factorials (stdlib only)."""
    total = n + n_ref
    k_tot = k + k_ref
    denom = math.lgamma(total + 1) - math.lgamma(k_tot + 1) - math.lgamma(total - k_tot + 1)
    p = 0.0
    hi = min(n, k_tot)
    for x in range(k, hi + 1):
        y = k_tot - x
        if y < 0 or y > n_ref:
            continue
        log_c1 = math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(n - x + 1)
        log_c2 = math.lgamma(n_ref + 1) - math.lgamma(y + 1) - math.lgamma(n_ref - y + 1)
        p += math.exp(log_c1 + log_c2 - denom)
    return min(1.0, p)


def compute_roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    """Exact Mann-Whitney / trapezoidal ROC-AUC from raw continuous scores."""
    assert pos_scores and neg_scores
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main() -> int:
    # ------------------------------------------------------------------
    # 1. Load all frozen tables
    # ------------------------------------------------------------------
    with (HERE / "field_candidates_64.csv").open(encoding="utf-8", newline="") as f:
        field_rows = list(csv.DictReader(f))
    with (HERE / "chemical_twin_vs_sep.csv").open(encoding="utf-8", newline="") as f:
        chem_rows = list(csv.DictReader(f))
    blind_real = json.loads((HERE / "blind_and_real_controls_summary.json").read_text(encoding="utf-8"))
    inj_doc = json.loads((HERE / "injection_recovery_limits.json").read_text(encoding="utf-8"))
    forensics = json.loads((HERE / "prior_art_and_forensics_summary.json").read_text(encoding="utf-8"))

    # ------------------------------------------------------------------
    # 2. Whole-sky Gaia DR4 funnel & globular cluster dominance
    # ------------------------------------------------------------------
    funnel = inj_doc["gaia_dr4_sample_funnel"]
    assert funnel["total_rv_stars_scanned"] == 84_325_724
    assert funnel["total_quality_6d_stars"] == 33_819_490
    assert funnel["core_mp_halo_total"] == 293_927
    assert funnel["core_mp_halo_field_no_gc"] == 289_583
    assert funnel["core_mp_halo_total"] - funnel["core_mp_halo_gc_members"] == 289_583

    gc_frac_exact = funnel["exact_6d_in_gc"] / funnel["exact_6d_raw_total"]
    gc_frac_proj = funnel["proj_plx_in_gc"] / funnel["proj_plx_raw_total"]
    assert funnel["exact_6d_in_gc"] == 483 and funnel["exact_6d_raw_total"] == 499
    assert funnel["proj_plx_in_gc"] == 10_466 and funnel["proj_plx_raw_total"] == 10_497
    assert abs(gc_frac_exact - 0.967936) < 1e-4
    assert abs(gc_frac_proj - 0.997047) < 1e-4
    assert funnel["n_gcs_hosting_exact_6d_pairs"] == 12

    shuf_1_15 = funnel["shuffled_null_100x_field_exact6d_1_to_15pc_sproj"]
    assert shuf_1_15["obs"] == 0
    assert abs(shuf_1_15["null_mean"] - 0.11) < 1e-6
    assert abs(shuf_1_15["null_std"] - 0.3145) < 1e-4

    spec_arch = inj_doc["direct_spectroscopic_archives"]
    assert sum(spec_arch["input_mp_catalog_sizes"].values()) == 71_314
    assert spec_arch["total_clean_mp_spectra"] == 71_314
    assert spec_arch["field_non_gc_halo_vt120_5kms_pairs"] == 0

    # ------------------------------------------------------------------
    # 3. 64 field candidates: 5-model breakdown, parallax inflation, plane impostors
    # ------------------------------------------------------------------
    assert len(field_rows) == 64
    model_counts: dict[str, int] = {}
    for r in field_rows:
        m = r["best_model"]
        model_counts[m] = model_counts.get(m, 0) + 1
    assert model_counts == {"M1": 26, "M4": 38}, f"Unexpected model counts: {model_counts}"
    assert model_counts.get("M2", 0) == 0

    exact_field = [r for r in field_rows if r["sample_group"] == "field_core_exact6d"]
    assert len(exact_field) == 16
    exact_s3d_ge_1 = [r for r in exact_field if float(r["s_3d_pc"]) >= 1.0]
    assert len(exact_s3d_ge_1) == 8
    max_sproj_exact = max(float(r["s_proj_pc"]) for r in exact_s3d_ge_1)
    min_sproj_exact = min(float(r["s_proj_pc"]) for r in exact_s3d_ge_1)
    assert max_sproj_exact < 0.18 and min_sproj_exact < 0.002
    assert sum(1 for r in exact_field if float(r["s_proj_pc"]) >= 1.0) == 0

    wide_field = [r for r in field_rows if float(r["s_proj_pc"]) >= 1.0]
    assert len(wide_field) == 33
    assert all(r["best_model"] == "M4" for r in wide_field)
    min_d_wide_kpc = min(float(r["d_avg_pc"]) for r in wide_field) / 1000.0
    max_abs_b_wide = max(abs(float(r["b_deg"])) for r in wide_field)
    assert min_d_wide_kpc >= 2.18 and max_abs_b_wide <= 3.90

    # ------------------------------------------------------------------
    # 4. Chemical-twin excess & exact Fisher p-values
    # ------------------------------------------------------------------
    rand_base = spec_arch["random_field_halo_gaia_baseline"]
    assert rand_base["n_twin_mh010"] == 329 and rand_base["n_pairs"] == 1530
    assert abs(rand_base["n_twin_mh010"] / rand_base["n_pairs"] - 0.21503) < 1e-4

    row_1_15 = next(
        r for r in chem_rows
        if r["cohort"] == "field_core_proj_plx_by_s_proj" and r["sep_bin_pc"] == "1.0-15.0"
    )
    k_1_15, n_1_15 = int(row_1_15["n_twin_mh010"]), int(row_1_15["n_mh_valid"])
    assert (k_1_15, n_1_15) == (4, 25)
    p_fisher_mh = fisher_one_sided_greater(k_1_15, n_1_15, 329, 1530)
    assert abs(p_fisher_mh - float(row_1_15["fisher_p_greater_mh010"])) < 1e-4
    assert abs(p_fisher_mh - 0.81686) < 1e-4

    k_afe, n_afe = int(row_1_15["n_twin_mh010_afe008"]), int(row_1_15["n_mh_alpha_valid"])
    assert (k_afe, n_afe) == (0, 8)
    p_fisher_afe = fisher_one_sided_greater(k_afe, n_afe, 26, 501)
    assert abs(p_fisher_afe - 1.0) < 1e-9

    hr_gc = spec_arch["highres_gc_positive_controls"]
    galah_gc_frac = hr_gc["galah_dr4_frac_abs_dfeh_lt_010"]
    apogee_gc_frac = hr_gc["apogee_dr17_frac_abs_dfeh_lt_010"]
    rand_ext_frac = hr_gc["random_halo_controls_best_ext_frac_abs_dfeh_lt_010"]
    assert galah_gc_frac / rand_ext_frac > 20.0
    assert apogee_gc_frac / rand_ext_frac > 20.0

    # ------------------------------------------------------------------
    # 5. Forward-modelled 500-injection completeness & 95% CL Poisson upper limits
    # ------------------------------------------------------------------
    inj = inj_doc["injection_recovery_500"]
    mu_95 = -math.log(0.05)  # 2.995732273553991
    n_halo = inj["n_halo_stars_catalog"]
    assert n_halo == 289_583 and inj["n_injections"] == 500 and inj["n_observed_M2_field_1_to_15pc"] == 0

    ov = inj["overall_1_to_15pc_all_halo"]
    c_all = ov["m2_5model_completeness_any_s1"]
    assert abs(c_all - 0.232) < 1e-6
    n_eff_all = n_halo * c_all
    f_pair_95 = mu_95 / n_eff_all
    f_star_95 = 2.0 * f_pair_95
    assert abs(n_eff_all - ov["effective_surveyed_stars"]) < 0.2
    assert abs(f_pair_95 - ov["f_pair_95_upper_limit"]) / f_pair_95 < 1e-3
    assert abs(f_star_95 - ov["f_star_in_siblings_95_upper_limit"]) / f_star_95 < 1e-3
    assert abs(inj["local_d_lt_1kpc_1_to_15pc"]["m2_5model_completeness_any_s1"] - 0.6218) < 1e-4

    sep_limits: dict[str, float] = {}
    for sbin, block in inj["by_separation_bin_pc"].items():
        neff_b = n_halo * block["m2_5model_completeness_any_s1"]
        fstar_b = 2.0 * mu_95 / neff_b
        assert abs(fstar_b - block["f_star_in_siblings_95_upper_limit"]) / fstar_b < 1e-3
        sep_limits[sbin] = fstar_b

    # ------------------------------------------------------------------
    # 6. Blind challenge (N=60) & real-sky controls (N=40)
    # ------------------------------------------------------------------
    bc = blind_real["blind_challenge"]
    assert len(bc["predictions"]) == 60
    assert len(bc["predictions_commitment_digest"]) == 64
    b_pos = [r["score"] for r in bc["predictions"] if r["true_label"]]
    b_neg = [r["score"] for r in bc["predictions"] if not r["true_label"]]
    b_tp = sum(1 for r in bc["predictions"] if r["true_label"] and r["predicted_positive"])
    b_fp = sum(1 for r in bc["predictions"] if (not r["true_label"]) and r["predicted_positive"])
    b_auc = compute_roc_auc(b_pos, b_neg)
    assert len(b_pos) == 30 and len(b_neg) == 30
    assert b_tp == 23 and b_fp == 0
    assert abs(b_auc - 0.978889) < 1e-5

    impostor_counts: dict[str, tuple[int, int]] = {}
    for r in bc["predictions"]:
        if not r["true_label"]:
            st = r["subtype"]
            tot, fp_c = impostor_counts.get(st, (0, 0))
            impostor_counts[st] = (tot + 1, fp_c + (1 if r["predicted_positive"] else 0))
    assert impostor_counts == {
        "chance_halo_alignment": (12, 0),
        "stream_gc_coincidence": (8, 0),
        "binary_rv_jitter_impostor": (6, 0),
        "astrometric_parallax_impostor": (4, 0),
    }

    rc = blind_real["real_sky_controls"]
    assert len(rc["pairs"]) == 40
    r_pos_full = [r["full_score"] for r in rc["pairs"] if r["true_label"]]
    r_neg_full = [r["full_score"] for r in rc["pairs"] if not r["true_label"]]
    r_tp_full = sum(1 for r in rc["pairs"] if r["true_label"] and r["full_predicted_positive"])
    r_fp_full = sum(1 for r in rc["pairs"] if (not r["true_label"]) and r["full_predicted_positive"])
    r_auc_full = compute_roc_auc(r_pos_full, r_neg_full)
    assert r_tp_full == 11 and len(r_pos_full) == 15
    assert r_fp_full == 0 and len(r_neg_full) == 25
    assert abs(r_auc_full - 0.966667) < 1e-4

    r_pos_intr = [r["intrinsic_score"] for r in rc["pairs"] if r["true_label"]]
    r_neg_intr = [r["intrinsic_score"] for r in rc["pairs"] if not r["true_label"]]
    r_tp_intr = sum(1 for r in rc["pairs"] if r["true_label"] and r["intrinsic_predicted_positive"])
    r_fp_intr = sum(1 for r in rc["pairs"] if (not r["true_label"]) and r["intrinsic_predicted_positive"])
    r_auc_intr = compute_roc_auc(r_pos_intr, r_neg_intr)
    assert r_tp_intr == 4 and r_fp_intr == 0
    assert abs(r_auc_intr - 0.954667) < 1e-4

    tpr_gap = (b_tp / 30.0) - (r_tp_full / 15.0)
    fpr_gap = (r_fp_full / 25.0) - (b_fp / 30.0)
    assert abs(tpr_gap - 0.033333) < 1e-4 and abs(fpr_gap) < 1e-9

    # ------------------------------------------------------------------
    # 7. Prior-art, forensics, leakage, perturbations, and Gaia DR4 systematics
    # ------------------------------------------------------------------
    m1 = forensics["m1_bound_wide_binaries_26"]
    assert m1["n_total"] == 26
    assert m1["n_published_wide_binary_catalogs"] == 22
    assert m1["n_blended_gaia_dr4_nss_resolved_pair"] == 4
    assert m1["n_novel_unblended_m1"] == 0

    cal = forensics["calibration_controls"]
    assert cal["gc_103_pairs_model_counts"]["M3"] == 77
    assert cal["random_halo_1530_fp_M2"] == 0 and cal["random_halo_1530_fp_M1"] == 0

    assert forensics["leakage_invariance_6_folds"]["n_folds"] == 6
    assert forensics["leakage_invariance_6_folds"]["max_abs_prediction_delta"] == 0.0
    for pname, pval in forensics["perturbation_stress_tests"].items():
        assert pval["n_M2_survivors"] == 0, f"Perturbation {pname} had M2 survivors"
        assert pval["n_flips_vs_baseline"] == 0, f"Perturbation {pname} had flips"

    rv_cal = forensics["gaia_dr4_rv_chisq_pvalue_calibration"]["random_halo_controls"]
    assert abs(rv_cal["per_star_rv_chisq_p_lt_001_rate"] - 0.6338) < 1e-4
    assert abs(rv_cal["pair_either_rv_chisq_p_lt_001_rate"] - 0.7948) < 1e-4
    assert abs(rv_cal["pair_either_rv_renormalised_gof_gt_4_rate"] - 0.115) < 1e-4

    top7 = forensics["top_7_field_1_to_15pc_forensics"]
    assert len(top7) == 7
    n_future_converging = sum(
        1 for p in top7
        if p["raw_McMillan17"]["d_min_fwd_pc"] < p["raw_McMillan17"]["d_min_bwd_pc"]
        or p["forced_common_McMillan17"]["d_min_fwd_pc"] < p["forced_common_McMillan17"]["d_min_bwd_pc"]
    )
    assert n_future_converging == 4

    # ------------------------------------------------------------------
    # 8. Crisp verification report
    # ------------------------------------------------------------------
    print("GAIA DR4 METAL-POOR HALO ULTRA-WIDE SIBLINGS (1-15 pc) — VERIFICATION REPORT")
    print("=" * 76)
    print(f"Sample funnel       : {funnel['total_rv_stars_scanned']:,} RV -> {funnel['total_quality_6d_stars']:,} clean 6D -> {funnel['core_mp_halo_total']:,} MP halo ({n_halo:,} field)")
    print(f"GC dominance        : {funnel['exact_6d_in_gc']}/{funnel['exact_6d_raw_total']} ({100*gc_frac_exact:.2f}%) exact-6D; {funnel['proj_plx_in_gc']}/{funnel['proj_plx_raw_total']} ({100*gc_frac_proj:.2f}%) proj-plx")
    print(f"Parallax inflation  : 8/8 (100%) field exact-6D s_3D>=1 pc pairs have s_proj={min_sproj_exact:.4f}-{max_sproj_exact:.3f} pc (0 at s_proj>=1 pc vs {shuf_1_15['null_mean']:.2f}+/-{shuf_1_15['null_std']:.2f} null)")
    print(f"5-model field (64)  : M2={model_counts.get('M2',0)}, M1={model_counts['M1']} (22 published + 4 blended NSS), M4={model_counts['M4']} (33/33 s_proj>=1 pc at d>={min_d_wide_kpc:.2f} kpc, |b|<={max_abs_b_wide:.2f} deg)")
    print(f"Direct spectroscopy : {spec_arch['total_clean_mp_spectra']:,} clean [Fe/H]<-1.0 spectra across 4 archives -> 0 field halo pairs")
    print(f"Chemical-twin test  : {k_1_15}/{n_1_15} ({100*k_1_15/n_1_15:.1f}%) vs 329/1530 ({100*329/1530:.1f}%) random halo (Fisher p={p_fisher_mh:.5f}); GC HR twins {100*galah_gc_frac:.1f}%/{100*apogee_gc_frac:.1f}% vs {100*rand_ext_frac:.1f}%")
    print(f"95% CL upper limits : C_M2={100*c_all:.1f}% (N_eff={n_eff_all:,.1f}; d<1 kpc {100*inj['local_d_lt_1kpc_1_to_15pc']['m2_5model_completeness_any_s1']:.1f}%) -> f_pair<{f_pair_95:.2e}, f_star<{f_star_95:.2e}")
    print(f"  by separation bin : 1-3 pc < {sep_limits['1-3']:.2e} | 3-7 pc < {sep_limits['3-7']:.2e} | 7-15 pc < {sep_limits['7-15']:.2e}")
    print(f"Blind challenge     : ROC-AUC={b_auc:.4f}, TPR={b_tp}/30 ({100*b_tp/30:.1f}%), FPR={b_fp}/30 (0.0%), 4/4 impostor classes 100% rejected")
    print(f"Real-sky controls   : ROC-AUC={r_auc_full:.4f}, TPR={r_tp_full}/15 ({100*r_tp_full/15:.1f}%), FPR={r_fp_full}/25 (0.0%), tpr_gap={tpr_gap:+.4f}, intr_AUC={r_auc_intr:.4f}")
    print(f"Invariance & checks : 6-fold leakage delta=0.0, 0/64 perturbation flips, 0/1530 random FPs, 77/103 GC M3, 4/7 top wide converge in +t")
    print(f"DR4 rv_chisq FP     : {100*rv_cal['per_star_rv_chisq_p_lt_001_rate']:.1f}% per-star ({100*rv_cal['pair_either_rv_chisq_p_lt_001_rate']:.1f}% per-pair) vs {100*rv_cal['pair_either_rv_renormalised_gof_gt_4_rate']:.1f}% rv_renormalised_gof>4")
    print("ALL ASSERTIONS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
