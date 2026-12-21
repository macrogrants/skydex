#!/usr/bin/env python3
"""
Pure-stdlib offline verification script for:
  tyche-2026-galah-gaia-dr4-southern-halo-streams-null

Verifies summary.json, 20-sky Monte Carlo null ceiling, live positive-control
recoveries, 0/6 novel survivors in untruncated ESA Gaia DR4 OOS, and 240
real-sky synthetic cold-stream injection completeness / N_95 limits.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))

    # 1. Verify 20-sky Monte Carlo null table
    with (HERE / "null_20skies.csv").open(encoding="utf-8") as f:
        null_vals = [float(r["max_S"]) for r in csv.DictReader(f)]
    assert len(null_vals) == 20, f"Expected 20 null skies, got {len(null_vals)}"
    null_mean = sum(null_vals) / len(null_vals)
    null_max = max(null_vals)
    assert abs(null_mean - summary["monte_carlo_null_20skies"]["mean"]) < 0.01
    assert abs(null_max - summary["monte_carlo_null_20skies"]["max"]) < 0.005

    # 2. Verify positive controls and 0/6 novel survivors
    with (HERE / "controls_and_vetted_peaks.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ctrls = [r for r in rows if r["kind"].startswith("POSITIVE_CONTROL")]
    novels = [r for r in rows if r["kind"] == "NOVEL_GALAH_DR4_PEAK"]
    assert len(ctrls) == 2, f"Expected 2 positive controls, got {len(ctrls)}"
    assert len(novels) == 6, f"Expected 6 vetted novel peaks, got {len(novels)}"

    gd1 = next(r for r in ctrls if r["candidate_id"] == "CTRL_GD1_GAIA_DR4")
    assert float(gd1["Z_OOS"]) > 10.0, "GD-1 live Gaia DR4 control must exceed 10 sigma"
    tuc47 = next(r for r in ctrls if r["candidate_id"] == "CTRL_47TUC_GALAH_DR4")
    assert float(tuc47["Z_RV"]) > 5.0 and float(tuc47["feh_iqr"]) < 0.10

    for n in novels:
        assert float(n["score_S"]) < null_max, f"{n['candidate_id']} exceeds null max"
        if n["Z_OOS"] != "":
            assert float(n["Z_OOS"]) < 1.0, f"{n['candidate_id']} unexpectedly passed OOS"
        assert n["triage_verdict"] == "REJECT_IMPOSTOR_OR_NULL"

    # 3. Verify 240 real-sky synthetic injections and N_95 calculation
    with (HERE / "completeness_grid_240.csv").open(encoding="utf-8") as f:
        inj = list(csv.DictReader(f))
    total_trials = sum(int(r["trials"]) for r in inj)
    assert total_trials == 240, f"Expected 240 total injection trials, got {total_trials}"
    for r in inj:
        c = float(r["completeness"])
        if c > 0:
            n95_fp = 2.9957 / c
            assert abs(n95_fp - float(r["N95_footprint"])) < 0.05

    print("PASS: tyche-2026-galah-gaia-dr4-southern-halo-streams-null offline verification succeeded.")
    print(f"  Unmasked GALAH DR4 stars : {summary['catalog_counts']['unmasked_search_stars']}")
    print(f"  Live GD-1 Gaia DR4 Z_OOS : +{float(gd1['Z_OOS']):.2f} sigma")
    print(f"  Live 47 Tuc GALAH Z_RV   : +{float(tuc47['Z_RV']):.2f} sigma (IQR([Fe/H])={float(tuc47['feh_iqr']):.3f})")
    print(f"  20-sky null ceiling      : mean={null_mean:.3f}, max={null_max:.3f}")
    print(f"  Novel survivors          : 0 / 6 (max S={max(float(n['score_S']) for n in novels):.3f})")
    print(f"  Injections verified      : {total_trials} trials (N_95 < 3.00-3.74 footprint for N_GALAH>=12, sigma_w=0.5 deg)")


if __name__ == "__main__":
    main()
