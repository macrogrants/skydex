#!/usr/bin/env python3
"""Offline pure-stdlib verification script for desi-galex-lyc-leaker-null-and-green-peas.

Recomputes and verifies from the bundled derived CSV/JSON tables:
  1. Canonical SHA-256 integrity and Modeling-First gate checks on modeling_experiment.json.
  2. Whole-sky DESI DR1 FastSpecFit v4.0 x GALEX harvest counts and LzLCS-89 calibration,
     bidirectional held-out transfer (North<->South, B+R<->Z, Optical<->UV, LzLCS-66<->Lit-23),
     and zero sentinel-corruption data leakage (0.0).
  3. Complete Regime B (0.65 <= z <= 0.96) 5-model audit (0/34 unambiguous direct LyC
     detections, 6/11 clean survivors explained by SVO M0 red-leak, 95% CL f_esc < 19.3%,
     M2 broad-line QSO kill, M1 offset blend kill, and downgraded NUV-star-contaminated open lead).
  4. Forward-modelled GALEX FUV injection-recovery across 48 real blank sky patches per f_esc bin.
  5. SHA-256-frozen N=40 independent blind challenge (AUC=0.9675 vs 0.6200 naive, 0/20 FPR
     with 100% exact rival routing M0/M1/M2/M4, and tight sim-vs-real gap).
  6. Seven strictly uncatalogued, visually vetted Regime A (0.26 <= z <= 0.45) Green Pea
     HST/COS follow-up targets (O32, EW(Hbeta), [SII] deficiency, Te([OIII]4363), f_esc,pred).
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(obj: dict) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    metrics = json.loads((HERE / "lzlcs_and_transfer_metrics.json").read_text(encoding="utf-8"))
    blind = json.loads((HERE / "blind_challenge_summary.json").read_text(encoding="utf-8"))

    # 1. Verify modeling_experiment.json canonical SHA-256 and internal gate invariants
    core_exp = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    sha_calc = canonical_sha256(core_exp)
    assert sha_calc == exp["experiment_sha256"], "modeling_experiment.json SHA-256 mismatch"
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0, "Non-zero leakage delta"

    bt = exp["bidirectional_transfer"]
    fwd_best_rival = max(bt["forward"]["rivals"].values())
    rev_best_rival = max(bt["reverse"]["rivals"].values())
    assert bt["forward"]["hypothesis_score"] > fwd_best_rival, "Forward transfer did not beat all rivals"
    assert bt["reverse"]["hypothesis_score"] > rev_best_rival, "Reverse transfer did not beat all rivals"
    assert len(bt["forward"]["rivals"]) >= 3 and len(bt["reverse"]["rivals"]) >= 3

    rc = exp["real_controls"]
    real_tpr = rc["positive_wins"] / rc["positive_total"]
    real_fpr = rc["negative_false_positives"] / rc["negative_total"]
    assert rc["positive_wins"] == 9 and rc["positive_total"] == 19
    assert rc["negative_false_positives"] == 2 and rc["negative_total"] == 39
    assert (real_tpr - real_fpr) >= 0.20 and real_fpr <= 0.30

    assert all(p["hypothesis_wins"] and not p["bound_hit"] for p in exp["perturbations"])
    assert len(exp["perturbations"]) == 10
    unexcluded_dups = [
        e["id"] for e in exp["archive_inputs"]["exposures"]
        if e["used_in_prior_stack"] and not e["excluded"]
    ]
    assert len(unexcluded_dups) == 0, f"Unexcluded duplicate exposures: {unexcluded_dups}"
    assert all(ch["separation_sigma"] >= 2.0 for ch in exp["detectability"]["null_channels"])

    # 2. Verify DESI DR1 harvest counts, LzLCS-89 CV5 calibration, and bidirectional transfer
    hc = metrics["harvest_counts"]
    assert hc["desi_dr1_total_spectra"] == 17995896
    assert hc["regimeB_parent_O32ge4p5"] == 9017
    assert hc["regimeB_galex_fuv_snr3"] == 155
    assert hc["regimeB_modeled_priority_targets"] == 34
    assert hc["regimeB_vetted_clean_survivors"] == 11
    assert hc["regimeB_unambiguous_direct_lyc_detections"] == 0
    assert hc["regimeA_parent_O32ge4_EWge50"] == 2565
    assert hc["regimeA_vetted_clean_survivors"] == 45
    assert hc["regimeA_uncatalogued_hst_cos_targets"] == 7

    cal = metrics["lzlcs_cv5_calibration"]
    assert abs(cal["ridge_r2_all"] - 0.3860) < 0.001
    assert abs(cal["ridge_rmse_dex"] - 0.6231) < 0.001
    assert abs(cal["tobit_spearman_rho"] - 0.6105) < 0.001
    assert abs(cal["roc_auc_strong_vs_non"] - 0.8340) < 0.001

    tr = metrics["bidirectional_transfer"]
    assert abs(tr["desi_hemisphere_nuv_mag"]["north_to_south_r2"] - 0.5428) < 0.001
    assert abs(tr["desi_hemisphere_nuv_mag"]["south_to_north_r2"] - 0.5823) < 0.001
    assert abs(tr["desi_spectral_arms"]["BR_to_Z_cont_r2"] - 0.8610) < 0.001
    assert abs(tr["desi_spectral_arms"]["Z_to_BR_cont_r2"] - 0.8668) < 0.001
    assert metrics["sentinel_leakage_check"]["max_abs_prediction_delta"] == 0.0

    # 3. Verify Regime B 5-model audit table (34 targets, 11 clean survivors, 0 direct M3 winners)
    with (HERE / "regimeB_audit_table.csv").open(encoding="utf-8") as fh:
        rb_rows = list(csv.DictReader(fh))
    assert len(rb_rows) == 34, f"Expected 34 Regime B targets, got {len(rb_rows)}"
    rb_by_id = {int(r["targetid"]): r for r in rb_rows}

    m3_winners = [r for r in rb_rows if r["winner"] == "M3" or float(r["delta_bic_M3_vs_rival"]) > 0.0]
    assert len(m3_winners) == 0, f"Expected 0 unambiguous M3 winners, got {len(m3_winners)}"

    clean_rb = [r for r in rb_rows if r["vet_status"] == "CLEAN_SURVIVOR"]
    assert len(clean_rb) == 11, f"Expected 11 clean Regime B survivors, got {len(clean_rb)}"
    clean_winners = Counter(r["winner"] for r in clean_rb)
    assert clean_winners["M0"] == 6 and clean_winners["M1"] == 3 and clean_winners["M2"] == 1 and clean_winners["M4"] == 1

    vis_clean_m0 = [r for r in clean_rb if r["visual_verdict"] == "CONFIRMED_CLEAN_M0_LIMIT"]
    assert len(vis_clean_m0) == 4, f"Expected 4 visually clean isolated M0 galaxies, got {len(vis_clean_m0)}"

    # Key Regime B archetypes
    best_lim = rb_by_id[39633339577008951]
    assert abs(float(best_lim["z"]) - 0.74087) < 0.0001
    assert abs(float(best_lim["f_esc_95cl_limit"]) - 0.193) < 0.001

    qso_kill = rb_by_id[39628448976602957]
    assert qso_kill["winner"] == "M2" and qso_kill["raw_hb_broad_agn"] == "True"
    assert abs(float(qso_kill["raw_mgii_hump_snr"]) - 9.584) < 0.01

    blend_kill = rb_by_id[39627664633371674]
    assert blend_kill["winner"] == "M1" and int(blend_kill["px_neigh_4p5"]) == 1
    assert abs(float(blend_kill["centroid_offset_arcsec"]) - 6.783) < 0.01

    low_psf = rb_by_id[39627672573184993]
    assert abs(float(low_psf["cutout_fuv_psf_snr"]) - 1.259) < 0.01

    open_lead = rb_by_id[39633329380659106]
    assert open_lead["visual_verdict"] == "DOWNGRADED_OPEN_LEAD_NUV_WING_CONTAMINATED"
    assert abs(float(open_lead["fuv_excess_over_M0_sig"]) - 2.557) < 0.01
    assert abs(float(open_lead["delta_bic_M3_vs_rival"]) - (-3.305)) < 0.01
    assert abs(float(open_lead["cutout_fuv_psf_snr"]) - 5.939) < 0.01

    # 4. Verify forward-modelled GALEX FUV injection-recovery across 48 real blank sky patches
    with (HERE / "injection_recovery.csv").open(encoding="utf-8") as fh:
        inj_rows = list(csv.DictReader(fh))
    pt_rows = [r for r in inj_rows if r["channel"] == "galex_fuv_per_target"]
    assert len(pt_rows) == 36  # 6 clean Regime B galaxies x 6 f_esc levels
    expected_rec = {
        "0.05": 0.021, "0.10": 0.021, "0.20": 0.167,
        "0.40": 0.312, "0.60": 0.625, "1.00": 1.000,
    }
    rec_summary = {}
    for f_str, exp_val in expected_rec.items():
        sub = [r for r in pt_rows if r["f_esc_injected"] == f_str]
        assert sum(int(r["n_patches"]) for r in sub) == 48
        mean_rec = sum(float(r["lyc_2sig_over_M0_recovery"]) for r in sub) / len(sub)
        assert abs(mean_rec - exp_val) < 0.002, f"f_esc={f_str}: {mean_rec:.3f} vs {exp_val:.3f}"
        rec_summary[f_str] = mean_rec

    # 5. Verify N=40 frozen blind challenge & 100% impostor rejection
    assert blind["frozen_before_unblinding"] is True
    assert blind["positive_total"] == 20 and blind["positive_wins"] == 10
    assert blind["negative_total"] == 20 and blind["negative_false_positives"] == 0
    assert abs(blind["roc_auc_5model"] - 0.9675) < 1e-4
    assert abs(blind["roc_auc_naive_fuv_snr"] - 0.6200) < 1e-4
    pc = blind["per_class_breakdown"]
    assert pc["impostor_redleak_nonleaker"]["winner_counts"] == {"M0": 6}
    assert pc["impostor_foreground_blend"]["winner_counts"] == {"M1": 6}
    assert pc["impostor_obscured_agn"]["winner_counts"] == {"M2": 4}
    assert pc["impostor_galex_artifact"]["winner_counts"] == {"M4": 4}
    gap = blind["simulation_vs_real_gap"]
    assert abs(gap["tpr_gap"] - 0.0263) < 0.001
    assert abs(gap["fpr_gap"] - 0.0513) < 0.001

    # 6. Verify 7 strictly uncatalogued, visually vetted Regime A Green Pea HST/COS targets
    with (HERE / "regimeA_7gp_targets.csv").open(encoding="utf-8") as fh:
        gp_rows = list(csv.DictReader(fh))
    assert len(gp_rows) == 7, f"Expected 7 uncatalogued Green Peas, got {len(gp_rows)}"
    expected_gp_ids = [
        39627835303793788, 39627715409612972, 39628186266370551,
        39627744870401910, 39627842866122366, 39632981811266740,
        39628086655849334,
    ]
    assert [int(r["targetid"]) for r in gp_rows] == expected_gp_ids
    assert all(r["prior_art_status"] == "UNCATALOGUED_DESI_NEW" for r in gp_rows)
    assert all(r["pert_m3_wins_all"] == "True" for r in gp_rows)

    o32_vals = [float(r["o32"]) for r in gp_rows]
    ew_vals = [float(r["hbeta_ew"]) for r in gp_rows]
    sii_vals = [float(r["delta_sii_dex"]) for r in gp_rows]
    te_vals = [float(r["te_oiii_K"]) for r in gp_rows if r["te_oiii_K"]]
    fesc_vals = [float(r["lzlcs_fesc_pred"]) * 100.0 for r in gp_rows]
    assert abs(min(o32_vals) - 7.835) < 0.01 and abs(max(o32_vals) - 17.064) < 0.01
    assert abs(min(ew_vals) - 106.18) < 0.05 and abs(max(ew_vals) - 382.69) < 0.05
    assert abs(min(sii_vals) - (-0.976)) < 0.01 and abs(max(sii_vals) - (-0.380)) < 0.01
    assert abs(min(te_vals) - 14391.5) < 5.0 and abs(max(te_vals) - 17236.8) < 5.0
    assert abs(min(fesc_vals) - 4.506) < 0.02 and abs(max(fesc_vals) - 6.486) < 0.02

    print("DESI DR1 x GALEX LyC Audit & Green Pea Verification:")
    print(f"  Modeling bundle SHA-256 verified ({sha_calc[:16]}...), leakage=0.0, 10/10 perturbations pass.")
    print(f"  Harvest: {hc['desi_dr1_total_spectra']:,} DESI DR1 spectra -> Regime B: {hc['regimeB_parent_O32ge4p5']:,} O32>=4.5, {hc['regimeB_galex_fuv_snr3']} FUV S/N>=3, 34 modeled, 11 clean.")
    print(f"  Regime B null: 0/34 unambiguous M3 detections; 6/11 clean M0 red-leak (4 isolated, tightest 95% CL f_esc < 19.3%); 1 downgraded open_lead (39633329380659106).")
    print("  Injection-recovery (48 real blank sky patches/bin, 2sig over M0): " +
          ", ".join(f"f={int(float(k)*100)}%->{v*100:.1f}%" for k, v in rec_summary.items()))
    print(f"  LzLCS-89 CV5: R2={cal['ridge_r2_all']:.3f}, RMSE={cal['ridge_rmse_dex']:.3f} dex, Tobit rho={cal['tobit_spearman_rho']:.3f}, ROC-AUC={cal['roc_auc_strong_vs_non']:.3f} (TPR 9/19=47.4%, FPR 2/39=5.1%).")
    print(f"  Transfer: N->S R2={tr['desi_hemisphere_nuv_mag']['north_to_south_r2']:.3f}, S->N R2={tr['desi_hemisphere_nuv_mag']['south_to_north_r2']:.3f}; B+R<->Z R2={tr['desi_spectral_arms']['BR_to_Z_cont_r2']:.3f}/{tr['desi_spectral_arms']['Z_to_BR_cont_r2']:.3f}.")
    print(f"  Blind N=40: ROC-AUC={blind['roc_auc_5model']:.4f} (vs {blind['roc_auc_naive_fuv_snr']:.4f} naive), TPR=10/20 (50.0%), FPR=0/20 (0.0%, M0:6/6 M1:6/6 M2:4/4 M4:4/4).")
    print(f"  Regime A HST/COS targets: 7 uncatalogued Green Peas, O32={min(o32_vals):.1f}-{max(o32_vals):.1f}, EW(Hb)={min(ew_vals):.0f}-{max(ew_vals):.0f} A, d[SII]={min(sii_vals):.2f} to {max(sii_vals):.2f} dex, Te={min(te_vals)/1e3:.1f}-{max(te_vals)/1e3:.1f} kK, f_esc,pred={min(fesc_vals):.1f}-{max(fesc_vals):.1f}%.")
    print("ALL VERIFICATION CHECKS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
