"""Extra planet-candidate tables at VizieR (Harvard mirror), each self-tested by asking for its own first row back, plus Gaia DR3
vari_planetary_transit through TAP (positive control: any row of the table). Usage: 26_planet_tables.py survivors.csv out.json"""
import sys, csv, json, importlib
N = importlib.import_module("09_novelty_final"); from tap import tap, GAIA
SRC = ["J/AJ/167/202", "J/AJ/167/203", "J/MNRAS/498/1726", "J/AJ/161/273", "J/ApJS/255/6", "J/AJ/158/138", "J/ApJS/254/39", "J/ApJS/265/4", "J/AJ/165/71", "J/MNRAS/516/4432", "J/A+A/619/A97", "J/MNRAS/475/4476"]
C = {s: N.viz_source_control(s) for s in SRC}; ok = [s for s in SRC if C[s] == "ok"]; out = dict(controls=C, stars={})
try: g = tap(GAIA, "SELECT TOP 1 source_id FROM gaiadr3.vari_planetary_transit"); out["controls"]["gaiadr3.vari_planetary_transit"] = "ok" if len(g) else "empty"
except Exception as e: out["controls"]["gaiadr3.vari_planetary_transit"] = "error " + repr(e)[:80]
for r in csv.DictReader(open(sys.argv[1])):
    v = N.viz_sources(float(r["ra"]), float(r["dec"]), ok); o = dict(vizier={k: x for k, x in v.items() if x}, n_tables=len(ok))
    try: o["gaia_dr3_planetary_transit"] = int(len(tap(GAIA, "SELECT source_id FROM gaiadr3.vari_planetary_transit WHERE source_id = %s" % r["gaia_source_id"])))
    except Exception as e: o["gaia_dr3_planetary_transit"] = "error " + repr(e)[:80]
    out["stars"][r["tic"]] = o
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
