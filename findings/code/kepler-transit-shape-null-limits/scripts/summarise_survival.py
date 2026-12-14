#!/usr/bin/env python3
"""Summary of results/injection_vetting_survival.json with the all-phase scan threshold at 10 sigma (the revised vetting's) as well as 5. Writes results/injection_vetting_survival_summary.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT / "results" / "injection_vetting_survival.json").read_text())
out = {}
for snr in (500.0, 1500.0, 3000.0):
    m = [r for r in rows if r["snr"] == snr]
    det = [r for r in m if r.get("detected")]
    def surv(scan):
        return sum(1 for r in det if not (r["spot_rule"] or r["sec_half_rule"] or r["odd_even_rule"] or (r["scan_sigma"] is not None and r["scan_sigma"] > scan)))
    out[str(int(snr))] = {"n": len(m), "z_ge_5": len(det), "survive_scan5": surv(5.0), "survive_scan10": surv(10.0), "spot_rule": sum(r["spot_rule"] for r in det),
                          "sec_half_rule": sum(r["sec_half_rule"] for r in det), "odd_even_rule": sum(r["odd_even_rule"] for r in det),
                          "scan_max_sigma": max((r["scan_sigma"] for r in m if r.get("scan_sigma") is not None), default=None)}
(ROOT / "results" / "injection_vetting_survival_summary.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
