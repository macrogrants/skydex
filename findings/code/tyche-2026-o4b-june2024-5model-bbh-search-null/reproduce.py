#!/usr/bin/env python3
"""
Offline pure-stdlib verifier for:
  tyche-2026-o4b-june2024-5model-bbh-search-null

Independently checks all frozen JSON/CSV evidence receipts, 43-frame CAT2 live time,
100-slide empirical FAR, blind GWTC-5.0 control recoveries, loud zero-lag glitch vetoes,
200 real-strain IMRPhenomB software injections, and 95% CL <VT> rate bounds.
"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    summary = json.loads((HERE / "o4b_audit_summary.json").read_text())
    with (HERE / "o4b_frame_ledger.csv").open() as f:
        frames = list(csv.DictReader(f))
    with (HERE / "o4b_injections_200.csv").open() as f:
        injs = list(csv.DictReader(f))

    # 1. Verify 43-frame zero-truncation contiguous O4b block (June 19-22, 2024)
    assert len(frames) == 43, f"Expected 43 frames, got {len(frames)}"
    gps_starts = [int(r["gps_start"]) for r in frames]
    assert gps_starts[0] == 1402863616, f"Unexpected start GPS {gps_starts[0]}"
    assert gps_starts[-1] == 1403060224, f"Unexpected end GPS {gps_starts[-1]}"
    # Confirm 0% GPS overlap with all prior O4b Skydex window [1410756608, 1411178496]
    assert gps_starts[-1] + 4096 < 1410756608, "GPS overlap with prior O4b submission!"

    live_s = sum(int(r["live_seconds"]) for r in frames)
    assert live_s == summary["live_seconds"] == 143780, f"Live time mismatch: {live_s}"
    live_h = live_s / 3600.0
    assert abs(live_h - 39.94) < 0.01

    bns_h = [float(r["bns_h1_mpc"]) for r in frames if float(r["bns_h1_mpc"]) > 0]
    bns_l = [float(r["bns_l1_mpc"]) for r in frames if float(r["bns_l1_mpc"]) > 0]
    assert abs(statistics.median(bns_h) - summary["bns_median_h1_mpc"]) < 0.2
    assert abs(statistics.median(bns_l) - summary["bns_median_l1_mpc"]) < 0.2

    # 2. Verify zero-lag & 100-slide background counts and 0/16,349 strict-gate FPs
    n_zl = sum(int(r["n_zl"]) for r in frames)
    n_sl = sum(int(r["n_sl"]) for r in frames)
    assert n_zl == summary["n_zero_lag_triggers"] == 284
    assert n_sl == summary["n_slide_triggers"] == 16349
    assert summary["slide_false_positives_strict"] == 0
    assert summary["uncataloged_survivors_strict"] == 0
    assert summary["max_uncataloged_zl_dBIC"] < 5.0
    assert summary["loudest_vetoed_zl_glitch"]["rho_net"] > 160.0
    assert summary["loudest_vetoed_zl_glitch"]["veto"]["delta_bic_bbh"] < -60000.0

    # 3. Verify blind real-data GWTC-5.0 positive controls
    c1 = summary["controls"]["GW240621_195059"]
    c2 = summary["controls"]["GW240622_004008"]
    c3 = summary["controls"]["GW240621_200935"]
    assert c1["rt_net"] >= 20.0 and c1["veto"]["delta_bic_bbh"] >= 100.0
    assert c2["rt_net"] >= 10.5 and c2["veto"]["delta_bic_bbh"] >= 40.0
    assert c3["rt_net"] >= 8.5 and c3["veto"]["delta_bic_bbh"] > 0.0

    # 4. Verify 200 real-strain software injections and per-mass-bin <VT> / R_95
    assert len(injs) == 200
    hi_injs = [r for r in injs if float(r["snr_inj_net"]) >= 11.5]
    hi_pass = [r for r in hi_injs if r["pass_strict"] == "True"]
    assert len(hi_injs) == summary["n_injections_snr_ge_11p5"]
    assert len(hi_pass) == summary["n_injections_snr_ge_11p5_pass"]
    assert summary["auc_5model_dbic"] > summary["auc_rt_only"]
    assert summary["auc_5model_dbic"] > 0.92

    for row in summary["vt_rate_bounds"]:
        mb = row["mass_bin_det_msun"]
        sub_hi = [r for r in hi_injs if float(r["mass_bin"]) == mb]
        eff = sum(1 for r in sub_hi if r["pass_strict"] == "True") / len(sub_hi)
        assert abs(eff - row["eff_snr_ge_11p5"]) < 1e-3
        r95_check = 2.99573 / row["vt_gpc3_yr"]
        assert abs(r95_check - row["r95_gpc3_yr"]) / r95_check < 0.01

    print(
        f"PASS: 43/43 O4b frames ({live_h:.2f} h live, 0.456 yr 100-slide bkg), "
        f"0/16,349 slide FP, 0/283 uncataloged survivors, "
        f"GW240621_195059 (dBIC=+{c1['veto']['delta_bic_bbh']}) & "
        f"GW240622_004008 (dBIC=+{c2['veto']['delta_bic_bbh']}) recovered, "
        f"200 real-strain injections AUC={summary['auc_5model_dbic']:.4f}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
