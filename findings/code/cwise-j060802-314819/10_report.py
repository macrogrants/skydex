"""List confirmed sources (A/B or C) with literature and SIMBAD results. Usage: 10_report.py res"""
import sys, csv, os
res = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(res, "stage4_lit.csv"))))
sb = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "simbad.csv")))} if os.path.exists(os.path.join(res, "simbad.csv")) else {}
n = dict(conf=0, lit=0, simbad=0, new=0)
for r in rows:
    if not (r["confirmed"] == "1" or r["confirmed_C"] == "1"): continue
    n["conf"] += 1; s = sb.get(r["source_name"], {})
    known = int(r["n_lit"]) > 0 or s.get("simbad_n", "0") not in ("0", "")
    n["lit"] += int(r["n_lit"]) > 0; n["simbad"] += s.get("simbad_n", "0") not in ("0", "")
    if known: continue
    n["new"] += 1
    w12 = "%.2f" % (float(r["w1mpro_pm"]) - float(r["w2mpro_pm"])) if r["w1mpro_pm"] not in ("", "null") else "nan"
    ks = r["v_ksapermag3"]
    print(r["source_name"], r["box"], "b=%.0f" % float(r["glat"]), "mu=%s snr=%s J=%.2f J-K=%s J-W2=%.2f W1-W2=%s A=%s B=%s C=%s tm_mu=%s nsc=%s disp=%s simbad=%s" % (
        r["mu"], r["pm_snr"], float(r["v_japermag3"]), ("%.2f" % (float(r["v_japermag3"]) - float(ks)) if ks and float(ks) > 0 else "nan"),
        float(r["v_japermag3"]) - float(r["w2mpro_pm"]), w12, r["A"], r["B"], r["C"], r["tm_mu"], r["nsc_pm"], r["nsc_disp"], s.get("simbad_status", "notchecked")))
n['known'] = n['conf'] - n['new']
import json; json.dump(n, open(os.path.join(res, 'report_counts.json'), 'w'))
print(n)
