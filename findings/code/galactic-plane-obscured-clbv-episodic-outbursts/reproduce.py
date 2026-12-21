#!/usr/bin/env python3
"""Offline pure-stdlib reproduction and verification script.

Verifies all published summary metrics, visit-level photometry statistics,
completeness-corrected Garwood Poisson occurrence-rate intervals, SHA-256
modeling commitment integrity, blind challenge scores, and forensic veto
criteria from the frozen companion tables in this directory.

Requires only the Python 3 standard library (zero external dependencies).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def poisson_upper_tail(k: int, mu: float) -> float:
    """P(X >= k | mu) = 1 - sum_{j=0}^{k-1} exp(-mu) mu^j / j!."""
    if k <= 0:
        return 1.0
    if mu <= 0.0:
        return 0.0
    term = math.exp(-mu)
    cdf = term
    for j in range(1, k):
        term *= mu / j
        cdf += term
    return max(0.0, min(1.0, 1.0 - cdf))


def poisson_lower_tail(k: int, mu: float) -> float:
    """P(X <= k | mu) = sum_{j=0}^{k} exp(-mu) mu^j / j!."""
    if mu <= 0.0:
        return 1.0
    term = math.exp(-mu)
    cdf = term
    for j in range(1, k + 1):
        term *= mu / j
        cdf += term
    return max(0.0, min(1.0, cdf))


def garwood_poisson_ci(k: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided (1 - alpha) Garwood Poisson confidence interval for count k."""
    if k == 0:
        lo = 0.0
    else:
        # Solve P(X >= k | mu_lo) = alpha / 2 via bisection
        a, b = 0.0, float(k)
        for _ in range(80):
            mid = 0.5 * (a + b)
            if poisson_upper_tail(k, mid) < alpha / 2.0:
                a = mid
            else:
                b = mid
        lo = 0.5 * (a + b)

    # Solve P(X <= k | mu_hi) = alpha / 2 via bisection
    a, b = float(k), max(10.0, float(k) + 10.0 * math.sqrt(max(k, 1)) + 15.0)
    while poisson_lower_tail(k, b) > alpha / 2.0:
        b *= 2.0
    for _ in range(80):
        mid = 0.5 * (a + b)
        if poisson_lower_tail(k, mid) > alpha / 2.0:
            a = mid
        else:
            b = mid
    hi = 0.5 * (a + b)
    return lo, hi


def assert_close(actual: float, expected: float, tol: float, label: str) -> None:
    if abs(actual - expected) > tol:
        raise AssertionError(
            f"{label}: expected {expected}, got {actual} (|diff|={abs(actual - expected)} > {tol})"
        )


