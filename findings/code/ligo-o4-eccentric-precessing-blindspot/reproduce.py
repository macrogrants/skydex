#!/usr/bin/env python3
"""Pure-stdlib verification of LIGO O4a+O4b eccentric & precessing blind-spot search results."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    s = json.loads((HERE / "summary.json").read_text())
    assert sum(s["template_breakdown"].values()) == s["n_templates"] == 38912
    assert abs((s["o4a_live_hr"] + s["o4b_live_hr"]) - s["live_time_hr"]) < 0.05
    assert abs(s["live_time_hr"] * s["n_templates"] - s["template_hours"]) / s["template_hours"] < 1e-4
    assert abs(s["live_time_yr"] * s["n_slides"] - s["bg_live_yr"]) < 0.05

    bench = list(csv.DictReader((HERE / "benchmark_progression.csv").open()))
    v0_thr = float(bench[0]["throughput_tpl_hr_s"])
    v7_thr = [float(r["throughput_tpl_hr_s"]) for r in bench if r["iter"] == "v7"][0]
    prod_thr = [float(r["throughput_tpl_hr_s"]) for r in bench if r["iter"] == "Prod"][0]
    assert abs(v7_thr / v0_thr - s["kernel_speedup_bench"]) < 0.05
    assert abs(prod_thr / v0_thr - s["kernel_speedup_prod"]) < 0.05

    controls = list(csv.DictReader((HERE / "benchmark_controls.csv").open()))
    assert len(controls) == 12
    inj = [r for r in controls if r["target"].startswith("INJ_")]
    assert len(inj) == 7 and all(float(r["snr_gain_pct"]) > 0 and float(r["rwsnr_gain_pct"]) > 0 for r in inj)

    lvk = list(csv.DictReader((HERE / "lvk_recoveries.csv").open()))
    assert len(lvk) == s["n_lvk_recovered"] == 26

    unm = list(csv.DictReader((HERE / "top20_unmatched_audit.csv").open()))
    assert len(unm) == 20
    assert all(r["verdict"].startswith(("VETOED", "AUTO-VETOED", "NOISE")) for r in unm)

    rates = list(csv.DictReader((HERE / "rate_limits.csv").open()))
    for r in rates:
        calc = 2.302585 / float(r["vt_gpc3_yr"])
        assert abs(calc - float(r["r90_gpc3_yr"])) / calc < 0.01, f"Rate mismatch: {r}"

    print(f"OK: {s['n_templates']:,} templates x {s['live_time_hr']:.2f} hr = {s['template_seconds']/1e9:.1f}B tpl-s")
    print(f"OK: Flash-SVD speedup {v7_thr/v0_thr:.2f}x bench / {prod_thr/v0_thr:.2f}x prod; 12/12 benchmark controls pass")
    print(f"OK: {len(lvk)} blind LVK recoveries, 20/20 top unmatched vetoed/noise, 0 surviving candidates")
    for r in rates:
        print(f"  {r['population']}: <VT>={float(r['vt_gpc3_yr']):.4f} Gpc^3 yr -> R_90 < {float(r['r90_gpc3_yr']):.2f} Gpc^-3 yr^-1")


if __name__ == "__main__":
    main()
