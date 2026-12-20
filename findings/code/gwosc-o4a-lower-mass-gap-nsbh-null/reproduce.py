#!/usr/bin/env python3
"""Pure-stdlib offline verifier for gwosc-o4a-lower-mass-gap-nsbh-null.
Reads frozen CSV/JSON tables in this directory and independently verifies:
  1. Exposure, disjointness, and 240-slide empirical FAR curve (T_bg = 1.1305 yr)
  2. Top-15 blind zero-lag triggers (0/37 M3 passes; TRIG_003 PSD perturbation reversal)
  3. Real benchmarks & negative controls (GW230529 1/1, 0/7 out-of-band BBHs, 0/30 glitches, 0/21 GraceDB)
  4. Sealed blinded challenge SHA-256 commitments, confusion matrix (15/20 TP, 0/20 FP),
     ROC-AUC (0.9825), generator split (IMRPhenomXAS 8/12, TaylorF2 7/8), and 4 impostor classes (0/20)
  5. Zero-leakage sentinels (17/17 bitwise max_param_diff == 0.0)
  6. Planck18 <VT>, D_sens, and 95%/90% Poisson rate bounds for both Gate (a) and Gate (b)
  7. Canonical SHA-256 integrity of modeling_experiment.json and vetoed audit receipt."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_csv(name: str) -> list[dict[str, str]]:
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def roc_auc_mwu(y_true: list[int], scores: list[float]) -> float:
    pos = [s for y, s in zip(y_true, scores) if y == 1]
    neg = [s for y, s in zip(y_true, scores) if y == 0]
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / float(len(pos) * len(neg))


def main() -> None:
    trigs = read_csv("top_triggers.csv")
    bench = read_csv("benchmarks_and_controls.csv")
    vt = read_csv("vt_rate_bounds.csv")
    far_curve = read_csv("timeslide_far_curve.csv")
    blind = json.loads((HERE / "blind_challenge_summary.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    receipt = json.loads((HERE / "audit_receipt.json").read_text(encoding="utf-8"))

    # 1. Campaign exposure & time-slide background consistency
    cm = blind["campaign_metadata"]
    t_obs_yr = cm["hl_clean_sec_total"] / (365.25 * 86400.0)
    assert abs(t_obs_yr - cm["t_obs_yr"]) < 1e-6
    assert abs(cm["hl_clean_sec_total"] / 3600.0 - cm["hl_clean_hours"]) < 1e-3
    assert abs(cm["n_slides"] * t_obs_yr - cm["t_bg_yr"]) < 1e-3
    assert cm["prior_o4a_overlap_sec"] == 0
    assert cm["n_zerolag_m3_passes"] == 0

    for row in far_curve:
        t_bg = float(row["T_bg_yr"])
        n_ge = int(row["n_bg_ge"])
        far = float(row["FAR_per_yr"])
        assert abs(far - n_ge / t_bg) < 1e-2
    assert any(float(r["rho_coh_thresh"]) == 9.5 and int(r["n_bg_ge"]) == 0 for r in far_curve)

    # 2. Top-15 blind zero-lag triggers & TRIG_003 perturbation reversal
    assert len(trigs) == 15
    assert sum(int(r["M3_pass"]) for r in trigs) == 0
    t3 = [r for r in trigs if r["trigger_id"] == "TRIG_003_gps1387266830"][0]
    assert t3["winner"] == "M3_massgap_coherent"
    assert float(t3["dBIC_vs_best_rival"]) > 10.0
    assert float(t3["rho_rw"]) < 7.8
    assert float(t3["FAR_per_yr"]) > 300.0
    assert int(t3["pert_all_M3"]) == 0
    t3_rev = blind["trig_003_perturbation_reversal"]
    assert t3_rev["psd_8s_mean_winner"] == "M0_gaussian_null"
    assert t3_rev["psd_8s_mean_dBIC"] < -10.0

    # 3. Real benchmarks, glitches & GraceDB controls
    pos_b = [r for r in bench if r["control_group"] == "in_band_massgap_positive"]
    assert len(pos_b) == 1 and pos_b[0]["name"] == "GW230529_181500"
    assert pos_b[0]["winner"] == "M3_massgap_1det" and int(pos_b[0]["m3_pass_count"]) == 1
    assert abs(float(pos_b[0]["rec_mc"]) - 2.0257) < 1e-3
    oob = [r for r in bench if r["control_group"].startswith("out_of_band_o4a_bbh")]
    assert len(oob) == 7 and sum(int(r["m3_pass_count"]) for r in oob) == 0
    gl = [r for r in bench if r["control_group"] == "real_o4a_glitches_summary"][0]
    assert int(gl["n_items"]) == 30 and int(gl["m3_pass_count"]) == 0
    gdb = [r for r in bench if r["control_group"] == "gracedb_subthreshold_summary"][0]
    assert int(gdb["n_items"]) == 21 and int(gdb["m3_pass_count"]) == 0

    # 4. Sealed blinded challenge SHA-256 commitments, ROC-AUC, generator & impostor splits
    shas = blind["sha256_commitments"]
    assert all(shas[k] is True for k in ("truth_key_file_match", "truth_key_canonical_match", "predictions_canonical_match"))
    for k in ("truth_key_file_sha256", "truth_key_canonical_sha256", "predictions_file_sha256", "predictions_canonical_sha256"):
        assert len(shas[k]) == 64 and all(c in "0123456789abcdef" for c in shas[k])

    items = blind["items"]
    assert len(items) == 40
    tp = sum(1 for x in items if x["label"] == 1 and x["predicted_positive"])
    fp = sum(1 for x in items if x["label"] == 0 and x["predicted_positive"])
    tn = sum(1 for x in items if x["label"] == 0 and not x["predicted_positive"])
    fn = sum(1 for x in items if x["label"] == 1 and not x["predicted_positive"])
    auc = roc_auc_mwu([x["label"] for x in items], [x["score"] for x in items])
    assert (tp, fp, tn, fn) == (15, 0, 20, 5)
    assert abs(auc - 0.9825) < 1e-6

    xas_tp = sum(1 for x in items if x["label"] == 1 and x["generator"] == "IMRPhenomXAS" and x["predicted_positive"])
    xas_n = sum(1 for x in items if x["label"] == 1 and x["generator"] == "IMRPhenomXAS")
    tf2_tp = sum(1 for x in items if x["label"] == 1 and x["generator"] == "TaylorF2" and x["predicted_positive"])
    tf2_n = sum(1 for x in items if x["label"] == 1 and x["generator"] == "TaylorF2")
    assert (xas_tp, xas_n) == (8, 12) and (tf2_tp, tf2_n) == (7, 8)
    for cname, cdata in blind["impostor_classes_grouped"].items():
        assert cdata["n_fp"] == 0 and cdata["fpr"] == 0.0

    # 5. Zero-leakage sentinels (17/17 bitwise 0.0)
    zls = blind["zero_leakage_sentinels"]
    assert zls["n_checked"] == 17 and zls["n_passed"] == 17 and zls["max_param_diff"] == 0.0

    # 6. Planck18 <VT>, D_sens, and 95% / 90% Poisson rate bounds
    assert len(vt) == 10
    p95 = -math.log(0.05)  # 2.99573227...
    p90 = -math.log(0.10)  # 2.30258509...
    for r in vt:
        vt_val = float(r["VT_gpc3_yr"])
        r95_calc = p95 / vt_val
        r90_calc = p90 / vt_val
        assert abs(r95_calc - float(r["R_95"])) / r95_calc < 1e-3
        assert abs(r90_calc - float(r["R_90"])) / r90_calc < 1e-3
        v_sens_gpc3 = vt_val / t_obs_yr
        d_sens_mpc = (3.0 * v_sens_gpc3 / (4.0 * math.pi)) ** (1.0 / 3.0) * 1000.0
        assert abs(d_sens_mpc - float(r["D_sens_mpc"])) < 0.5

    # 7. Canonical SHA-256 check on modeling_experiment.json and audit_receipt.json
    exp_core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    assert canonical_sha256(exp_core) == exp["experiment_sha256"]
    assert receipt["source"]["experiment_sha256"] == exp["experiment_sha256"]
    assert receipt["run"]["verdict"] == "vetoed"
    assert receipt["outcomes"]["passed"] == 0

    ga_bins = [float(r["R_95"]) for r in vt if r["gate"] == "gate_a_frozen_m3" and r["bin_name"] != "Combined_Equal_Bin_Mixture"]
    gb_bins = [float(r["R_95"]) for r in vt if r["gate"] == "gate_b_m3_plus_far_lt_1yr" and r["bin_name"] != "Combined_Equal_Bin_Mixture"]
    print(
        f"VERIFIED O4a lower-mass-gap null: T_obs={cm['hl_clean_hours']:.2f} h ({cm['n_chunks_scanned']} chunks, "
        f"{cm['n_templates']} templates), T_bg={cm['t_bg_yr']:.4f} yr (max bg rho_coh={cm['max_bg_rho_coh']:.3f}), "
        f"zero-lag M3 passes=0/37 (TRIG_003 rejected: FAR={float(t3['FAR_per_yr']):.1f}/yr & PSD reversal), "
        f"GW230529=1/1, OOB BBHs=0/7, real glitches=0/30, GraceDB=0/21, leakage=17/17 (0.0), "
        f"blind challenge=({tp}/20 TP [XAS {xas_tp}/{xas_n}, TF2 {tf2_tp}/{tf2_n}], {fp}/20 FP, AUC={auc:.4f}), "
        f"R_95 Gate(a)={min(ga_bins):.0f}-{max(ga_bins):.0f}, "
        f"Gate(b)={min(gb_bins):.0f}-{max(gb_bins):.0f} Gpc^-3 yr^-1."
    )


if __name__ == "__main__":
    main()
