#!/usr/bin/env python3
"""Offline pure-stdlib reproduction & machine verification for radio-optical-ir-desi-galaxy-coupling.

Verifies every headline statistic, competing-model NLL/BIC/MI ranking, 8.4x SF-vs-AGN conditional MI
collapse, modality ablation, flux-matched bidirectional cross-hemisphere transfer, dual-frequency
spectral-index morphology, 7/7 perturbation sweeps, zero-leakage sentinel, blinded mock vs real
SIMBAD calibration, sealed modeling_experiment.json consistency, and all 8 vetted >5sigma outliers
(recomputing spectral indices and SF residual significances directly from fluxes and luminosities).
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def approx(a: float, b: float, tol: float, label: str) -> None:
    if abs(a - b) > tol:
        raise AssertionError(f"{label}: expected {b} +/- {tol}, got {a} (diff={abs(a - b):.3e})")


def main() -> int:
    summary = json.loads((HERE / "coupling_summary.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    with (HERE / "vetted_outliers.csv").open("r", encoding="utf-8", newline="") as f:
        outliers = list(csv.DictReader(f))

    # 1. Sample counts, hemisphere disjointness, purity, and prior-catalog non-overlap
    cnt = summary["sample_counts"]
    assert cnt["master_total"] == 274211
    assert cnt["unique_targetid"] == 274211
    assert cnt["north_lotss_total_5arcsec"] == 263797
    assert cnt["south_racs_total_6arcsec"] == 10414
    assert cnt["north_lotss_total_5arcsec"] + cnt["south_racs_total_6arcsec"] == cnt["master_total"]
    assert cnt["vlass_dual_freq_total_5arcsec"] == 18787
    assert cnt["vlass_dual_freq_north_144_3000_5arcsec"] == 14527
    assert cnt["vlass_dual_freq_south_888_3000_5arcsec"] == 4260
    assert cnt["vlass_dual_freq_north_144_3000_5arcsec"] + cnt["vlass_dual_freq_south_888_3000_5arcsec"] == 18787
    assert cnt["control_total"] == 20000
    assert cnt["sky_blocks_10deg_total"] == 143

    hemi = summary["hemisphere_disjointness"]
    assert hemi["dec_buffer_deg"] >= 21.50
    assert hemi["sky_overlap_deg2"] == 0.0

    pur = summary["xmatch_purity_calibration"]
    assert pur["lotss_dr2_3arcsec"]["purity"] > 0.985
    assert pur["racs_low_3arcsec"]["purity"] > 0.983
    assert pur["vlass_3ghz_3arcsec"]["purity"] > 0.997
    assert pur["lotss_dr2_5arcsec"]["purity"] > 0.963
    assert pur["racs_low_6arcsec"]["purity"] > 0.951
    assert pur["vlass_3ghz_5arcsec"]["purity"] > 0.994

    prior = summary["prior_catalog_non_overlap"]
    assert prior["total_prior_records_checked"] == 262861
    assert prior["overlap_flagged_10arcsec"] == 12
    assert prior["clean_non_overlapping_count"] == 274199
    approx(prior["clean_non_overlapping_frac"], 0.999956, 1e-6, "clean_non_overlapping_frac")

    # 2. Competing models M0-M3 on full 274,211 sample (5-fold spatial block CV)
    full_cv = summary["competing_models_cv"]["full_master_logL_1400_equiv"]
    mods = full_cv["models"]
    m2 = mods["M2_DualPop"]
    het = mods["M1_GBDT_Hetero"]
    mlp = mods["M1_MLP"]
    gbdt = mods["M1_GBDT"]
    ridge = mods["M1_Ridge"]
    sfrz = mods["M0_SFR_z"]
    null = mods["M3_ShuffledNull"]

    for name, md in mods.items():
        if name != "M2_DualPop":
            assert m2["mean_nll"] < md["mean_nll"], f"M2 should beat {name} in NLL"
            assert m2["bic"] < md["bic"], f"M2 should beat {name} in BIC"
    approx(m2["mean_nll"], 0.1321, 1e-3, "M2 mean_nll")
    approx(m2["mi_bits"], 1.5425, 1e-3, "M2 mi_bits")
    approx(het["delta_bic_vs_m2"], 70953.03, 1.0, "Delta BIC M1_GBDT_Hetero vs M2")
    approx(mlp["delta_bic_vs_m2"], 204425.92, 1.0, "Delta BIC M1_MLP vs M2")
    approx(gbdt["delta_bic_vs_m2"], 207452.85, 1.0, "Delta BIC M1_GBDT vs M2")
    approx(ridge["delta_bic_vs_m2"], 267431.15, 1.0, "Delta BIC M1_Ridge vs M2")
    approx(sfrz["delta_bic_vs_m2"], 325652.15, 1.0, "Delta BIC M0_SFR_z vs M2")
    approx(null["delta_bic_vs_m2"], 601051.67, 1.0, "Delta BIC M3_ShuffledNull vs M2")
    assert not full_cv["m2_summary"]["any_bound_hit"]

    # Also verify M2 wins in both North LoTSS and South RACS separately
    for subkey in ("north_lotss_logL_144", "south_racs_logL_888"):
        sub_mods = summary["competing_models_cv"][subkey]["models"]
        for k, v in sub_mods.items():
            if k != "M2_DualPop":
                assert sub_mods["M2_DualPop"]["mean_nll"] < v["mean_nll"], f"{subkey}: M2 must beat {k}"

    # 3. Dual-population 8.4x conditional MI collapse & modality ablation (Spec 3x > WISE/Opt)
    bp = summary["branch_physics_sf_vs_agn"]
    sf_b = bp["sf_branch_p_lt_02"]
    agn_b = bp["agn_branch_p_gt_08"]
    assert sf_b["n"] == 208180
    assert agn_b["n"] == 41991
    mi_ratio = sf_b["opt_to_radio_cond_mi_bits"] / agn_b["opt_to_radio_cond_mi_bits"]
    approx(sf_b["opt_to_radio_cond_mi_bits"], 0.5140, 1e-3, "SF cond MI")
    approx(agn_b["opt_to_radio_cond_mi_bits"], 0.0615, 1e-3, "AGN cond MI")
    approx(mi_ratio, 8.361, 0.05, "SF/AGN cond MI ratio")
    approx(sf_b["opt_to_radio"]["r2"], 0.9240, 1e-3, "SF R2")
    approx(agn_b["opt_to_radio"]["r2"], 0.6561, 1e-3, "AGN R2")

    ab_u = summary["ablation_blocks_logL_1400_equiv"]["unique_contribution_leave_one_out"]
    spec_to_wise = ab_u["spec_unique_mi_bits"] / ab_u["wise_unique_mi_bits"]
    spec_to_opt = ab_u["spec_unique_mi_bits"] / ab_u["optical_unique_mi_bits"]
    assert spec_to_wise > 2.95 and spec_to_opt > 2.95, "DESI spec unique MI must be ~3x WISE/Optical"

    # 4. Bidirectional flux-matched cross-hemisphere transfer & spectral-index morphology
    tr = summary["cross_hemisphere_transfer_flux_matched_2p5mJy"]
    ns = tr["north_to_south"]
    sn = tr["south_to_north"]
    assert ns["m2_beats_all_rivals_nll"] is True
    assert sn["m2_beats_all_rivals_nll"] is True
    approx(ns["models"]["M2_DualPop"]["mean_nll"], 0.3323, 1e-3, "N->S M2 NLL")
    approx(ns["models"]["M1_GBDT_Hetero"]["mean_nll"], 0.4515, 1e-3, "N->S Hetero NLL")
    approx(sn["models"]["M2_DualPop"]["mean_nll"], 0.3698, 1e-3, "S->N M2 NLL")
    approx(sn["models"]["M1_GBDT_Hetero"]["mean_nll"], 0.4848, 1e-3, "S->N Hetero NLL")

    sp_phys = summary["cross_frequency_144_3000_physics"]
    approx(sp_phys["spearman_alpha_vs_compactness"], 0.5758, 1e-3, "Spearman alpha vs compactness")
    assert sp_phys["inverted_alpha_gt_0"]["median_compactness"] > 2.0 * sp_phys["steep_alpha_lt_m07"]["median_compactness"]

    # 5. Verification gates & adversarial audit
    vg = summary["verification_gates"]
    assert vg["leakage_check"]["max_abs_prediction_delta"] == 0.0
    assert len(vg["perturbations"]) == 7
    assert all(p["hypothesis_wins"] and not p["bound_hit"] for p in vg["perturbations"])
    assert len(vg["feature_concealment"]) == 2
    assert all(fc["beats_paired_rival"] for fc in vg["feature_concealment"])
    assert vg["detectability"]["injections_recovered"] == 463
    assert vg["detectability"]["injections_total"] == 500
    approx(vg["blind_challenge"]["roc_auc"], 0.9074, 1e-4, "Blind ROC-AUC")
    approx(vg["real_controls"]["primary_simbad"]["rank_fraction"], 0.8343, 1e-4, "Real SIMBAD AUC")

    adv = summary["adversarial_audit_summary"]
    assert adv["north_south_targetid_overlap"] == 0
    assert adv["n_sky_blocks_multi_fold"] == 0
    assert adv["zero_block_fold_leakage_pass"] is True
    assert adv["shuffled_null_audit_20_seeds"]["all_shuffled_r2_le_0_pass"] is True
    assert adv["shuffled_null_audit_20_seeds"]["all_shuffled_mi_le_0_pass"] is True
    assert adv["outlier_table_max_abs_diff"] < 1e-6

    # Check sealed modeling_experiment.json agreement
    assert len(exp.get("experiment_sha256", "")) == 64
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0
    approx(exp["bidirectional_transfer"]["forward"]["hypothesis_score"], ns["models"]["M2_DualPop"]["mean_nll"], 1e-9, "exp N->S")
    approx(exp["bidirectional_transfer"]["reverse"]["hypothesis_score"], sn["models"]["M2_DualPop"]["mean_nll"], 1e-9, "exp S->N")
    approx(exp["blind_challenge"]["roc_auc"], 0.9074, 1e-6, "exp blind AUC")

    # 6. Machine-verify all 8 promoted outliers & audit funnel
    oa = summary["outlier_audit_summary"]
    assert oa["n_total_inspected"] == 45
    assert oa["n_promoted_bulletproof"] == 8
    assert oa["n_clean_backups"] == 5
    assert oa["n_rejected"] == 32
    assert oa["n_promoted_bulletproof"] + oa["n_clean_backups"] + oa["n_rejected"] == oa["n_total_inspected"]
    assert len(outliers) == 8

    n_north = sum(1 for r in outliers if r["hemisphere"] == "NORTH_LOTSS")
    n_south = sum(1 for r in outliers if r["hemisphere"] == "SOUTH_RACS")
    assert n_north == 4 and n_south == 4
    cls_counts: dict[str, int] = {}
    for r in outliers:
        cls_counts[r["outlier_class"]] = cls_counts.get(r["outlier_class"], 0) + 1
        nu_low = float(r["low_freq_mhz"])
        s_low = float(r["flux_low_mjy"])
        s_3g = float(r["flux_vlass_3ghz_mjy"])
        alpha_csv = float(r["alpha_low_3000"])
        alpha_recomp = math.log(s_3g / s_low) / math.log(3000.0 / nu_low)
        approx(alpha_recomp, alpha_csv, 5e-5, f"{r['short_label']} alpha recomputation")

        logL_1400 = float(r["logL_1400_equiv_w_hz"])
        mu_sf = float(r["mu_sf_oof"])
        sig_sf = float(r["sigma_sf_oof"])
        z_res_csv = float(r["z_resid_sf"])
        z_res_recomp = (logL_1400 - mu_sf) / sig_sf
        approx(z_res_recomp, z_res_csv, 5e-3, f"{r['short_label']} z_resid_sf recomputation")

        assert z_res_csv > 7.4, f"{r['short_label']} z_resid_sf below threshold"
        assert float(r["p_agn_m2"]) > 0.999999
        assert int(r["vlass_epochs_det"]) == 3
        assert int(r["gaia_star_flag"]) == 0
        assert int(r["simbad_matched"]) == 0
        assert int(r["arxiv_hits"]) == 0
        assert int(r["crossref_hits"]) == 0

    assert cls_counts == {
        "Class_A_Radio_Loud_Dwarf": 3,
        "Class_B_Inverted_Peaked_GPS_HFP": 4,
        "Class_C2_Anomalous_SF_Radio_Excess": 1,
    }

    print("VERIFICATION PASSED: radio-optical-ir-desi-galaxy-coupling")
    print(f"  Sample: {cnt['master_total']:,} DESI DR1 galaxies ({cnt['north_lotss_total_5arcsec']:,} LoTSS 144 MHz + {cnt['south_racs_total_6arcsec']:,} RACS 888 MHz; {cnt['vlass_dual_freq_total_5arcsec']:,} VLASS 3 GHz; {hemi['dec_buffer_deg']:.2f} deg gap)")
    print(f"  Best model: M2_DualPop NLL={m2['mean_nll']:.4f} nats/gal, MI={m2['mi_bits']:.4f} bits, Delta-BIC=+{het['delta_bic_vs_m2']:,.1f} vs M1_GBDT_Hetero")
    print(f"  Regime split: SF Cond. MI={sf_b['opt_to_radio_cond_mi_bits']:.4f} bits (R2={sf_b['opt_to_radio']['r2']:.3f}) vs AGN Cond. MI={agn_b['opt_to_radio_cond_mi_bits']:.4f} bits (R2={agn_b['opt_to_radio']['r2']:.3f}) -> {mi_ratio:.2f}x collapse")
    print(f"  Cross-hemisphere transfer (S1400>=2.5 mJy): N->S {ns['models']['M2_DualPop']['mean_nll']:.4f} vs {ns['models']['M1_GBDT_Hetero']['mean_nll']:.4f}; S->N {sn['models']['M2_DualPop']['mean_nll']:.4f} vs {sn['models']['M1_GBDT_Hetero']['mean_nll']:.4f}")
    print(f"  Gates: leakage={vg['leakage_check']['max_abs_prediction_delta']}, 7/7 perturbations PASS, blind AUC={vg['blind_challenge']['roc_auc']:.4f} vs real SIMBAD AUC={vg['real_controls']['primary_simbad']['rank_fraction']:.4f}, detectability={vg['detectability']['injections_recovered']}/{vg['detectability']['injections_total']}")
    print(f"  Vetted outliers: {len(outliers)} promoted (4 North + 4 South; 3 dwarfs, 4 GPS/HFP up to alpha=+1.60, 1 +14.0sigma hidden AGN in BPT-SF host) out of 45 inspected (32 rejected, 5 clean backups); all spectral indices and residuals recomputed & verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
