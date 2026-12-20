#!/usr/bin/env python3
"""
Pure-stdlib offline verifier for Skydex finding:
  tyche-2026-self-lensing-bh-sb1-null
Verifies all CSV tables, positive control calibration, Silent-NULL counts,
constraining >=6-sigma exclusions, N_eff expectancy, Gate-2 refutations,
and 2027-2029 J2017.5 conjunction ephemeris windows with zero network calls.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    screen_rows = list(csv.DictReader((HERE / "tess_screen_results.csv").open(encoding="utf-8")))
    excl_rows = list(csv.DictReader((HERE / "constraining_null_exclusions.csv").open(encoding="utf-8")))
    eph_rows = list(csv.DictReader((HERE / "ephemeris_2027_2029_sb1.csv").open(encoding="utf-8")))

    # 1. Verify positive control calibration (SLB6 + synthetic 1.4/5/10 Msun injections)
    slb6 = summary["positive_controls"]["SLB6_TIC382044802"]
    assert slb6["conj90"]["snr_2s"] >= 10.0, f"SLB6 SNR_2s too low: {slb6['conj90']['snr_2s']}"
    assert slb6["conj90"]["snr_loo"] >= 10.0, f"SLB6 LOO too low: {slb6['conj90']['snr_loo']}"
    assert slb6["conj270"]["snr_2s"] <= -4.0, f"SLB6 secondary WD eclipse missed: {slb6['conj270']['snr_2s']}"
    for label, exact_snr in [("1.4_Msun_NS", 19.32), ("5.0_Msun_BH", 80.29), ("10.0_Msun_BH", 164.11)]:
        inj = slb6["synthetic_injections"][label]
        assert inj["n_pos"] == inj["n_cycles"] == 18, f"Injection {label} cycle recovery mismatch"
        assert abs(float(inj["snr_2s"]) - exact_snr) < 1e-6, f"Injection {label} SNR_2s {inj['snr_2s']} != {exact_snr}"

    # 2. Verify sweep totals and Silent-NULL accounting
    sw = summary["tess_sweep_summary"]
    assert len(screen_rows) == sw["n_targets_attempted"] == 251
    n_screened = sum(1 for r in screen_rows if r["status"] == "SCREENED")
    n_no_lc = sum(1 for r in screen_rows if r["status"] == "NO_TESS_LC")
    n_empty = sum(1 for r in screen_rows if r["status"] == "TESS_DOWNLOAD_OR_PARSE_EMPTY")
    assert n_screened == sw["status_counts"]["SCREENED"] == 245
    assert n_no_lc == sw["status_counts"]["NO_TESS_LC"] == 3
    assert n_empty == sw["status_counts"]["TESS_DOWNLOAD_OR_PARSE_EMPTY"] == 3
    assert n_screened + n_no_lc + n_empty == 251

    n_conj90 = sum(1 for r in screen_rows if r["status"] == "SCREENED" and int(r["c90_cycles"] or 0) > 0)
    assert n_conj90 == sw["n_conj90_covered"] == 209

    # 3. Verify constraining >= 6-sigma non-eclipsing exclusions
    assert len(excl_rows) == 41, f"Expected 41 clean non-eclipsing exclusions, got {len(excl_rows)}"
    top_excl = excl_rows[0]
    assert top_excl["source_id"] == "5878323795911543424"
    assert float(top_excl["central_exclusion_sigma"]) >= 24.0
    for r in excl_rows:
        assert float(r["h_SL_pred_ppm"]) >= float(r["c90_floor6s_ppm"]), f"Non-constraining row: {r['source_id']}"

    # 4. Verify Poisson null expectancy consistency (all 45 constraining vs 41 clean non-EBs)
    n_eff = float(sw["N_eff_6sig"])
    p0 = math.exp(-n_eff)
    assert abs(n_eff - 0.724) < 1e-6, f"Unexpected N_eff_6sig: {n_eff}"
    n_eff_clean = round(sum(float(r["P_lens_iso"]) for r in excl_rows), 3)
    p0_clean = math.exp(-n_eff_clean)
    assert abs(n_eff_clean - 0.649) < 0.002, f"Unexpected N_eff_clean: {n_eff_clean}"

    # 5. Verify Gate-2 confirmed SLB BH count == 0 and all 6 pulse triggers refuted
    ft = summary["forensic_triage"]
    assert ft["gate2_confirmed_slb_bhs"] == 0
    assert len(ft["gate2_refuted_slb_pulse_triggers"]) == 6

    # 6. Verify 2027-2029 J2017.5 ephemeris catalog
    assert len(eph_rows) == 299, f"Expected 299 ephemeris windows, got {len(eph_rows)}"
    eph_targets = {r["source_id"] for r in eph_rows}
    assert len(eph_targets) == 30, f"Expected 30 unique ephemeris targets, got {len(eph_targets)}"
    for r in eph_rows:
        btjd = float(r["t_conj90_btjd"])
        assert 4406.5 <= btjd <= 5502.5, f"Out-of-range BTJD {btjd}"

    print(
        f"PASS: verified SLB6 (+{slb6['conj90']['snr_2s']} sigma, LOO +{slb6['conj90']['snr_loo']}), "
        f"3 synthetic BH/NS injections (18/18 cycles), {n_screened}/{len(screen_rows)} screened SB1/SB1C "
        f"({n_conj90} conj90-covered), {len(excl_rows)} clean >=6-sigma exclusions "
        f"(max {top_excl['central_exclusion_sigma']} sigma on DR4 {top_excl['source_id']}), "
        f"N_eff={n_eff:.3f} (P0={p0:.3f}) / clean={n_eff_clean:.3f} (P0={p0_clean:.3f}), 6/6 pulse triggers refuted, and {len(eph_rows)} 2027-2029 windows "
        f"across {len(eph_targets)} untouched targets."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
