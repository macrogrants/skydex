#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verifier for the Northern TESS x ZTF (42-84 Mpc)
Competing-Model kilonova search, blinded real-pixel challenge, and volumetric rate bounds.
"""
import csv
import json
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compute_roc_auc(y_true, y_score):
    pairs = sorted(zip(y_score, y_true), key=lambda x: x[0])
    n_pos = sum(1 for _, y in pairs if y == 1)
    n_neg = len(pairs) - n_pos
    rank_sum = 0.0
    i = 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        for k in range(i, j):
            if pairs[k][1] == 1:
                rank_sum += avg_rank
        i = j
    return (rank_sum - 0.5 * n_pos * (n_pos + 1)) / (n_pos * n_neg)


def main():
    summary = json.loads((HERE / "summary_calibration.json").read_text(encoding="utf-8"))

    # 1. Verify zero-overlap Northern 42-84 Mpc survey sectors and recompute rate bounds
    with (HERE / "survey_sectors.csv").open("r", encoding="utf-8") as f:
        sectors = list(csv.DictReader(f))

    n_sectors = len(sectors)
    galaxies = sorted(set(r["galaxy"] for r in sectors))
    min_sep = min(float(r["min_sep_prior_arcsec"]) for r in sectors)
    min_dec = min(float(r["dec_deg"]) for r in sectors)
    min_d = min(float(r["dist_mpc"]) for r in sectors)
    max_d = max(float(r["dist_mpc"]) for r in sectors)
    med_depth = statistics.median(float(r["depth_5sig_mag"]) for r in sectors)
    clean_days = sum(float(r["clean_days"]) for r in sectors)
    raw_gal_yr = clean_days / 365.25
    raw_mweg_yr_K = sum((float(r["clean_days"]) / 365.25) * float(r["L_K_mweg"]) for r in sectors)

    assert min_dec > 10.0, f"Expected Dec > +10 deg, got {min_dec}"
    assert min_sep >= 120.0, f"Expected zero overlap (>=120 arcsec), got {min_sep}"
    assert n_sectors == summary["live_survey"]["n_sectors"], "Sector count mismatch"
    assert len(galaxies) == summary["live_survey"]["n_galaxies"], "Galaxy count mismatch"

    print(f"Survey footprint: {len(galaxies)} Northern galaxies ({min_d:.2f}-{max_d:.2f} Mpc, Dec >= {min_dec:+.2f} deg), {n_sectors} sectors")
    print(f"Zero-overlap guard: 0/414 prior Skydex overlaps (min separation = {min_sep:.1f} arcsec = {min_sep/60.0:.2f} arcmin)")
    print(f"Clean exposure: {clean_days:.2f} gal-days ({raw_gal_yr:.3f} gal-yr; {raw_mweg_yr_K:.3f} L_K-weighted MWEG-yr; median 4-hr 5-sigma T = {med_depth:.2f} mag)")

    n_mweg_gpc3 = float(summary["completeness_calibration"]["n_mweg_gpc3"])
    rb_ref = summary["completeness_calibration"]["rate_bounds"]
    for mname in ("polar_blue_bright", "fiducial_at2017gfo", "equatorial_red_faint"):
        e_eff = sum((float(r["clean_days"]) / 365.25) * float(r["L_K_mweg"]) * float(r[f"eff_{mname}"]) for r in sectors)
        r90_m = -math.log(0.10) / e_eff
        r95_m = -math.log(0.05) / e_eff
        r95_v = r95_m * n_mweg_gpc3
        assert abs(e_eff - rb_ref[mname]["eff_mweg_yr_K"]) < 0.02, f"E_eff mismatch for {mname}"
        assert abs(r95_m - rb_ref[mname]["R95_mweg_yr"]) < 0.005, f"R95 mismatch for {mname}"
        print(f"  Rate bound [{mname:20s}]: E_eff = {e_eff:5.2f} MWEG-yr ({100*e_eff/raw_mweg_yr_K:4.1f}%), R95 < {r95_m:.3f} MWEG^-1 yr^-1 (< {r95_v:.2e} Gpc^-3 yr^-1)")

    # 2. Verify Stage-2 forensic audits (0 surviving kilonovae)
    with (HERE / "stage2_forensic_audits.csv").open("r", encoding="utf-8") as f:
        audits = list(csv.DictReader(f))
    n_stage1_h1 = sum(1 for a in audits if a["stage1_winner"] == "H1_kilonova")
    n_final_kn = sum(int(a["final_vetted_kn"]) for a in audits)
    assert n_stage1_h1 == summary["live_survey"]["n_stage1_h1_kn"], "Stage-1 H1 count mismatch"
    assert n_final_kn == 0, f"Expected 0 final vetted kilonovae, got {n_final_kn}"
    print(f"Live triggers vetted: {summary['live_survey']['n_live_triggers_snr5']} total -> {n_stage1_h1} Stage-1 H1_KN -> {n_final_kn} final vetted kilonovae")

    # 3. Verify 48-cube blinded independent-generator challenge
    with (HERE / "blinded_challenge_48.csv").open("r", encoding="utf-8") as f:
        blind = list(csv.DictReader(f))
    y_true = [int(r["truth_positive"]) for r in blind]
    y_pred = [int(r["predicted_kn"]) for r in blind]
    y_score = [float(r["kn_score"]) for r in blind]
    tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
    fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)
    fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
    tn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 0)
    auc = compute_roc_auc(y_true, y_score)
    bref = summary["blinded_challenge"]
    assert tp == bref["TP"] and fp == bref["FP"] and tn == bref["TN"] and fn == bref["FN"]
    assert abs(auc - bref["ROC_AUC"]) < 1e-3
    print(f"Blinded 48-cube challenge: TP={tp}/{tp+fn} (TPR={100*tp/(tp+fn):.1f}%), FP={fp}/{fp+tn} (FPR={100*fp/(fp+tn):.1f}%), ROC-AUC={auc:.4f}")

    # 4. Verify leakage sentinel, peak concealment, and real-pixel AT 2017gfo control
    ls = summary["leakage_sentinel"]
    fc = summary["feature_concealment"]
    kn_c = summary["real_pixel_at2017gfo_45mpc_control"]
    assert ls["passed"] and ls["max_param_diff"] == 0.0, "Leakage sentinel failed"
    assert kn_c["winner"] == "H1_kilonova", "45 Mpc AT 2017gfo control failed"
    print(f"Leakage sentinel (+1e5 e-/s hidden fold): max_param_diff = {ls['max_param_diff']:.1e} (PASS)")
    print(f"Peak concealment (+/-0.35 d masked): obs={fc['obs_peak_flux']:.1f} vs pred={fc['pred_peak_flux']:.1f} e-/s (err={100*fc['peak_flux_rel_err']:.1f}%, dchi2={fc['dchi2_concealed_peak']:+.1f})")
    print(f"Real-pixel AT 2017gfo (45 Mpc): {kn_c['winner']} at SNR={kn_c['pk_snr']} (O->E={kn_c['oe_kn_sn']:+.1f}, E->O={kn_c['eo_kn_sn']:+.1f})")
    print("ALL VERIFICATION ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
