#!/usr/bin/env python3
"""Limits on the fraction of Kepler hosts with a non-spherical occulter, revised after the independent review. Differences from scripts/limit_map.py:
  * the efficiency floor is the lower bound of a 95% Wilson interval (z = 1.96), as the stated confidence requires (lanekit.limits uses z = 1);
  * k = the number of analysed stars in scope with z >= 5 (the vetting is NOT used to subtract stars, because its survival on planted triangles is not
    established; see results/injection_vetting_survival.json), and the Poisson 95% upper bound on the number of hosts is taken at that k;
  * scope = analysed targets with TCE SNR within the planted-SNR range (504 to 1,500; the 61 analysed targets above 1,500 are outside the power map);
  * the combined statement: with probability >= 0.95 per factor (Poisson upper bound on hosts, 95% lower bound on the efficiency) the fraction is below the printed value.
Writes results/shape_limit_map_v2.md/.json."""
import csv, glob, json
from pathlib import Path
from scipy.stats import chi2
ROOT = Path(__file__).resolve().parents[1]
pm = json.loads((ROOT / "results" / "power_map.json").read_text())
stars = json.loads((ROOT / "results" / "all_stars.json").read_text())
snr = {int(r["kepid"]): float(r["snr"]) for r in csv.DictReader(open(ROOT / "data" / "targets.csv"))}


def wilson_lo(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    return max(0.0, (c - z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)) / d)


def mu_up(k, cl=0.95):
    return float(chi2.ppf(cl, 2 * (k + 1)) / 2)


scope = [s for s in stars if snr[s["kepid"]] <= 1500]
n, k = len(scope), sum(1 for s in scope if s["stat"] >= 5.0)
out = {"n_scope": n, "k_z_ge_5": k, "n_all_analysed": len(stars), "k_all": sum(1 for s in stars if s["stat"] >= 5.0), "mu_up": mu_up(k), "kinds": {}}
md = [f"Limits on the fraction of the {n} analysed Kepler targets with TCE SNR 504 to 1,500 that host a non-spherical occulter of shape fraction f' >= f, 95% (Poisson upper bound on hosts, "
      f"k = {k} stars at z >= 5 allowed for, mu_up = {mu_up(k):.1f}; efficiency floor = lower bound of the 95% Wilson interval, worst of planted SNR 500 and 1,500 over every f' >= f). The vetting is not used.\n"]
for kind, name in ((0.0, "triangle"), (1.0, "box")):
    rows = []
    for f in (0.25, 0.5, 1.0):
        cells = [c for c in pm["cells"] if c["params"]["kind"] == kind and c["params"]["snr"] in (500.0, 1500.0) and c["params"]["f"] >= f]
        floor = min(wilson_lo(c["k"], c["n"]) for c in cells)
        frac = mu_up(k) / (n * floor) if floor > 0 else None
        rows.append({"f": f, "floor": floor, "max_fraction": frac, "cells": [(c["params"]["f"], c["params"]["snr"], c["k"], c["n"]) for c in cells]})
    out["kinds"][name] = rows
    md.append(f"### {name}\n\n| f >= | efficiency floor (95% Wilson) | max fraction of the {n} targets (95%) |\n|---|---|---|")
    for r in rows:
        md.append(f"| {r['f']:g} | {r['floor']:.2f} | " + ("no limit (floor 0)" if not r["max_fraction"] else f"{100 * min(r['max_fraction'], 1):.0f}%" + (" (>= 100%: no limit)" if r["max_fraction"] >= 1 else "")) + " |")
    md.append("")
(ROOT / "results" / "shape_limit_map_v2.json").write_text(json.dumps(out, indent=1))
(ROOT / "results" / "shape_limit_map_v2.md").write_text("\n".join(md))
print("\n".join(md))
