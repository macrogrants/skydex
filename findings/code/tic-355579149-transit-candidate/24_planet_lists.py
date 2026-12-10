"""Planet-list screen for pixel-clean transit hits (read-only lookups): ExoFOP TOI and CTOI tables (fresh download), NASA Exoplanet
Archive (ps and toi tables), MAST TCE service. Positive control on pi Men (TIC 261136679), negative on TIC 123, run first.
Each lookup is match / no_match / error; an error is never a non-match.
Usage: 24_planet_lists.py clean.csv planet_lists.csv"""
import sys, csv, json, time, importlib
N = importlib.import_module("09_novelty_final"); X = importlib.import_module("novx")
rows = list(csv.DictReader(open(sys.argv[1])))
toi = N.exofop("toi"); ctoi = N.exofop("ctoi")
C = dict(toi_rows=len(toi) if toi else "error", ctoi_rows=len(ctoi) if ctoi else "error", toi_pos=bool(toi and "261136679" in toi),
         ea_pos=X.nasa_ea(261136679), ea_neg=X.nasa_ea(123), tce_pos=X.tce(261136679), tce_neg=X.tce(123))
print(json.dumps(C)[:600], flush=True)
ea_ok = C["ea_pos"][0] == "match" and C["ea_neg"][0] == "no_match"; tce_ok = C["tce_pos"][0] == "match" and C["tce_neg"][0] == "no_match"
out = []
for r in rows:
    t = r["tic"]; o = dict(tic=t, P=r["P"], depth=r["depth"], tmag=r["tmag"])
    o["toi_status"] = "ok" if toi and C["toi_pos"] else "error"; o["toi"] = toi.get(t, {}).get("TOI", "") if toi else ""
    o["ctoi_status"] = "ok" if ctoi else "error"; o["ctoi"] = ctoi.get(t, {}).get("CTOI", "") if ctoi else ""
    o["ea_status"], o["ea"] = X.nasa_ea(t) if ea_ok else ("error", "control failed")
    o["tce_status"], o["tce"] = X.tce(t) if tce_ok else ("error", "control failed")
    o["listed"] = bool(o["toi"] or o["ctoi"] or o["ea_status"] == "match" or o["tce_status"] == "match")
    o["any_error"] = "error" in (o["toi_status"], o["ctoi_status"], o["ea_status"], o["tce_status"])
    out.append(o); print(json.dumps(o)[:400], flush=True); time.sleep(0.5)
w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=list(out[0].keys()) if out else ["tic"]); w.writeheader(); w.writerows(out)
json.dump(C, open(sys.argv[2].replace(".csv", "_controls.json"), "w"), indent=1)
print("listed", sum(o["listed"] for o in out), "errors", sum(o["any_error"] for o in out), "unlisted", sum(1 for o in out if not o["listed"] and not o["any_error"]))
