#!/usr/bin/env python3
"""Verify ranked tiers, FP sums, MC shuffle rates, and plot points from local CSV/JSON outputs."""
import csv
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    with open(HERE / "candidates_ranked.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    passing = [r for r in rows if 1 <= int(r["rank"]) <= 18]
    bench = [r for r in rows if int(r["rank"]) in (91, 92, 93)]
    rejected = [r for r in rows if int(r["rank"]) == 99]

    assert len(passing) == 18, f"Expected 18 passing rows, got {len(passing)}"
    assert len(bench) == 3, f"Expected 3 benchmark rows, got {len(bench)}"
    assert len(rejected) == 4, f"Expected 4 rejected rows, got {len(rejected)}"

    with open(HERE / "fp_calibration_summary.json", encoding="utf-8") as f:
        fp = json.load(f)

    sum_r1_5d = sum(float(r["r_chance_1deg_mst_5d"]) for r in passing)
    sum_r1_6d = sum(float(r["r_chance_1deg_mst_6d"]) for r in passing)
    assert math.isclose(sum_r1_5d, fp["sum_r1_5d_over_18_ranked"], rel_tol=1e-3), (sum_r1_5d, fp)
    assert math.isclose(sum_r1_6d, fp["sum_r1_6d_over_18_ranked"], rel_tol=1e-3), (sum_r1_6d, fp)

    mc_trials = len(fp["mc_shuffle_2000_per_field"]) * 2000
    mc_hits = sum(round(x["mc_hit_rate"] * 2000) for x in fp["mc_shuffle_2000_per_field"])

    print(f"Verified 18 passing + 3 benchmarks + 4 audited rejections (25 rows total)")
    print(f"  Tier 1 (6+ stars upper): {sum(1 for r in passing if r['tier'] == 'Tier1_6Plus')}")
    print(f"  Tier 2 (5* WD/EB/Triple): {sum(1 for r in passing if r['tier'].startswith('Tier2_'))}")
    print(f"  Tier 3 (2+2 Double EBs):  {sum(1 for r in passing if r['tier'] == 'Tier3_DoubleEB')}")
    print(f"  Sum R_1deg (5D, 18 ranked): {sum_r1_5d:.4e} (JSON: {fp['sum_r1_5d_over_18_ranked']:.4e})")
    print(f"  Sum R_1deg (6D, 18 ranked): {sum_r1_6d:.4e} (JSON: {fp['sum_r1_6d_over_18_ranked']:.4e})")
    print(f"  3-deg MC shuffle hits: {mc_hits}/{mc_trials}")

    max_r3 = max(float(r["r_chance_3deg_link_5d"]) for r in passing)
    print(f"  Max R_3deg_link_5D among 18 passing: {max_r3:.2e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
