"""Literature screen of stage-4 rows against D1's local lists (UltracoolSheet main + in-progress, Carnero Rosell/Schneider/Honaker 2026 lists,
VizieR tables, Skydex) along the CatWISE motion track (5 arcsec). Adds column 'lit'. Usage: 06_lit.py res/stage4.csv d1/lists d1/code res/stage4_lit.csv"""
import sys, csv
sys.path.insert(0, sys.argv[3])
from litlists import load
from common import fl
L, lit_match = load(sys.argv[2])
rows = list(csv.DictReader(open(sys.argv[1])))
for r in rows:
    m = lit_match(fl(r["ra_pm"]), fl(r["dec_pm"]), fl(r["pmra"]), fl(r["pmdec"]))
    r["n_lit"] = len(m); r["lit"] = " | ".join(m[:3])
with open(sys.argv[4], "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
conf = [r for r in rows if r["confirmed"] == "1"]
print("rows", len(rows), "with lit", sum(1 for r in rows if r["n_lit"]), "| confirmed", len(conf), "confirmed with lit", sum(1 for r in conf if r["n_lit"]))
for r in conf:
    print(r["source_name"], "mu=%s snr=%s J=%.2f J-W2=%.2f W1-W2=%s A=%s B=%s tm_mu=%s nsc=%s | %s" % (r["mu"], r["pm_snr"], float(r["v_japermag3"]),
          float(r["v_japermag3"]) - float(r["w2mpro_pm"]), (round(float(r["w1mpro_pm"]) - float(r["w2mpro_pm"]), 2) if r["w1mpro_pm"] else "nan"), r["A"], r["B"], r["tm_mu"], r["nsc_pm"], r["lit"][:150]))
