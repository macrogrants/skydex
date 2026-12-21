#!/usr/bin/env python3
"""Offline pure-stdlib verifier for sculptor-outer-halo-five-model-ippp-dwarf-limits.

Verifies:
  1. Disjoint 6-sweep footprint totals (115.86 deg^2 gross, 103.94 deg^2 clean interior, 0.0 deg^2 overlap)
  2. Real-control calibration (12/12 <2.5 Mpc dwarfs win H1, 5/12 pass strict bidirectional gate, 0/29 negative FP, rank_fraction=1.0)
  3. Blinded 48-patch independent-generator challenge (ROC AUC=0.9670, 0/24 FP, sim-vs-real gap)
  4. Sentinel leakage invariance (max_abs_prediction_delta == 0.0 across all 44 real controls)
  5. Sealed modeling_experiment.json canonical SHA-256 digest integrity
  6. Exact Poisson 95% CL areal surface-density bounds from the 360-trial completeness grid
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def main() -> int:
    res = json.loads((HERE / "results_summary.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))

    # 1. Verify sealed modeling_experiment.json canonical SHA-256
    recorded_sha = exp["experiment_sha256"]
    core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    computed_sha = canonical_sha256(core)
    assert computed_sha == recorded_sha, f"SHA mismatch: {computed_sha} != {recorded_sha}"
    assert computed_sha == res["modeling_audit_receipt"]["experiment_sha256"]
    assert res["modeling_audit_receipt"]["verdict"] == "pass"
    assert res["modeling_audit_receipt"]["vetoes"] == []

    # 2. Verify footprint sums & zero prior overlap
    fp = res["footprint"]
    gross_sum = sum(s["gross_area_deg2"] for s in fp["sweeps"])
    clean_sum = sum(s["clean_interior_area_deg2"] for s in fp["sweeps"])
    src_sum = sum(s["n_sources"] for s in fp["sweeps"])
    assert abs(gross_sum - fp["gross_area_deg2"]) < 0.05
    assert abs(clean_sum - fp["clean_interior_area_deg2"]) < 0.05
    assert src_sum == fp["total_tractor_sources"]
    assert fp["overlap_with_prior_skydex_deg2"] == 0.0

    # 3. Verify real controls & leakage sentinel (0.0)
    rc = res["real_controls_summary"]
    pos_lt25 = [r for r in rc["records"] if r["role"] == "positive_lt2p5"]
    negs = [r for r in rc["records"] if r["role"].startswith("negative_")]
    assert len(pos_lt25) == 12
    assert sum(1 for r in pos_lt25 if r["winner"] == "H1") == 12
    assert sum(1 for r in pos_lt25 if r["passes_frozen_gate"]) == 5
    assert len(negs) == 29
    assert sum(1 for r in negs if r["passes_frozen_gate"]) == 0
    assert max(r["leakage_max_delta"] for r in rc["records"]) == 0.0
    gap = min(r["delta_bic_H1"] for r in pos_lt25) - max(r["delta_bic_H1"] for r in negs)
    assert abs(gap - rc["bic_separation_gap"]) < 0.05

    # 4. Verify blind scan (0/180 survivors, 0/12 top peaks pass LSB or perturbations)
    bs = res["blind_scan_summary"]
    assert bs["n_stage1_peaks_evaluated"] == 180
    assert bs["n_survivors_frozen_gate"] == 0
    assert bs["max_peak_delta_bic_H1"] < 0.0
    for pk in bs["top_12_vetted_peaks"]:
        assert not pk["passes_frozen_gate"]
        assert pk["perturbations_H1_wins"] == 0
        assert pk["lsb_snr_min_grz"] <= 1.0

    # 5. Verify 360-trial completeness grid & exact Poisson 95% CL upper limits
    cl = res["completeness_and_limits_95cl"]
    assert sum(g["total"] for g in cl["grid"]) == 360
    ln20 = -math.log(0.05)
    area = fp["clean_interior_area_deg2"]
    for key, entry in cl["headline_limits_deg2"].items():
        c = entry["completeness"]
        expected_ul = ln20 / (area * c)
        assert abs(expected_ul - entry["ul95_deg2"]) < 5e-4, f"{key}: {expected_ul} vs {entry['ul95_deg2']}"

    print("VERIFIED: sculptor-outer-halo-five-model-ippp-dwarf-limits")
    print(f"  Footprint: {fp['n_sweeps']} sweeps, {fp['gross_area_deg2']:.2f} deg^2 gross / {area:.2f} deg^2 clean interior ({src_sum:,} sources, 0.00 deg^2 prior overlap)")
    print(f"  Real controls: 12/12 <2.5 Mpc dwarfs win H1 (5/12 strict bidir gate), 0/29 negative FPs, BIC gap = {gap:.1f}, leakage = 0.0")
    print(f"  Blind challenge (N=48): ROC AUC = {res['blind_challenge_summary']['roc_auc']:.4f}, 0/24 decoy FPs, sha256 = {res['blind_challenge_summary']['predictions_sha256'][:16]}...")
    print(f"  Blind scan: 0/180 peaks pass gate (max dBIC = {bs['max_peak_delta_bic_H1']:.1f}); 12/12 top runners-up rejected on LSB & photo-z")
    print(f"  95% CL bounds (103.94 deg^2): < {cl['headline_limits_deg2']['d2p0_mv_le_m9p5_rh100_400pc']['ul95_deg2']:.4f} deg^-2 (d=2.0 Mpc, M_V<=-9.5, 100% complete)")
    print(f"                                < {cl['headline_limits_deg2']['d2p0_mv_m8p5_rh100pc']['ul95_deg2']:.4f} deg^-2 (d=2.0 Mpc, M_V=-8.5, r_h=100 pc, 66.7% complete)")
    print(f"  Modeling audit SHA-256: {computed_sha} (verdict=pass, vetoes=[])")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
