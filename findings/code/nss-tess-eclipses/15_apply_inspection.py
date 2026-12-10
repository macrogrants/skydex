"""Apply the visual inspection of the contact sheets. inspection_drops.csv (tic,reason) is written by hand after
looking at sheet_*.png; this removes those stars from final_catalog.csv and records the reason.
Usage: 15_apply_inspection.py  -> catalog_inspected.csv, before_final_cut.csv"""
import csv
drops = {r["tic"]: r["reason"] for r in csv.DictReader(open("inspection_drops.csv"))}
fin = list(csv.DictReader(open("final_catalog.csv"))); allr = list(csv.DictReader(open("final_all_with_reasons.csv")))
assert set(drops) <= {r["tic"] for r in fin}
keep = [r for r in fin if r["tic"] not in drops]
for r in allr:
    if r["tic"] in drops: r["final_drop"] = "inspection: " + drops[r["tic"]]
for name, rows in (("catalog_inspected.csv", keep), ("before_final_cut.csv", allr)):
    w = csv.DictWriter(open(name, "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("final", len(fin), "dropped on inspection", len(drops), "left", len(keep))
