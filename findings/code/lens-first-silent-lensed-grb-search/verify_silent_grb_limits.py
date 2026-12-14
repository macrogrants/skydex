#!/usr/bin/env python3
"""Standalone stdlib verification of the Lens-First Silent Lensed-GRB Echo Search.

Recomputes catalog counts, blind positive-control rank, total continuous Fermi-GBM
exposure, 72-trial empirical silent-echo recovery efficiencies, effective monitored
sightlines N_eff(mu), and exact Poisson 95% CL upper limits from the archived
machine-readable bundle and CSV tables.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    bundle = json.loads((HERE / "results_bundle.json").read_text())
    with (HERE / "gold_lrg_lens_sightlines.csv").open() as f:
        lrg_rows = list(csv.DictReader(f))
    with (HERE / "campaign_12target_summary.csv").open() as f:
        target_rows = list(csv.DictReader(f))
    with (HERE / "hunted_12_lenses_phot.csv").open() as f:
        phot_rows = list(csv.DictReader(f))

    # 1. Verify Lens-First CatWISE2020 + Gaia DR3 sightline sample and blind control rank
    seen: set[str] = set()
    uniq_lrg = []
    for row in lrg_rows:
        if row["grb"] not in seen:
            seen.add(row["grb"])
            uniq_lrg.append(row)

    ctrl_rank = next(i + 1 for i, r in enumerate(uniq_lrg) if r["grb"] == "GRB 251214B")
    assert len(lrg_rows) == 58, f"Expected 58 CatWISE rows, got {len(lrg_rows)}"
    assert len(uniq_lrg) == 56, f"Expected 56 unique GRB sightlines, got {len(uniq_lrg)}"
    assert ctrl_rank == 18, f"Expected GRB 251214B at rank 18/56, got {ctrl_rank}"
    assert len(target_rows) == 12, f"Expected 12 hunted targets, got {len(target_rows)}"
    assert len(phot_rows) == 12, f"Expected 12 optical-IR rows, got {len(phot_rows)}"

    # 2. Verify continuous Fermi-GBM exposure totals and zero novel survivors
    tot_days = sum(int(r["days_scanned"]) for r in target_rows)
    tot_live_days = sum(float(r["live_days"]) for r in target_rows)
    tot_prefilter = sum(int(r["prefilter_hits"]) for r in target_rows)
    tot_nonsolar = sum(int(r["nonsolar_hits"]) for r in target_rows)
    tot_survivors = sum(int(r["vetted_survivors"]) for r in target_rows)
    mean_live_frac = tot_live_days / tot_days
    live_bins_256ms = int(round(tot_live_days * 86400.0 / 0.256))

    assert tot_days == 1448, f"Expected 1448 spacecraft-days, got {tot_days}"
    assert abs(tot_live_days - 862.27) < 0.05, f"Expected 862.27 live-days, got {tot_live_days:.2f}"
    assert tot_survivors == 0, f"Expected 0 novel survivors, got {tot_survivors}"

    # 3. Verify 72-trial empirical injection calibration and exact Poisson 95% CL upper limits
    ic = bundle["injection_curve"]
    total_trials = sum(v["n_trials"] for v in ic.values())
    assert total_trials == 72, f"Expected 72 injection trials, got {total_trials}"

    sum_live_frac = sum(float(r["mean_live_frac"]) for r in target_rows)
    ul95_num = -math.log(0.05)  # 2.99573227355

    print("=== Lens-First Silent Lensed-GRB Echo Search Verification ===")
    print(f"All-sky CatWISE2020/Gaia sightlines : {len(uniq_lrg)} unique GRBs ({len(lrg_rows)} associations) / 515 bright Swift GRBs")
    print(f"Blind positive control rank (W1)    : GRB 251214B at #{ctrl_rank}/{len(uniq_lrg)} (sep=0.24\", W1=16.91)")
    print(f"Targets hunted continuously (±60 d) : {len(target_rows)} (9 Fermi-GBM + 3 Swift-BAT-only)")
    print(f"Total spacecraft-days scanned       : {tot_days:,d} ({tot_live_days:.2f} clean live-days, mean live frac = {mean_live_frac:.4f})")
    print(f"Total live 0.256 s search bins      : {live_bins_256ms:,d} (~291.0M bins, 50-300 keV)")
    print(f"Pre-filter / non-solar / survivors  : {tot_prefilter} / {tot_nonsolar} / {tot_survivors} novel survivors")
    print("\n--- 72-Trial Real-Data Silent-Echo Calibration & 95% CL Limits ---")
    for key in ["3", "5", "10", "15", "20", "30"]:
        row = ic[key]
        eff = row["n_recovered"] / row["n_trials"]
        n_eff = sum_live_frac * eff
        ul95 = min(1.0, ul95_num / n_eff) if n_eff > 0 else 1.0
        print(
            f"  mu1/mu2 = {int(row['flux_ratio']):2d}:1 | "
            f"rec = {row['n_recovered']:2d}/{row['n_trials']} ({100*eff:5.1f}%) | "
            f"med SNR = {row['median_snr']:4.1f} | med r256 = {row['median_r256']:.3f} | "
            f"N_eff = {n_eff:4.2f} | 95% CL f_echo < {100*ul95:5.1f}%"
        )

    assert abs(sum_live_frac * (ic["5"]["n_recovered"] / 12.0) - 6.55) < 0.05
    assert abs(ul95_num / (sum_live_frac * (ic["5"]["n_recovered"] / 12.0)) - 0.457) < 0.005
    assert abs(sum_live_frac * (ic["10"]["n_recovered"] / 12.0) - 4.16) < 0.05
    assert abs(ul95_num / (sum_live_frac * (ic["10"]["n_recovered"] / 12.0)) - 0.719) < 0.005

    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
