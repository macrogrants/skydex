"""Final counts for the page from the result tables. Usage: 17_final_counts.py res"""
import sys, os, csv, json
res = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(res, "stage4_lit.csv"))))
sb = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "simbad.csv")))}
conf = [r for r in rows if r["confirmed"] == "1" or r["confirmed_C"] == "1"]
known = [r for r in conf if int(r["n_lit"]) > 0 or sb.get(r["source_name"], {}).get("simbad_n", "0") not in ("0", "")]
out = dict(n_stage3=len(rows), confirmed_any=len(conf), confirmed_AB=sum(r["confirmed"] == "1" for r in conf), in_literature=len(known),
           unlisted=[r["source_name"] for r in conf if r not in known], simbad_errors=sum(1 for r in conf if sb.get(r["source_name"], {}).get("simbad_status") != "ok"),
           ctrl_confirmed_any=sum(1 for r in rows if r["ctrl_confirmed"] == "1" or r["ctrl_confirmed_C"] == "1"),
           untested=sum(1 for r in rows if r["A"] == "no2mass" and r["B"] == "nonsc" and r["C"] == "nonsc"),
           by_pass={p: sum(1 for r in conf if r.get("cc_pass", "raw") == p) for p in sorted({r.get("cc_pass", "raw") for r in rows})})
json.dump(out, open(os.path.join(res, "final_counts.json"), "w"), indent=1); print(out)
