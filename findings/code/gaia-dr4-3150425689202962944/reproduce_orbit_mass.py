#!/usr/bin/env python3
"""Reproduce f(M), M2, and AMRF triple-exclusion significance for Gaia DR4 3150425689202962944."""
import json
from pathlib import Path

d = json.loads((Path(__file__).resolve().parent / "summary.json").read_text(encoding="utf-8"))
o, m = d["orbit_gaia_dr4"], d["astrometry_and_mass"]
P_yr = o["period_d"] / 365.25
f_m = (o["a0_mas"] / m["plx_corr_mas"]) ** 3 / (P_yr ** 2)
m1 = m["m1_msun"]
# Solve M2^3 / (M1 + M2)^2 = f_m via Newton/bisection
lo, hi = 0.1, 20.0
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if (mid ** 3) / ((m1 + mid) ** 2) < f_m:
        lo = mid
    else:
        hi = mid
m2 = 0.5 * (lo + hi)
amrf = o["a0_mas"] / (m["plx_corr_mas"] * (m1 ** (1 / 3)) * (P_yr ** (2 / 3)))
sig = (amrf - m["amrf_max_ms_pair"]) / m["amrf_err"]
print(f"P = {P_yr:.4f} yr | f(M) = {f_m:.4f} Msun | M2(M1={m1}) = {m2:.3f} Msun | AMRF = {amrf:.3f} ({sig:.1f} sigma vs MS+MS max)")
