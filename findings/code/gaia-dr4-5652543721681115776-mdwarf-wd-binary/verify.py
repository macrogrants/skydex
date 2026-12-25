#!/usr/bin/env python3
"""Self-contained verifier for Gaia DR4 5652543721681115776 B (TIC 831094526)."""
import json
from pathlib import Path

s = json.loads((Path(__file__).resolve().parent / "mcmc_summary.json").read_text())
assert s["source_id"] == 5652543721681115776
assert s["node_break_2dlnL_clean25"] > 25.0
assert s["posterior_dark_l0"]["M2_Msun_propM1"]["med"] > 0.93
assert s["posterior_free_lG"]["M2_Msun_propM1"]["ci95"][0] > 0.95
assert s["model_comparison"]["dBIC_jerk"] < 2.0
for v in s["msms_binary_veto"]:
    assert v["a0_pred_mas"] < 8.0
print(
    f"ALL GAIA DR4 5652543721681115776 B CHECKS PASSED: dark M2 = {s['posterior_dark_l0']['M2_Msun_propM1']['med']:.3f} Msun, "
    f"node 2dlnL = +{s['node_break_2dlnL_clean25']:.2f}"
)
