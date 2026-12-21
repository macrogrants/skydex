#!/usr/bin/env python3
"""Offline pure-stdlib reproduction & integrity audit for the SDSS DR18 + GAMA DR4 low-z LRD X-ray null result."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path


def compute_roc_auc(labels: list[bool], scores: list[float]) -> float:
    pos = [s for y, s in zip(labels, scores) if y]
    neg = [s for y, s in zip(labels, scores) if not y]
    assert pos and neg, "Need both positive and negative examples for ROC-AUC"
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def main() -> None:
    here = Path(__file__).resolve().parent
    csv_path = here / "vetted_candidates.csv"
    sum_path = here / "controls_and_blind_summary.json"
    exp_path = here / "modeling_experiment.json"
    rec_path = here / "modeling_audit_receipt.json"

    for p in (csv_path, sum_path, exp_path, rec_path):
        assert p.is_file(), f"Missing required bundle artifact: {p.name}"

    # 1. Load & verify sealed modeling_experiment.json SHA-256 and receipt consistency
    exp = json.loads(exp_path.read_text(encoding="utf-8"))
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    embedded_sha = exp["experiment_sha256"]
    payload = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    recomputed_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    assert recomputed_sha == embedded_sha, (
        f"experiment_sha256 mismatch: {recomputed_sha} != {embedded_sha}"
    )
    assert rec["source"]["experiment_sha256"] == embedded_sha, (
        "modeling_audit_receipt.json hash does not match modeling_experiment.json"
    )
    assert rec["run"]["verdict"] == "open_lead"
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0
    assert rec["checks"]["leakage_check"]["max_abs_prediction_delta"] == 0.0
    assert rec["checks"]["bidirectional_transfer"]["forward"]["wins"] is True
    assert rec["checks"]["bidirectional_transfer"]["reverse"]["wins"] is True
    assert len(exp["perturbations"]) == 4 and all(p["hypothesis_wins"] for p in exp["perturbations"])
    conc = exp["feature_concealment"]
    assert len(conc) == 2
    assert math.isclose(conc[0]["predicted_to_observed_flux_ratio"], 0.87, abs_tol=1e-6)
    assert math.isclose(conc[1]["predicted_to_observed_flux_ratio"], 1.14, abs_tol=1e-6)

    # 2. Load & verify controls_and_blind_summary.json
    summary = json.loads(sum_path.read_text(encoding="utf-8"))
    f = summary["funnel"]
    assert f["exclusion_registry_positions"] == 590
    assert f["exclusion_overlap_shortlist"] == 0
    assert math.isclose(f["min_exclusion_sep_arcmin"], 15.39, abs_tol=0.01)
    by_s = f["clean_broad_balmer_by_survey"]
    assert by_s["sdss_dr18_clean"] == 7345
    assert by_s["gama_dr4_non_sdss"] == 2172
    assert by_s["df6gs_untouched"] == 757
    assert by_s["sdss_dr18_clean"] + by_s["gama_dr4_non_sdss"] + by_s["df6gs_untouched"] == by_s["combined_clean_raw"] == 10274
    assert f["dedup_xmm_fov_sweep_pool"] == 9828
    assert f["xmm_pointed_fovs_swept"] == 13243
    assert f["wave1_xray_quiet_modeled"] + f["wave2_xray_quiet_modeled"] == f["xray_quiet_modeled"] == 165
    assert f["confirmed_new_lowz_lrds"] == 0
    assert f["vetted_open_leads"] == 2
    assert f["vetted_killed"] == 6
    assert f["vetted_open_leads"] + f["vetted_killed"] == f["adversarial_vetted_triage"] == 8

    # Zero leakage across all splits
    lk = summary["leakage_audit"]
    assert lk["blind_n24_max_abs_delta"] == 0.0
    assert lk["real_controls_n24_max_abs_delta"] == 0.0
    assert lk["candidates_n165_max_abs_delta"] == 0.0
    assert lk["passed"] is True

    # Recompute blind challenge metrics from per-target rows
    bc = summary["blind_challenge"]
    assert bc["frozen_before_unblinding"] is True
    assert bc["predictions_sha256"] == "b99e355667d8de8015f7858ba6f93f825617df01936e985fc1ce0857fe100758"
    assert exp["blind_challenge"]["predictions_sha256"] == bc["predictions_sha256"]
    b_rows = bc["targets"]
    assert len(b_rows) == 24
    b_tp = sum(1 for r in b_rows if r["true_label"] and r["predicted_positive"])
    b_pos = sum(1 for r in b_rows if r["true_label"])
    b_fp = sum(1 for r in b_rows if (not r["true_label"]) and r["predicted_positive"])
    b_neg = sum(1 for r in b_rows if not r["true_label"])
    b_auc = compute_roc_auc([r["true_label"] for r in b_rows], [r["score"] for r in b_rows])
    assert (b_tp, b_pos, b_fp, b_neg) == (10, 12, 0, 12)
    assert math.isclose(b_auc, 1.0, abs_tol=1e-6)
    assert max(abs(r["leakage_max_abs_delta"]) for r in b_rows) == 0.0

    # Recompute real SDSS DR18 control metrics from per-target rows
    rc = summary["real_controls"]
    r_rows = rc["targets"]
    assert len(r_rows) == 24
    r_tp = sum(1 for r in r_rows if r["true_label"] and r["predicted_positive"])
    r_pos = sum(1 for r in r_rows if r["true_label"])
    r_fp = sum(1 for r in r_rows if (not r["true_label"]) and r["predicted_positive"])
    r_neg = sum(1 for r in r_rows if not r["true_label"])
    r_auc = compute_roc_auc([r["true_label"] for r in r_rows], [r["score"] for r in r_rows])
    tpr_gap = (b_tp / b_pos) - (r_tp / r_pos)
    assert (r_tp, r_pos, r_fp, r_neg) == (5, 8, 0, 16)
    assert math.isclose(r_auc, 0.8984375, abs_tol=1e-4)
    assert math.isclose(tpr_gap, 0.208333, abs_tol=1e-4)
    assert max(abs(r["leakage_max_abs_delta"]) for r in r_rows) == 0.0

    # 3. Load & verify vetted_candidates.csv (8 vetted + 5 blue X-ray-weak QSOs)
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 13
    by_name = {r["name"]: r for r in rows}
    vetted = [r for r in rows if r["group"] == "vetted_triage"]
    blue_qsos = [r for r in rows if r["group"] == "xray_weak_blue_qso"]
    assert len(vetted) == 8 and len(blue_qsos) == 5
    assert sum(1 for r in vetted if r["verdict"] == "OPEN_LEAD") == 2
    assert sum(1 for r in vetted if r["verdict"] == "KILLED") == 6
    assert sum(1 for r in vetted if r["verdict"] == "SURVIVES_STRONG") == 0

    # Assert Lead #1: SDSS J102721.77+295546.0
    l1 = by_name["SDSS J102721.77+295546.0"]
    assert l1["verdict"] == "OPEN_LEAD" and l1["ls_type"] == "PSF"
    assert math.isclose(float(l1["z_verified"]), 0.3608, abs_tol=1e-4)
    assert math.isclose(float(l1["fwhm_ha_kms"]), 8340.2, abs_tol=0.2)
    assert math.isclose(float(l1["ha_hb_broad"]), 5.86, abs_tol=0.01)
    assert math.isclose(float(l1["log_mbh_msun"]), 8.692, abs_tol=0.005)
    assert math.isclose(float(l1["delta_log_lx"]), -0.300, abs_tol=0.005)
    assert math.isclose(float(l1["xray_sep_sigma"]), 0.75, abs_tol=0.02)
    assert int(l1["chandra_ks_dlx_m1p0"]) == 7 and int(l1["chandra_ks_dlx_m1p2"]) == 12

    # Assert Lead #2: SDSS J024529.43+012249.8
    l2 = by_name["SDSS J024529.43+012249.8"]
    assert l2["verdict"] == "OPEN_LEAD" and l2["ls_type"] == "PSF"
    assert math.isclose(float(l2["z_verified"]), 0.3812, abs_tol=1e-4)
    assert math.isclose(float(l2["fwhm_ha_kms"]), 2800.3, abs_tol=0.2)
    assert math.isclose(float(l2["ha_hb_broad"]), 3.61, abs_tol=0.01)
    assert math.isclose(float(l2["log_mbh_msun"]), 7.532, abs_tol=0.005)
    assert math.isclose(float(l2["xmm_teff_v2_ks"]), 13.36, abs_tol=0.05)
    assert math.isclose(float(l2["delta_log_lx"]), -0.285, abs_tol=0.005)
    assert math.isclose(float(l2["xray_sep_sigma"]), 0.71, abs_tol=0.02)
    assert int(l2["chandra_ks_dlx_m1p0"]) == 18 and int(l2["chandra_ks_dlx_m1p2"]) == 30

    # Assert key killed traps
    j1444 = by_name["SDSS J144429.44+011058.0"]
    assert j1444["verdict"] == "KILLED"
    assert math.isclose(float(j1444["delta_log_lx"]), -1.365, abs_tol=0.005)
    assert math.isclose(float(j1444["xray_sep_sigma"]), 3.41, abs_tol=0.02)
    assert float(j1444["beta_uv_spec"]) > 0.50

    j1606 = by_name["SDSS J160641.42+272556.9"]
    assert j1606["verdict"] == "KILLED"
    assert math.isclose(float(j1606["z_pipeline"]), 0.1768, abs_tol=1e-3)
    assert math.isclose(float(j1606["z_verified"]), 0.5429, abs_tol=1e-3)

    # Assert 5 bright eRASS1 X-ray-weak blue-optical QSOs
    dlxs = [float(r["delta_log_lx"]) for r in blue_qsos]
    bopts = [float(r["beta_opt_spec"]) for r in blue_qsos]
    assert all(d <= -1.09 for d in dlxs)
    assert all(b <= -0.80 for b in bopts)

    print("VERIFICATION PASSED — SDSS DR18 + GAMA DR4 Low-z LRD X-Ray Null Result")
    print(f"  Sweep pool        : {f['dedup_xmm_fov_sweep_pool']:,} spectra ({f['xmm_pointed_fovs_swept']:,} XMM FOVs; {f['exclusion_registry_positions']} excluded sky pos, 0 overlaps, min sep {f['min_exclusion_sep_arcmin']}')")
    print(f"  X-ray-quiet funnel: {f['xray_quiet_modeled']} modeled -> {f['adversarial_vetted_triage']} vetted -> {f['confirmed_new_lowz_lrds']} confirmed, {f['vetted_open_leads']} open_lead, {f['vetted_killed']} killed")
    print(f"  Blind N=24        : TPR={b_tp}/{b_pos} ({100*b_tp/b_pos:.1f}%), FPR={b_fp}/{b_neg} ({100*b_fp/b_neg:.1f}%), ROC-AUC={b_auc:.3f}")
    print(f"  Real SDSS N=24    : TPR={r_tp}/{r_pos} ({100*r_tp/r_pos:.1f}%), FPR={r_fp}/{r_neg} ({100*r_fp/r_neg:.1f}%), ROC-AUC={r_auc:.3f}, TPR_gap=+{tpr_gap:.3f}")
    print(f"  Leakage sentinel  : max_abs_delta = 0.0 across blind (24), real controls (24), candidates (165)")
    print(f"  Blue X-ray-weak   : {len(blue_qsos)} QSOs (dLx = {min(dlxs):.2f} to {max(dlxs):.2f} dex, beta_opt = {min(bopts):.2f} to {max(bopts):.2f})")
    print(f"  Open Lead #1      : SDSS J102721.77+295546.0 (z=0.3608, PSF, FWHM=8340 km/s, dLx=-0.30 dex -> 7-12 ks Chandra)")
    print(f"  Open Lead #2      : SDSS J024529.43+012249.8 (z=0.3812, PSF, FWHM=2800 km/s, dLx=-0.285 dex -> 18-30 ks Chandra)")
    print(f"  Sealed experiment : sha256={recomputed_sha[:16]}... | receipt verdict={rec['run']['verdict']}")


if __name__ == "__main__":
    main()
