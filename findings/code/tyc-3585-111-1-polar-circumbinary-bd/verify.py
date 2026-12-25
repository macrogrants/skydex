#!/usr/bin/env python3
"""Self-contained verifier for TYC 3585-111-1 c (Gaia DR4 2181043839564089216)."""
import json
from pathlib import Path

s = json.loads((Path(__file__).resolve().parent / "mcmc_summary.json").read_text())
assert s["source_id"] == 2181043839564089216
assert s["detection"]["two_dlnL_outer_cf"] > 240.0
assert s["detection"]["dBIC_outer_cf"] > 210.0
assert abs(s["detection"]["two_dlnL_outer_cf"] - s["detection"]["two_dlnL_outer_nocf"]) < 1.0
assert s["loto_2dlnL_outer"]["min"] > 240.0
assert 20.0 < s["posterior"]["M3_Mj_propM1"]["med"] < 29.0
assert s["posterior"]["P_M3_lt_80Mj"] == 1.0
assert s["posterior"]["frac_MA_stable"] == 1.0
assert s["posterior"]["t_ZLK_over_t_GR"]["med"] < 0.02
p730 = [r for r in s["p2_profile"] if abs(r["P2_d"] - 730.5) < 0.1][0]
assert p730["two_dlnL_from_best"] < -12.0
print(
    f"ALL TYC 3585-111-1 c CHECKS PASSED: M3 = {s['posterior']['M3_Mj_propM1']['med']:.2f} M_J, "
    f"P2 = {s['posterior']['P2_d']['med']:.1f} d, i_mut = {s['posterior']['i_mut_deg']['med']:.1f} deg"
)
