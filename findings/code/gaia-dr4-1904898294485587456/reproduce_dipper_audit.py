#!/usr/bin/env python3
"""Verify parallax-corrected distance, Lacerta OB1 overdensity factor, and Class II IR colors."""
import json
from pathlib import Path

d = json.loads((Path(__file__).resolve().parent / "summary.json").read_text(encoding="utf-8"))
g = d["gaia_dr4"]
plx_corr = g["plx_raw_mas"] - g["plx_zp_offset_mas"]
dist_pc = 1000.0 / plx_corr
bg = d["lacerta_ob1_overdensity"]["control_circle_counts"]
overd = d["lacerta_ob1_overdensity"]["comoving_n_within_1masyr"] / (sum(bg) / len(bg))
ir = d["ir_excess"]
print(f"Gaia DR4 1904898294485587456: plx_corr={plx_corr:.4f} mas -> d={dist_pc:.1f} pc")
print(f"Lacerta OB1 overdensity: {d['lacerta_ob1_overdensity']['comoving_n_within_1masyr']} vs mean bg {sum(bg)/len(bg):.1f} = {overd:.1f}x")
print(f"IR colors: Ks-W1={ir['Ks']-ir['W1']:.3f}, W1-W2={ir['W1']-ir['W2']:.3f}, W1-W3={ir['W1']-ir['W3']:.3f} (W3 SNR={ir['W3_snr']})")
