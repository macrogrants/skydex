"""Real-versus-control cut flow table for the blind search.

Inputs : work/trapezium/search_real_cutflow<tag>.json, controls_C1<tag>.json, controls_C2<tag>.json, controls_C3<tag>.json,
         injections_summary<tag>.json (optional)
Outputs: deliverables/track2_cutflow_controls<tag>.md and .csv
Run    : .venv/bin/python code/trapezium/06b_controls_summary.py [carina|orion]
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd

FIELD = sys.argv[1] if len(sys.argv) > 1 else "carina"
TAG = "" if FIELD == "carina" else "_" + FIELD
real = json.load(open(os.path.join(W, "search_real_cutflow%s.json" % TAG)))
stages = [("n_S2_in_image", "eligible stars (S2) inside the footprint"), ("G0_cliques_in_image", "G0: 4-subsets with all separations <= 15\""), ("G1_d1>=0.7", "G1: d1 >= 0.7\""),
          ("G2_tierP", "G2: tier P (d6/d1 <= 3)"), ("G2_tierS", "G2: tier S (3 < d6/d1 <= 4, d2/d1 < 2)"), ("G2_any_tier", "G2: either tier"),
          ("G3_size", "G3: physical size"), ("K1_chi2", "K1: chi2 (9 dof) p >= 0.01"), ("K1R_relaxed_ok", "K1R: relaxed-parallax rule"),
          ("I1_isolated", "I1: zero co-moving neighbours within 2.5 R4 (strict)"), ("F1_Pfalse", "F1: P_false < 1e-3  = FINAL (strict)"),
          ("FINAL_groups", "FINAL as distinct groups"), ("I1b_isolated", "I1b: isolation, quality-matched neighbours (variant B)"),
          ("F1b_Pfalse", "F1b: P_false < 1e-3 (variant B)"), ("FINALb_groups", "variant-B survivors as distinct groups")]
ctl = {}
for c in ("C1", "C2", "C3"):
    p = os.path.join(W, "controls_%s%s.json" % (c, TAG))
    if os.path.exists(p): ctl[c] = pd.DataFrame(json.load(open(p)))
rows = []
for k, lab in stages:
    r = dict(stage=lab, real=real.get(k))
    for c, d in ctl.items():
        r[c + "_mean"] = float(d[k].mean()); r[c + "_sd"] = float(d[k].std()); r[c + "_min"] = int(d[k].min()); r[c + "_max"] = int(d[k].max())
        r[c + "_frac_ge_real"] = float((d[k] >= real.get(k, 0)).mean())
    rows.append(r)
T = pd.DataFrame(rows)
T.to_csv(os.path.join(DELIV, "track2_cutflow_controls%s.csv" % TAG), index=False)
L = ["# Track 2 cut flow, real data versus controls (%s field)" % FIELD, "",
     "Controls (RULES.md section 6): C1 = astrometric records shuffled among 5/6-parameter stars in 0.25-mag bins over the whole field; "
     "C2 = the same inside 5' x 5' cells and 0.5-mag bins; C3 = positions scrambled by 20\"-60\". "
     "N realisations: " + ", ".join("%s = %d" % (c, len(d)) for c, d in ctl.items()) + ". Entries are mean +/- sd over realisations [min-max]; "
     "'P(>= real)' is the fraction of realisations with at least the real count.", "",
     "| Cut | Real | " + " | ".join("%s | %s P(>= real)" % (c, c) for c in ctl) + " |", "|---|---|" + "---|---|" * len(ctl)]
for r in rows:
    L.append("| %s | %s | " % (r["stage"], r["real"]) + " | ".join("%.2f +/- %.2f [%d-%d] | %.2f" % (r[c + "_mean"], r[c + "_sd"], r[c + "_min"], r[c + "_max"], r[c + "_frac_ge_real"]) for c in ctl) + " |")
L.append("")
pi = os.path.join(W, "injections_summary%s.json" % TAG)
if os.path.exists(pi):
    s = json.load(open(pi))
    L += ["## Injection-recovery (synthetic co-moving quartets at %.0f pc, 1 km/s internal dispersion; upper bounds, see 07_injections.py)" % s.get("injection_distance_pc", 2350), "",
          "Stages: " + ", ".join("%s = %d" % (k, v) for k, v in s["stages"].items()), "",
          "| G of faintest member | N | all four eligible | pass K1 | pass I1 (strict) | FINAL (strict) | FINAL (variant B) |", "|---|---|---|---|---|---|---|"]
    for k, v in s["by_Gfaint"].items():
        L.append("| %s | %d | %.2f | %.2f | %.2f | %.2f | %.2f |" % (k, v["n"], v["eligible"], v["K1"], v["I1"], v["final"], v["final_b"]))
    L.append("")
open(os.path.join(DELIV, "track2_cutflow_controls%s.md" % TAG), "w").write("\n".join(L))
print("\n".join(L))
