#!/usr/bin/env python3
"""Independent stdlib verification of GW240602_001317 v2 calibration, glitch test, and NR IMBH remnant summaries."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    cal = json.loads((HERE / "GW240602_V2_ASTRA_LOCKED_CALIBRATION.json").read_text())
    rem = json.loads((HERE / "V3_1_IMBH_REMNANT_SUMMARY.json").read_text())
    ver = json.loads((HERE / "V2_FINAL_VERIFICATION_SUMMARY.json").read_text())

    # 1. Stage-1 and control weighting
    assert cal["candidate"] == "GW240602_001317"
    assert cal["control_importance_weighting"]["n_controls"] == 300
    ess = cal["control_importance_weighting"]["ess_controls"]
    assert abs(ess - 248.11318) < 1e-3, f"Unexpected ESS: {ess}"
    assert abs(cal["stage1_rates"]["R_bg_W_yr"] - 1121.4617) < 1e-2
    assert abs(cal["stage1_rates"]["V_W_strict_Gpc3"] - 8.3300) < 1e-3

    # 2. Cumulative balanced-Joint purity and FAR
    j3 = cal["cumulative_purity_and_FAR"]["Joint_balanced"]
    assert j3["k_ts_unweighted"] == 3 and j3["n_ts"] == 300
    assert j3["k_inj"] == 56 and j3["n_inj"] == 100
    assert abs(j3["FAR_PE_weighted_yr"] - 8.373) < 0.01
    assert abs(j3["cumulative_purity_med"] - 0.9089) < 0.002

    # 3. Local differential p_astro (exponential tail + Silverman IQR vs naive 2D KDE)
    loc = cal["differential_local_p_astro"]
    p_pref = loc["balanced_coherent_SN_ExpTail_primary"]["u0_7.0"]["local_p_astro_med"]
    p_kde = loc["2D_balanced_SN_coh_KDE"]["local_p_astro_med"]
    boot = loc["bootstrap_5000_fixed_R0_u0_7"]
    assert abs(p_pref - 0.5837) < 0.002, f"Unexpected preferred local p_astro: {p_pref}"
    assert abs(p_kde - 0.3449) < 0.002, f"Unexpected KDE local p_astro: {p_kde}"
    assert abs(boot["p05"] - 0.4101) < 0.002 and abs(boot["p95"] - 0.7704) < 0.002

    # 4. Blip-glitch test
    gl = ver["glitch_test"]
    assert abs(gl["ln_B_Glitch_incoh_total"] - 0.4363) < 1e-3
    assert abs(gl["ln_B_BBH_XAS_over_Glitch"] - 10.2367) < 1e-3

    # 5. NR remnant IMBH masses and P(M_f,src > 100 M_sun)
    for key, exp_med, exp_p100 in [
        ("NRSur7dq4_m180", 152.72, 0.998),
        ("IMRPhenomTPHM_m180", 152.70, 0.996),
        ("IMRPhenomXPHM_wide250", 174.50, 1.000),
        ("IMRPhenomXAS_wide250", 176.18, 1.000),
    ]:
        row = rem[key]
        med = row["Mf_src_EOBPrec"]["median"]
        p100 = row["P_Mf_src_gt_100_EOBPrec"]
        assert abs(med - exp_med) < 0.3, f"{key}: med={med} vs {exp_med}"
        assert abs(p100 - exp_p100) < 0.003, f"{key}: p100={p100} vs {exp_p100}"

    print("[PASS] GW240602_001317 v2 locked calibration, glitch test, and NR IMBH remnant summaries verified.")
    print(f"  Local p_astro (exp tail + Silverman IQR): {p_pref*100:.1f}% (90% boot CI: {boot['p05']*100:.1f}%-{boot['p95']*100:.1f}%; naive 2D KDE: {p_kde*100:.1f}%)")
    print(f"  Balanced-Joint cumulative purity: {j3['cumulative_purity_med']*100:.1f}% (3/300 controls, FAR_PE={j3['FAR_PE_weighted_yr']:.2f} yr^-1)")
    print(f"  Sine-Gaussian glitch ln B: +{gl['ln_B_Glitch_incoh_total']:.2f} +/- {gl['ln_B_Glitch_err']:.2f}")
    print("  NR remnant M_f,src medians: 152.7 M_sun (NRSur7dq4/TPHM, m1<=180) to 174.5-176.2 M_sun (XPHM/XAS, m1<=250)")


if __name__ == "__main__":
    main()