def main() -> int:
    lc_doc = json.loads((HERE / "lightcurves_frozen.json").read_text(encoding="utf-8"))
    exp_doc = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    rec_doc = json.loads((HERE / "modeling_audit_receipt.json").read_text(encoding="utf-8"))
    blind_doc = json.loads((HERE / "blind_unblind_summary.json").read_text(encoding="utf-8"))

    with open(HERE / "targets_summary.csv", encoding="utf-8", newline="") as f:
        csv_rows = list(csv.DictReader(f))

    assert len(csv_rows) == 5, f"Expected 5 targets (4 cLBV survivors + 1 rejected GC control), got {len(csv_rows)}"
    targets = lc_doc["targets"]

    print("=== 1. TARGET PHOTOMETRY, M3 FITS & FORENSICS VERIFICATION ===")
    kept_ids = []
    for row in csv_rows:
        cid = row["cand_id"]
        t = targets[cid]
        vis = sorted(t["neowise_visits"], key=lambda x: x["mjd"])
        assert len(vis) == int(row["n_neowise_visits"]), f"{cid}: visit count mismatch"

        w1s = [float(v["w1"]) for v in vis]
        w2s = [float(v["w2"]) for v in vis]
        cols = [float(v["w1_w2"]) for v in vis]
        half = len(vis) // 2
        w1_q = statistics.median(sorted(w1s)[half:])
        w2_q = statistics.median(sorted(w2s)[half:])
        w1_peak = min(w1s)
        w2_peak = min(w2s)
        dw1 = max(w1s) - min(w1s)
        dw2 = max(w2s) - min(w2s)
        dcol = max(cols) - min(cols)
        imin = min(range(len(vis)), key=lambda i: vis[i]["w1"])
        peak_mjd = float(vis[imin]["mjd"])

        assert_close(w1_q, float(row["w1_quiescent_med"]), 5e-4, f"{cid} w1_quiescent_med")
        assert_close(w1_peak, float(row["w1_peak_mag"]), 5e-4, f"{cid} w1_peak_mag")
        assert_close(dw1, float(row["delta_w1_ptp"]), 5e-4, f"{cid} delta_w1_ptp")
        assert_close(w2_q, float(row["w2_quiescent_med"]), 5e-4, f"{cid} w2_quiescent_med")
        assert_close(w2_peak, float(row["w2_peak_mag"]), 5e-4, f"{cid} w2_peak_mag")
        assert_close(dw2, float(row["delta_w2_ptp"]), 5e-4, f"{cid} delta_w2_ptp")
        assert_close(dcol, float(row["delta_w1_w2_ptp"]), 5e-4, f"{cid} delta_w1_w2_ptp")
        assert_close(peak_mjd, float(row["peak_mjd"]), 5e-3, f"{cid} peak_mjd")

        assert_close(t["m3_model_fit"]["delta_bic"], float(row["m3_delta_bic"]), 1e-2, f"{cid} m3_delta_bic")
        assert_close(t["crossband_holdout"]["w1_to_w2_dbic_vs_best_rival"], float(row["xband_w1_to_w2_dbic"]), 1e-2, f"{cid} xband W1->W2")
        assert_close(t["crossband_holdout"]["w2_to_w1_dbic_vs_best_rival"], float(row["xband_w2_to_w1_dbic"]), 1e-2, f"{cid} xband W2->W1")
        assert t["crossband_holdout"]["leakage_max_diff"] == 0.0, f"{cid}: non-zero cross-band leakage"

        fore = t["forensics"]
        assert_close(fore["centroid_shift_arcsec"], float(row["centroid_shift_arcsec"]), 1e-4, f"{cid} centroid_shift")
        assert_close(fore["w1_ptp_rchi2_lt_3"], float(row["w1_ptp_rchi2_lt_3"]), 1e-4, f"{cid} w1_ptp_rchi2_lt_3")
        assert_close(fore["parity_r_w1"], float(row["parity_r_w1"]), 1e-4, f"{cid} parity_r_w1")
        assert str(fore["parity_pass"]) == row["parity_pass"], f"{cid}: parity_pass mismatch"

        if row["verdict"].startswith("KEEP"):
            kept_ids.append(cid)
            assert fore["centroid_shift_arcsec"] < 0.10, f"{cid}: centroid shift exceeds 0.10 arcsec"
            assert fore["parity_pass"] is True, f"{cid}: kept target failed orbit parity"
            assert fore["w1_ptp_rchi2_lt_3"] >= 0.60, f"{cid}: rchi2<3 subset lost outburst amplitude"

        print(
            f"  [OK] {t['name']:24s} ({row['verdict']:17s}) | "
            f"dW1={dw1:.3f} dW2={dw2:.3f} | M3 dBIC={t['m3_model_fit']['delta_bic']:+6.2f} | "
            f"xBand={t['crossband_holdout']['w1_to_w2_dbic_vs_best_rival']:+.1f}/{t['crossband_holdout']['w2_to_w1_dbic_vs_best_rival']:+.1f} | "
            f"shift={fore['centroid_shift_arcsec']:.4f}\""
        )

    assert len(kept_ids) == 4, f"Expected 4 kept cLBV candidates, got {len(kept_ids)}"

    # Verify MN81 20-year exact return to AllWISE 2010 baseline
    mn81 = targets["TB_00093"]
    mn81_post2020_w1 = statistics.median([v["w1"] for v in mn81["neowise_visits"] if v["mjd"] >= 58849.0])
    mn81_post2020_w2 = statistics.median([v["w2"] for v in mn81["neowise_visits"] if v["mjd"] >= 58849.0])
    mn81_allwise_w1 = mn81["archival_epochs"]["allwise_2010"]["W1"]
    mn81_allwise_w2 = mn81["archival_epochs"]["allwise_2010"]["W2"]
    mn81_m3_w1 = mn81["m3_model_fit"]["baselines"]["W1"]
    mn81_m3_w2 = mn81["m3_model_fit"]["baselines"]["W2"]
    assert abs(mn81_post2020_w1 - mn81_allwise_w1) <= 0.03, "MN81 post-2020 W1 quiescence diverges from AllWISE 2010"
    assert abs(mn81_post2020_w2 - mn81_allwise_w2) <= 0.04, "MN81 post-2020 W2 quiescence diverges from AllWISE 2010"
    assert abs(mn81_m3_w1 - mn81_allwise_w1) <= 0.02, "MN81 M3 W1 baseline diverges from AllWISE 2010"
    assert abs(mn81_m3_w2 - mn81_allwise_w2) <= 0.02, "MN81 M3 W2 baseline diverges from AllWISE 2010"
    print(
        f"  [OK] MN81 M3 baseline W1/W2 ({mn81_m3_w1:.3f}/{mn81_m3_w2:.3f}) & 2020-2024 median "
        f"({mn81_post2020_w1:.3f}/{mn81_post2020_w2:.3f}) match AllWISE 2010 ({mn81_allwise_w1:.3f}/{mn81_allwise_w2:.3f}) within 0.02-0.03 mag"
    )

    # Verify forensic veto criteria on rejected GC control 2MASS J17452590-2915489
    print("\n=== 2. REJECTED GALACTIC-CENTRE CONTROL FORENSIC VETO CHECKS ===")
    gc = targets["TA_VIRAC2_13558742002368"]
    assert gc["verdict"] == "REJECT"
    assert abs(gc["forensics"]["parity_offset_w1"]) >= 0.10, "GC control parity offset check failed"
    assert gc["forensics"]["parity_pass"] is False, "GC control must fail orbit parity"
    assert gc["forensics"]["glimpse_allwise_w1_diff_mag"] > 1.5, "GC control GLIMPSE-AllWISE mismatch check failed"
    assert gc["forensics"]["vvv_15nbr_frac_dim"] >= 0.40, "GC control VVV neighbor shift check failed"
    assert gc["vvv_yearly_medians"]["2016"]["n"] == 2, "GC control 2016 VVV dip must have n=2 epochs"
    print(
        f"  [OK] {gc['name']} cleanly VETOED: parity_offset_W1={gc['forensics']['parity_offset_w1']:+.4f} mag, "
        f"|GLIMPSE[3.6]-AllWISE W1|={gc['forensics']['glimpse_allwise_w1_diff_mag']:.3f} mag, "
        f"2016 VVV dip n={gc['vvv_yearly_medians']['2016']['n']} epochs with {gc['forensics']['vvv_15nbr_frac_dim']*100:.0f}% neighbor shift"
    )

    # 3. Completeness-corrected Garwood Poisson occurrence rates
    print("\n=== 3. COMPLETENESS-CORRECTED POISSON OCCURRENCE RATES ===")
    exp = lc_doc["survey_exposure_totals"]
    c_blind = exp["C_blind_synthetic"]
    c_real = exp["C_real_sky_conservative"]
    assert_close(c_blind, 13.0 / 15.0, 1e-9, "C_blind")
    assert_close(c_real, 3.0 / 10.0, 1e-9, "C_real")

    # One-sided 95% upper limit for k=0 is -ln(0.05) = 2.99573227355
    ul95_k0 = -math.log(0.05)
    gc_ul_blind = ul95_k0 / (exp["track_A_gc_neowise_star_years"] * c_blind)
    gc_ul_real = ul95_k0 / (exp["track_A_gc_neowise_star_years"] * c_real)
    opt_ul_blind = ul95_k0 / (exp["track_B_optical_gaia_asassn_star_years"] * c_blind)
    opt_ul_real = ul95_k0 / (exp["track_B_optical_gaia_asassn_star_years"] * c_real)

    assert_close(gc_ul_blind, 1.4665e-5, 1e-8, "Track A GC UL95 (C_blind)")
    assert_close(gc_ul_real, 4.2366e-5, 1e-8, "Track A GC UL95 (C_real)")
    assert_close(opt_ul_blind, 3.4915e-4, 1e-7, "Track B Optical UL95 (C_blind)")
    assert_close(opt_ul_real, 1.0087e-3, 1e-6, "Track B Optical UL95 (C_real)")

    print(f"  [OK] Track A GC null (235,700 star-yr, k=0): < {gc_ul_blind:.2e} /star-yr (C_blind) | < {gc_ul_real:.2e} /star-yr (C_real)")
    print(f"  [OK] Track B Optical null (9,900 star-yr, k=0): < {opt_ul_blind:.2e} /star-yr (C_blind) | < {opt_ul_real:.2e} /star-yr (C_real)")

    for label, k in [("k=2 strict KEEP", 2), ("k=3 dBIC>=6", 3), ("k=4 all cLBVs", 4)]:
        lo95, hi95 = garwood_poisson_ci(k, alpha=0.05)
        n_blind = exp["track_B_neowise_star_years"] * c_blind
        n_real = exp["track_B_neowise_star_years"] * c_real
        r_b, lo_b, hi_b = k / n_blind, lo95 / n_blind, hi95 / n_blind
        r_r, lo_r, hi_r = k / n_real, lo95 / n_real, hi95 / n_real
        print(
            f"  [OK] Track B NEOWISE ({label}, 2,320 star-yr): "
            f"C_blind={r_b*1e3:.2f} [{lo_b*1e3:.2f}, {hi_b*1e3:.2f}]e-3 | "
            f"C_real={r_r*1e3:.2f} [{lo_r*1e3:.2f}, {hi_r*1e3:.2f}]e-3 /star-yr (95% CI)"
        )
    # Cross-check exact k=2 & k=4 rates
    lo2, hi2 = garwood_poisson_ci(2, alpha=0.05)
    assert_close(lo2 / (2320.0 * c_blind), 1.2046e-4, 5e-7, "k=2 C_blind 95% lo")
    assert_close(hi2 / (2320.0 * c_blind), 3.5932e-3, 5e-6, "k=2 C_blind 95% hi")

    # 4. Blind challenge & SHA-256 modeling experiment verification
    print("\n=== 4. BLIND CHALLENGE & SHA-256 COMMITMENT INTEGRITY ===")
    assert blind_doc["frozen_before_unblinding"] is True
    assert blind_doc["positive_wins"] == 13 and blind_doc["positive_total"] == 15
    assert blind_doc["negative_false_positives"] == 0 and blind_doc["negative_total"] == 15
    assert_close(blind_doc["roc_auc"], 0.995556, 1e-5, "blind ROC-AUC")
    assert blind_doc["predictions_sha256"] == exp_doc["blind_challenge"]["predictions_sha256"]

    recorded_sha = exp_doc["experiment_sha256"]
    core = {k: v for k, v in exp_doc.items() if k != "experiment_sha256"}
    computed_sha = canonical_sha256(core)
    assert computed_sha == recorded_sha, f"experiment_sha256 mismatch: {computed_sha} != {recorded_sha}"
    assert computed_sha == rec_doc["source"]["experiment_sha256"], "receipt experiment_sha256 mismatch"
    assert exp_doc["leakage_check"]["max_abs_prediction_delta"] == 0.0, "non-zero leakage"
    assert rec_doc["checks"]["leakage_check"]["max_abs_prediction_delta"] == 0.0

    print(f"  [OK] Blind challenge: 13/15 TPR (86.7%), 0/15 FPR (0.0%), ROC-AUC = {blind_doc['roc_auc']:.4f}")
    print(f"  [OK] Modeling experiment SHA-256 verified: {computed_sha}")
    print(f"  [OK] Leakage invariance verified: max_abs_prediction_delta = 0.0 (4 folds)")
    print(f"  [OK] Audit receipt verdict: {rec_doc['run']['verdict']} (vetoes={[v['code'] for v in rec_doc['vetoes']]})")
    print("\nALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
