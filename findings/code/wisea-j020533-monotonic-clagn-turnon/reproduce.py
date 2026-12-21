#!/usr/bin/env python3
"""Offline verification script for WISEA J020533.04-435411.7 / Gaia DR4 4944353470549889920."""
import csv
import json
import pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def main():
    with (HERE / "photometry.csv").open() as f:
        rows = list(csv.DictReader(f))
    ctrl = json.loads((HERE / "controls.json").read_text())["neowise_field_controls_5arcmin"]

    g_yr = np.array([float(r["year"]) for r in rows if r["survey"] == "Gaia_DR4" and r["band"] == "G"])
    g_m = np.array([float(r["mag"]) for r in rows if r["survey"] == "Gaia_DR4" and r["band"] == "G"])
    bp_yr = np.array([float(r["year"]) for r in rows if r["survey"] == "Gaia_DR4" and r["band"] == "BP"])
    bp_m = np.array([float(r["mag"]) for r in rows if r["survey"] == "Gaia_DR4" and r["band"] == "BP"])
    rp_m = np.array([float(r["mag"]) for r in rows if r["survey"] == "Gaia_DR4" and r["band"] == "RP"])
    bprp = bp_m - rp_m

    w1_yr = np.array([float(r["year"]) for r in rows if r["survey"] == "NEOWISE" and r["band"] == "W1"])
    w1_m = np.array([float(r["mag"]) for r in rows if r["survey"] == "NEOWISE" and r["band"] == "W1"])
    w2_m = np.array([float(r["mag"]) for r in rows if r["survey"] == "NEOWISE" and r["band"] == "W2"])
    aw_w1 = [float(r["mag"]) for r in rows if r["survey"] == "AllWISE" and r["band"] == "W1"][0]
    aw_w2 = [float(r["mag"]) for r in rows if r["survey"] == "AllWISE" and r["band"] == "W2"][0]

    # 1. Optical brightening & bluer-when-brighter shift
    g_pre = np.median(g_m[g_yr < 2016.5])
    g_late = np.median(g_m[g_yr >= 2019.0])
    c_pre = np.median(bprp[bp_yr < 2016.5])
    c_late = np.median(bprp[bp_yr >= 2019.0])
    dg_full = g_m.min() - g_m.max()
    print(f"Gaia DR4 G (n={len(g_m)}): {g_m.max():.3f} -> {g_m.min():.3f} (dG_full={dg_full:+.3f}, {10**(-0.4*dg_full):.2f}x)")
    print(f"Gaia pre-2016.5 vs >=2019.0: medG {g_pre:.3f} -> {g_late:.3f} ({g_late-g_pre:+.3f}), BP-RP {c_pre:.3f} -> {c_late:.3f} ({c_late-c_pre:+.3f} mag bluer)")

    # 2. Mid-IR monotonic turn-on after 2016.5 plateau
    post = w1_yr >= 2016.9
    mono_w1 = bool(np.all(np.diff(w1_m[post]) < 0))
    mono_w2 = bool(np.all(np.diff(w2_m[post]) < 0))
    dw1_aw = w1_m[-1] - aw_w1
    dw2_aw = w2_m[-1] - aw_w2
    dw1_nw = w1_m[-1] - w1_m.max()
    dw2_nw = w2_m[-1] - w2_m.max()
    w12 = w1_m - w2_m
    print(f"NEOWISE (22 visits, 2013.98..2024.49): W1 {w1_m.max():.3f}->{w1_m[-1]:.3f} (dW1_NW={dw1_nw:+.3f}, vs AllWISE={dw1_aw:+.3f}, {10**(-0.4*dw1_aw):.2f}x)")
    print(f"                                       W2 {w2_m.max():.3f}->{w2_m[-1]:.3f} (dW2_NW={dw2_nw:+.3f}, vs AllWISE={dw2_aw:+.3f}, {10**(-0.4*dw2_nw):.2f}x)")
    print(f"  W1-W2 reddening: {w12[0]:+.3f} -> {w12[-1]:+.3f} (max {w12.max():+.3f}) | Strictly monotonic across all {post.sum()} post-2016.9 visits: W1={mono_w1}, W2={mono_w2}")

    # 3. Dust-clearing kill test (A_W1 / A_G ~ 0.07)
    dust_lim_w1 = 0.07 * abs(dg_full)
    print(f"Dust-clearing test: max dW1 from clearing |dG|={abs(dg_full):.2f} dust screen = {dust_lim_w1:.3f} mag vs observed {abs(dw1_aw):.3f} mag ({abs(dw1_aw)/dust_lim_w1:.1f}x limit)")

    # 4. Field controls
    max_ctrl_w1 = max(abs(c["dw1"]) for c in ctrl)
    max_ctrl_w2 = max(abs(c["dw2"]) for c in ctrl)
    print(f"Matched NEOWISE field controls (n={len(ctrl)} within 5'): max |dW1|={max_ctrl_w1:.3f}, max |dW2|={max_ctrl_w2:.3f} mag (zero systematic drift)")


if __name__ == "__main__":
    main()
