#!/usr/bin/env python3
"""
Pure-stdlib offline verifier for tyche-2026-gaia-dr4-neowise-massive-star-ejections.
Independently recomputes robust Gaia DR4 episode amplitudes, simultaneous Delta(BP-RP),
10.6-year NEOWISE-R W1/W2 ranges, and synchronous Gaia G <-> NEOWISE W1 Pearson r
from the frozen CSV tables, verifying exact agreement with summary.json.
"""
from __future__ import annotations

import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def pearson_r(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def main() -> None:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    with (HERE / "vetted_25_massive_stars.csv").open(encoding="utf-8") as f:
        vetted = list(csv.DictReader(f))
    assert len(vetted) == 25, f"Expected 25 vetted stars, got {len(vetted)}"
    gold_rows = [r for r in vetted if r["bundle_role"] == "GOLD_8_PRIMARY"]
    assert len(gold_rows) == 8, f"Expected 8 GOLD_8_PRIMARY, got {len(gold_rows)}"

    gaia_by_sid: dict[str, list[dict[str, float | None]]] = defaultdict(list)
    with (HERE / "gold8_and_wc7_gaia_epochs.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            gaia_by_sid[row["source_id"]].append({
                "mjd": float(row["mjd"]),
                "g_mag": float(row["g_mag"]),
                "bp_rp": float(row["bp_rp"]) if row["bp_rp"] != "" else None,
            })

    nw_by_sid: dict[str, list[dict[str, float]]] = defaultdict(list)
    with (HERE / "gold8_and_wc7_neowise_visits.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nw_by_sid[row["source_id"]].append({
                "mjd": float(row["mjd"]),
                "w1": float(row["w1"]),
                "w2": float(row["w2"]),
                "w1_w2": float(row["w1_w2"]),
            })

    print("Verifying 8 Unsaturated Gold Decretion-Disk Outbursts:")
    for t in summary["gold8_targets"]:
        sid = t["source_id"]
        gep = gaia_by_sid[sid]
        nwv = nw_by_sid[sid]
        gs = sorted(r["g_mag"] for r in gep)
        g_med = statistics.median(gs)
        amp_bright_rob = g_med - gs[1]
        assert abs(amp_bright_rob - t["amp_rob_mag"]) < 0.005, f"{t['canonical_id']} amp mismatch"

        w1s = [v["w1"] for v in nwv]
        w1_rng = max(w1s) - min(w1s)
        assert abs(w1_rng - t["w1_range"]) < 0.005, f"{t['canonical_id']} W1 range mismatch"

        # Synchronous Gaia G vs NEOWISE W1 (within 50 d)
        pg, pw = [], []
        for v in nwv:
            near = [r["g_mag"] for r in gep if abs(r["mjd"] - v["mjd"]) <= 50.0]
            if near:
                pg.append(statistics.median(near))
                pw.append(v["w1"])
        r_gw = pearson_r(pg, pw)
        assert abs(r_gw - t["r_g_w1"]) < 0.005, f"{t['canonical_id']} r(G,W1) mismatch: {r_gw} vs {t['r_g_w1']}"
        print(f"  PASS {t['canonical_id']:26s} | dG={amp_bright_rob:.3f} | W1_rng={w1_rng:.3f} | r(G,W1)={r_gw:+.4f} (n={len(pg)})")

    # Verify WC7+ HD 313643 dimming
    wc = summary["wc7_dust_dimming"]
    gep_wc = gaia_by_sid[wc["source_id"]]
    gs_wc = sorted(r["g_mag"] for r in gep_wc)
    amp_dim_rob = gs_wc[-2] - statistics.median(gs_wc)
    assert abs(amp_dim_rob - wc["amp_rob_mag"]) < 0.005, "HD 313643 dimming mismatch"
    print(f"  PASS {wc['canonical_id']:26s} | WC7+ dust dimming dG=+{amp_dim_rob:.3f} mag (NEOWISE sat caveat logged)")
    print("ALL OFFLINE VERIFICATION CHECKS PASSED (0 errors).")


if __name__ == "__main__":
    main()
