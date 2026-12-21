#!/usr/bin/env python3
"""Offline pure-Python-3-stdlib verification script for:
TESS Cycle 7-8 (Sectors 87-109) Kilonova Search Across 228 Unsearched GLADE+ Galaxies.

Zero third-party imports, zero network calls. Recomputes and cross-checks every
published table, exposure total, 90-cell real-pixel injection efficiency grid,
volumetric kilonova rate upper limit (90% and 95% CL), 56-case blind challenge
confusion matrix, 41 real-sky controls, 27-fold sentinel leakage audit, and
cryptographically sealed modeling_experiment.json / modeling_audit_receipt.json.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent


def load_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_json(name: str) -> dict:
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def main() -> int:
    sectors = load_csv("survey_sectors_272.csv")
    triggers = load_csv("priority_triggers_17.csv")
    eff_cells = load_csv("efficiency_grid_90cells.csv")
    vr = load_json("volumetric_rates_summary.json")
    bc = load_json("blind_and_controls_summary.json")
    me = load_json("modeling_experiment.json")
    rec = load_json("modeling_audit_receipt.json")

    # 1. Verify survey exposure & sample geometry from survey_sectors_272.csv
    assert len(sectors) == 272, f"Expected 272 on-chip galaxy-sectors, got {len(sectors)}"
    uniq_galaxies: dict[str, dict[str, str]] = {}
    sector_nums: set[int] = set()
    for row in sectors:
        uniq_galaxies[row["galaxy_id"]] = row
        sector_nums.add(int(row["sector"]))

    n_unique = len(uniq_galaxies)
    assert n_unique == 228, f"Expected 228 unique on-chip galaxies, got {n_unique}"
    assert min(sector_nums) == 87 and max(sector_nums) == 109 and len(sector_nums) == 23

    clean_days = sum(float(r["clean_days_2h"]) for r in sectors)
    gal_yr = clean_days / 365.25
    raw_mweg_yr = sum(float(r["mweg_yr"]) for r in sectors)
    sum_lk_onchip = sum(float(r["l_k_mweg"]) for r in uniq_galaxies.values())
    n_stage1_triggers = sum(int(r["n_triggers"]) for r in sectors)
    med_depth_2h = statistics.median(float(r["depth_5sig_2h"]) for r in sectors)
    med_depth_4h = statistics.median(float(r["depth_5sig_4h"]) for r in sectors)
    d_min = min(float(r["dist_mpc"]) for r in uniq_galaxies.values())
    d_max = max(float(r["dist_mpc"]) for r in uniq_galaxies.values())

    assert abs(clean_days - 6498.83) < 0.25, f"clean_days mismatch: {clean_days}"
    assert abs(gal_yr - vr["survey_exposure_summary"]["total_clean_galaxy_sector_years"]) < 0.01
    assert abs(raw_mweg_yr - vr["survey_exposure_summary"]["raw_mweg_yr_clean2h"]) < 0.02
    assert abs(raw_mweg_yr - me["survey_scope"]["raw_mweg_yr"]) < 0.02
    assert n_stage1_triggers == 147 == bc["live_survey_triggers"]["n_stage1_triggers"]
    assert abs(med_depth_4h - vr["survey_exposure_summary"]["survey_depth_5sig_4h_quantiles"]["median"]) < 0.01

    # 2. Verify zero-overlap guard
    zov = bc["zero_overlap_guard"]
    assert zov["passed"] is True
    assert zov["name_overlaps"] == 0
    assert zov["hosts_within_60arcsec"] == 0
    assert zov["hosts_within_120arcsec"] == 0
    assert zov["prior_excluded_coord_hosts"] == 1893
    assert abs(zov["min_sep_any_excluded_host_arcsec"] - 170.6) < 0.1

    # 3. Verify 17 priority / Delta-BIC_M3 > 0 adversarial trigger vetoes
    assert len(triggers) == 17
    n_prio = sum(1 for t in triggers if t["is_median_plane_priority"] == "True")
    n_pos_dbic = sum(1 for t in triggers if t["is_positive_delta_bic_m3"] == "True")
    n_surv = sum(1 for t in triggers if t["survives_as_kilonova"] == "True")
    assert n_prio == 7, f"Expected 7 median-plane priority triggers, got {n_prio}"
    assert n_pos_dbic == 11, f"Expected 11 Delta-BIC_M3 > 0 triggers, got {n_pos_dbic}"
    assert n_surv == 0 == me["survey_scope"]["n_final_kilonova_survivors"]
    trig_by_id = {t["trigger_id"]: t for t in triggers}
    assert trig_by_id["G38C_221_S091_T01"]["best_model"] == "M1"
    assert abs(float(trig_by_id["G38C_221_S091_T01"]["delta_bic_m3"]) - (-88.78)) < 0.01
    assert trig_by_id["G38C_221_S091_T01"]["sector_edge_flag"] == "True"
    assert abs(float(trig_by_id["G38C_020_S107_T01"]["ctrl_max_abs_snr"]) - 50.30) < 0.1
    assert "KNOWN_AGN_35AS" in trig_by_id["G38C_201_S106_T01"]["optical_veto_flags"]
    assert len(me["top_forensic_triggers"]) == 17
    for mt in me["top_forensic_triggers"]:
        row = trig_by_id[mt["trigger_id"]]
        assert mt["survives"] is False
        assert row["best_model"] == mt["best_model"]
        assert abs(float(row["delta_bic_m3"]) - float(mt["delta_bic_M3"])) < 0.01

    # 4. Verify 90-cell real-pixel injection efficiency grid (2,160 injections)
    assert len(eff_cells) == 90
    total_inj = sum(int(c["n_injections"]) for c in eff_cells)
    assert total_inj == 2160 == me["detectability"]["injections_total"]
    for c in eff_cells:
        eps_s1 = float(c["eps_pca_cbv_stage1"])
        p_m3 = float(c["p_m3_given_stage1"])
        eps_full = float(c["eps_full_end_to_end"])
        assert abs(eps_full - eps_s1 * p_m3) < 5e-4, f"Cell mismatch: {c}"

    # 5. Recompute and cross-check all 90% & 95% CL volumetric rate upper limits
    n_mweg_gpc3 = float(vr["constants"]["n_MWEG_gpc3"])
    c90 = math.log(10.0)  # 2.302585...
    c95 = math.log(20.0)  # 2.995732...
    assert abs(c90 - float(vr["constants"]["poisson_90cl_numerator"])) < 1e-4
    assert abs(c95 - float(vr["constants"]["poisson_95cl_numerator"])) < 1e-4

    grid_map = {}
    for entry in vr["rate_upper_limits_grid"]:
        key = (entry["morphology"], float(entry["m_abs_peak"]))
        grid_map[key] = entry
        for mode in ("depth_conditioned_end_to_end_M3", "depth_conditioned_stage1_only"):
            blk = entry[mode]
            e_eff = float(blk["eff_mweg_yr"])
            v_eff = float(blk["v_eff_gpc3_yr"])
            assert abs(v_eff - (e_eff / n_mweg_gpc3)) / v_eff < 1e-3
            r90_check = c90 / v_eff
            r95_check = c95 / v_eff
            assert abs(r90_check - float(blk["r90_gpc3_yr"])) / r90_check < 1e-3
            assert abs(r95_check - float(blk["r95_gpc3_yr"])) / r95_check < 1e-3

    # Cross-check modeling_experiment.json rate_bounds against volumetric_rates_summary.json
    regime_lookup = {
        "fiducial_17gfo_M-16.0": ("fiducial_17gfo", -16.0),
        "fiducial_17gfo_M-16.5": ("fiducial_17gfo", -16.5),
        "blue_fast_M-16.0": ("blue_fast", -16.0),
        "red_equatorial_M-16.0": ("red_equatorial", -16.0),
    }
    for rb in me["detectability"]["rate_bounds"]:
        g = grid_map[regime_lookup[rb["regime"]]]["depth_conditioned_end_to_end_M3"]
        assert abs(float(rb["r90_gpc3_yr"]) - float(g["r90_gpc3_yr"])) < 1.0
        assert abs(float(rb["r95_gpc3_yr"]) - float(g["r95_gpc3_yr"])) < 1.0

    hb = vr["headline_benchmarks"]
    assert abs(hb["fiducial_M-16.0_core_15_50_fraction_of_veff"] - 0.8411) < 1e-4
    assert abs(hb["fiducial_M-16.0_outer_50_120_fraction_of_veff"] - 0.1589) < 1e-4
    assert abs(hb["fiducial_M-16.0_core_15_50_fraction_of_veff"] + hb["fiducial_M-16.0_outer_50_120_fraction_of_veff"] - 1.0) < 1e-6
    mk_mult = 10.0 ** (0.4 * (23.55 - 23.40))
    assert abs(mk_mult - float(vr["constants"]["mk2355_rate_multiplier"])) < 1e-3

    # 6. Verify 56-case blind challenge, 41 real controls, sim-vs-real gap, 27 leakage folds
    cm = bc["blind_challenge_56"]["confusion_matrix"]
    assert (cm["TP"], cm["FP"], cm["TN"], cm["FN"]) == (11, 0, 28, 17)
    assert cm["TP"] + cm["FP"] + cm["TN"] + cm["FN"] == 56
    assert abs(cm["precision"] - 1.0) < 1e-6
    assert abs(cm["recall_tpr"] - 11 / 28) < 5e-4
    assert abs(cm["fpr"] - 0.0) < 1e-6
    assert abs(cm["roc_auc"] - 0.96301) < 1e-5
    assert bc["blind_challenge_56"]["commitments_verified"] is True

    rc = bc["real_sky_controls_41"]
    assert rc["total_controls"] == 41
    assert rc["positive_total"] == 16 and rc["positive_wins_et"] == 5
    assert rc["positive_misclassified_as_M3_kn"] == 0
    assert rc["negative_total"] == 25 and rc["negative_m3_false_positives"] == 0

    gap = bc["simulation_vs_real_gap"]
    assert abs(gap["tpr_gap"] - (11 / 28 - 5 / 16)) < 1e-6
    assert abs(gap["fpr_gap"] - 0.0) < 1e-6

    lk = bc["sentinel_leakage_audit"]
    assert lk["folds_checked"] == 27 and lk["max_abs_prediction_delta"] == 0.0
    assert sum(lk["breakdown"].values()) == 27

    # 7. Verify canonical SHA-256 seal on modeling_experiment.json & receipt agreement
    payload = {k: v for k, v in me.items() if k != "experiment_sha256"}
    computed_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    assert computed_sha == me["experiment_sha256"], "modeling_experiment.json SHA-256 mismatch!"
    assert rec["source"]["experiment_sha256"] == computed_sha
    assert rec["run"]["verdict"] == "pass"
    assert rec["outcomes"]["passed"] == 1 and rec["vetoes"] == []
    assert rec["checks"]["leakage_check"]["max_abs_prediction_delta"] == 0.0

    fid16 = hb["fiducial_at2017gfo_M-16.0_depth_M3"]
    fid165 = hb["fiducial_at2017gfo_M-16.5_depth_M3"]
    blue16 = hb["blue_fast_M-16.0_depth_M3"]
    red16 = hb["red_equatorial_M-16.0_depth_M3"]

    print("ALL CHECKS PASSED (offline pure-stdlib verification)")
    print(f"  Survey: {n_unique} unique GLADE+ galaxies ({d_min:.1f}-{d_max:.1f} Mpc, Sum L_K={sum_lk_onchip:.1f} MWEG), "
          f"{len(sectors)} sectors (S87-S109)")
    print(f"  Exposure: {clean_days:.2f} clean gal-days ({gal_yr:.2f} gal-yr), {raw_mweg_yr:.2f} raw MWEG-yr; "
          f"median depth 2h={med_depth_2h:.2f} / 4h={med_depth_4h:.2f} mag")
    print(f"  Zero-overlap guard: 0 overlaps vs {zov['prior_excluded_coord_hosts']} coord + "
          f"{zov['prior_excluded_name_only_hosts']} name-only prior hosts (min sep {zov['min_sep_any_excluded_host_arcsec']:.1f}\")")
    print(f"  Live triggers: {n_stage1_triggers} Stage-1 -> 17 priority/dBIC>0 vetted -> 0 kilonova survivors")
    print(f"  Blind 56-case: TP=11, FP=0, TN=28, FN=17 (prec=100%, FPR=0%, AUC={cm['roc_auc']:.3f}); "
          f"Real controls (41): 5/16 SNe ET, 0/25 FP; 27 leakage folds max_diff=0.0")
    print(f"  Fiducial AT 2017gfo (M=-16.0): E_eff={fid16['eff_mweg_yr']:.3f} MWEG-yr, "
          f"R_90<{fid16['r90_gpc3_yr']/1e6:.2f}e6, R_95<{fid16['r95_gpc3_yr']/1e6:.2f}e6 Gpc^-3 yr^-1 "
          f"(84.1% V_eff from 15-50 Mpc)")
    print(f"  Fiducial (M=-16.5): R_90<{fid165['r90_gpc3_yr']/1e6:.2f}e6; "
          f"Blue-fast (M=-16.0): R_90<{blue16['r90_gpc3_yr']/1e6:.2f}e6; "
          f"Red-eq (M=-16.0): R_90<{red16['r90_gpc3_yr']/1e6:.2f}e6 Gpc^-3 yr^-1")
    print(f"  Modeling audit seal: sha256={computed_sha[:16]}... verdict={rec['run']['verdict']} vetoes={len(rec['vetoes'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
