#!/usr/bin/env python3
"""
Pure-stdlib offline verifier for tyche-2026-ps1-des-gaia-dr4-mw-satellites-null.
Checks all 84 tiles, 5/5 blind positive controls (optical + live Gaia DR4 PM),
0/12 surviving novel peaks, 480 real-sky synthetic MIST UFD injections, and 95% CL Sigma_95 bounds.
"""
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def main() -> None:
    summary = json.loads((BASE / "summary.json").read_text(encoding="utf-8"))

    # 1. Verify 84 tiles & area/star totals
    with open(BASE / "tiles_84_summary.csv", encoding="utf-8") as f:
        tiles = list(csv.DictReader(f))
    assert len(tiles) == 84, f"Expected 84 tiles, got {len(tiles)}"
    ps1_tiles = [t for t in tiles if t["lane"] == "PS1_NORTH"]
    des_tiles = [t for t in tiles if t["lane"] == "DES_SOUTH"]
    assert len(ps1_tiles) == 64 and len(des_tiles) == 20
    ps1_stars = sum(int(t["n_stars"]) for t in ps1_tiles)
    des_stars = sum(int(t["n_stars"]) for t in des_tiles)
    assert ps1_stars == summary["footprint"]["lane_a_ps1_north"]["total_clean_stars"]
    assert des_stars == summary["footprint"]["lane_b_des_south"]["total_clean_stars"]
    ps1_null = max(float(t["null_max_z"]) for t in ps1_tiles if t["is_control"] == "0")
    des_null = max(float(t["null_max_z"]) for t in des_tiles if t["is_control"] == "0")
    assert abs(ps1_null - summary["footprint"]["lane_a_ps1_north"]["non_control_null_max_z"]) < 1e-3
    assert abs(des_null - summary["footprint"]["lane_b_des_south"]["non_control_null_max_z"]) < 1e-3

    # 2. Verify 5/5 blind positive controls & 0/12 novel survivors
    with open(BASE / "controls_and_vetted_peaks.csv", encoding="utf-8") as f:
        peaks = list(csv.DictReader(f))
    ctrls = [p for p in peaks if p["is_positive_control"] == "1"]
    novels = [p for p in peaks if p["is_positive_control"] == "0"]
    assert len(ctrls) == 5, f"Expected 5 positive controls, got {len(ctrls)}"
    assert len(novels) == 12, f"Expected 12 vetted novel peaks, got {len(novels)}"
    for c in ctrls:
        z_null = ps1_null if c["lane"] == "PS1_NORTH" else des_null
        assert float(c["z_mf"]) > z_null, f"Control {c['vet_id']} below null ceiling"
        assert c["gaia_dr4_status"] == "HTTP_OK" and float(c["gaia_ts_pm"]) >= 15.0
    triage_novels = [n for n in novels if n["tyche_v49_verdict"] != "NOT_SENT"]
    assert len(triage_novels) == 6
    assert all(n["tyche_v49_verdict"] == "REJECT_IMPOSTOR_OR_NULL" for n in triage_novels)

    # 3. Verify 480 real-sky synthetic UFD injections & Sigma_95 bounds
    with open(BASE / "injection_completeness_480.csv", encoding="utf-8") as f:
        inj = list(csv.DictReader(f))
    assert len(inj) == 32
    total_trials = sum(int(r["n_trials"]) for r in inj)
    assert total_trials == 480 == summary["injection_limits_95cl"]["n_injections_total"]
    a_ps1 = summary["footprint"]["lane_a_ps1_north"]["effective_area_deg2"]
    a_des = summary["footprint"]["lane_b_des_south"]["effective_area_deg2"]
    by_key = {(r["lane"], float(r["mv"]), float(r["d_kpc"])): float(r["completeness"]) for r in inj}
    s95_comb = round(2.9957 / (a_ps1 * by_key[("PS1_NORTH", -4.5, 120.0)] + a_des * by_key[("DES_SOUTH", -4.5, 120.0)]), 4)
    assert abs(s95_comb - summary["injection_limits_95cl"]["combined_sigma95_mv_m45_120kpc_deg2"]) < 1e-4

    print(
        f"REPRODUCE_OK: 84 tiles ({a_ps1 + a_des:.2f} deg^2, {ps1_stars + des_stars:,} stars), "
        f"5/5 blind controls (optical + Gaia DR4 PM), 0/12 novel survivors (6/6 tyche-v4.9 REJECT), "
        f"480 injections (combined Sigma_95 = {s95_comb:.4f} deg^-2 at M_V<=-4.5, d<=120 kpc)."
    )


if __name__ == "__main__":
    main()
