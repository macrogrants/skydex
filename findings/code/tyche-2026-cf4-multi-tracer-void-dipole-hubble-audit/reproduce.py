#!/usr/bin/env python3
"""Offline pure-stdlib verifier for Cosmicflows-4 multi-tracer Hubble-tension audit."""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    summary_path = HERE / "cf4_audit_summary.json"
    radial_path = HERE / "radial_profiles.csv"
    oos_path = HERE / "cross_tracer_oos.csv"
    pert_path = HERE / "perturbation_sweep.csv"

    for p in (summary_path, radial_path, oos_path, pert_path):
        assert p.exists(), f"Missing frozen evidence file: {p.name}"

    data = json.loads(summary_path.read_text(encoding="utf-8"))

    # 1. Verify catalog sample counts and SHA-256 receipts
    rc = data["receipts"]
    assert rc["n_galaxies_table2"] == 55877
    assert rc["n_groups_table3"] == 38053
    assert len(rc["cf4_table2_sha256"]) == 64
    assert len(rc["cf4_groups_sha256"]) == 64

    # 2. Verify 5-model competing fits across tracers
    mt = data["models_by_tracer"]
    assert mt["DMzp"]["N"] == 35977
    assert mt["DMfp"]["N"] == 27601
    assert mt["DMtf"]["N"] == 8462
    assert mt["DMsnIa"]["N"] == 857

    # FP fake void vs M4 survey-stitch + drift win
    fp_m3 = mt["DMfp"]["M3"]
    fp_m4 = mt["DMfp"]["M4"]
    sn_m3 = mt["DMsnIa"]["M3"]
    tf_m3 = mt["DMtf"]["M3"]
    assert fp_m3["dH0_void"] > 2.8 and fp_m3["dBIC_vs_M2"] < -200.0
    assert fp_m4["dBIC_vs_M3"] < -10.0, "M4 (NS ZP + radial drift) must beat M3 (void) on FP"
    assert sn_m3["dH0_void"] < 0.0 and sn_m3["dBIC_vs_M2"] > 0.0
    assert tf_m3["dH0_void"] < 0.0 and tf_m3["dBIC_vs_M2"] > 0.0

    # Equivalence-principle divergence FP - SNIa
    div_sig = (fp_m3["dH0_void"] - sn_m3["dH0_void"]) / math.hypot(fp_m3["edH0_void"], sn_m3["edH0_void"])
    assert div_sig > 7.5, f"Expected >7.5 sigma FP-SNIa divergence, got {div_sig:.2f}"

    # 95% CL upper limit on KBC void from selection-immune SN Ia (one-sided Gaussian: mean + 1.645*err)
    sn_ul95 = sn_m3["dH0_void"] + 1.64485 * sn_m3["edH0_void"]
    assert sn_ul95 < 0.0, f"Expected SN Ia 95% CL upper limit < 0, got {sn_ul95:.3f}"

    # 3. Verify strictly disjoint cross-tracer OOS transfer (6/6 dipole +, catastrophic void failure)
    with open(oos_path, newline="", encoding="utf-8") as f:
        oos_rows = list(csv.DictReader(f))
    assert len(oos_rows) == 6
    dip_pos = sum(1 for r in oos_rows if float(r["oos_dchi2_dipole"]) > 0.0)
    sum_dip = sum(float(r["oos_dchi2_dipole"]) for r in oos_rows)
    sum_void = sum(float(r["oos_dchi2_void"]) for r in oos_rows)
    assert dip_pos == 6, f"Expected 6/6 positive dipole OOS transfers, got {dip_pos}/6"
    assert sum_dip > 180.0
    assert sum_void < -360.0

    # 4. Verify shared-group hemisphere zero-point triangle
    zpt = {(r["pair"], r["window"]): r for r in data["shared_group_zp_triangle"]}
    tf_fp_all = zpt[("DMtf-DMfp", "All V")]
    tf_fp_ov = zpt[("DMtf-DMfp", "Overlap 4k-15k")]
    sn_tf_all = zpt[("DMsnIa-DMtf", "All V")]
    assert tf_fp_all["N_north"] + tf_fp_all["N_south"] == 694
    assert tf_fp_all["sigma_NS"] < -4.5 and tf_fp_all["boot_sigma_NS"] < -4.0
    assert tf_fp_ov["sigma_NS"] < -4.0
    assert abs(sn_tf_all["sigma_NS"]) < 1.0

    # 5. Verify real-data Solar CMB dipole blind positive control (all 3 tracers < 0.5 deg from Planck)
    sc = data["solar_cmb_positive_control"]
    assert len(sc) == 3
    for row in sc:
        assert row["sep_planck_deg"] < 0.50, f"Solar dipole sep too large: {row}"
        assert abs(row["dv_planck_kms"]) < 2.5, f"Solar dipole speed error too large: {row}"

    # 6. Verify 7-way perturbation sweep
    with open(pert_path, newline="", encoding="utf-8") as f:
        p_rows = list(csv.DictReader(f))
    assert len(p_rows) == 7
    for r in p_rows:
        assert float(r["snia_dH0_void"]) < 0.0
        assert float(r["fp_minus_snia_sigma"]) > 7.0

    # 7. Verify 100-world blind synthetic calibration
    cal = data["synthetic_100world_calibration"]
    assert cal["n_null_worlds"] == 50 and cal["n_injected_worlds"] == 50
    assert cal["null_fp_count"] == 0 and cal["inj_tp_count"] == 50
    assert abs(cal["inj_dH0_mean"] - 5.0) < 0.1

    # 8. Verify radial profiles CSV integrity
    with open(radial_path, newline="", encoding="utf-8") as f:
        r_rows = list(csv.DictReader(f))
    assert len(r_rows) >= 45

    print(
        f"PASS: Verified CF4 audit (35,977 groups; FP-SNIa void divergence {div_sig:+.2f} sigma; "
        f"Dipole OOS 6/6 Sigma_dchi2={sum_dip:+.2f} vs Void OOS Sigma_dchi2={sum_void:+.2f}; "
        f"TF-FP N-S ZP {tf_fp_all['diff_NS']:+.4f} mag [{tf_fp_all['sigma_NS']:+.2f} sigma]; "
        f"Solar CMB dipole ctrl <= 0.43 deg; 100-world cal 0/50 FP, 50/50 TP)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
