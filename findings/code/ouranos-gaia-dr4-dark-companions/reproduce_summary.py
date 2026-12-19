#!/usr/bin/env python3
"""Reproduce every count and summary statistic for the OURANOS v8.1 Skydex batch."""
import csv
from collections import Counter
from pathlib import Path

CSV_PATH = Path(__file__).parent / "catalog.csv"

def main() -> None:
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    n_total = len(rows)
    n_unique = len({r["source_id"] for r in rows})
    neg_fr = sum(1 for r in rows if r["fluxratio_unconstrained_neg"] == "True")
    with_fr = sum(1 for r in rows if r["fluxratio_g"] != "")
    fr_vals = [float(r["fluxratio_g"]) for r in rows if r["fluxratio_g"] != ""]
    m2_vals = [float(r["m2_msun"]) for r in rows if r["m2_msun"] != ""]
    p_vals = [float(r["period_d"]) for r in rows if r["period_d"] != ""]
    m2_ge3 = sum(1 for r in rows if r["m2_msun"] != "" and float(r["m2_msun"]) >= 3.0)
    m2_lo_ge3 = sum(1 for r in rows if r["m2_lower_msun"] != "" and float(r["m2_lower_msun"]) >= 3.0)

    web_counts = Counter(r["web_vet_status"] or "UNSPECIFIED" for r in rows)
    gate_counts = Counter(r["dr3_dr4_gate"] or "PRE_SCHEMA" for r in rows)
    clean_pass = [
        r for r in rows
        if r["dr3_dr4_gate"] == "PASS"
        and r["fluxratio_unconstrained_neg"] != "True"
        and r["web_vet_status"] == "ZERO_WEB_HITS"
    ]

    print(f"Total rows: {n_total} (unique source_ids: {n_unique})")
    print(f"Rows with period_d: {len(p_vals)} | with m2_msun: {len(m2_vals)}")
    print(f"M2 >= 3.0 Msun: {m2_ge3} | M2_lower >= 3.0 Msun: {m2_lo_ge3}")
    print(f"Fluxratio present: {with_fr} | unconstrained negative: {neg_fr} (min={min(fr_vals):.4f})")
    print(f"web_vet_status: {dict(web_counts)}")
    print(f"dr3_dr4_gate: {dict(gate_counts)}")
    print(f"Cleanest subset (DR3->DR4 PASS + non-neg fluxratio + ZERO_WEB_HITS): {len(clean_pass)}")
    top5 = sorted(
        [r for r in clean_pass if r["m2_lower_msun"] != ""],
        key=lambda r: float(r["m2_lower_msun"]),
        reverse=True,
    )[:5]
    print("Top 5 cleanest by M2_lower_msun:")
    for r in top5:
        print(
            f"  Gaia DR4 {r['source_id']} | M2={float(r['m2_msun']):.2f} "
            f"(lower={float(r['m2_lower_msun']):.2f}) Msun | "
            f"P={float(r['period_d']):.1f} d | e={float(r['eccentricity']):.3f} | "
            f"fluxratio_g={float(r['fluxratio_g']):.4f}"
        )

if __name__ == "__main__":
    main()
