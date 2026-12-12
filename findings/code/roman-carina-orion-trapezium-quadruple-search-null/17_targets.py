"""Target lists for the literature audit, the pixel checks and the plates, taken from listed_quartets.json.

Track 2: the ranked survivors if any; otherwise the two nearest misses (named NM-1, NM-2 and always labelled as not being
candidates).  Track 1: every catalogued system that was tested in the release image.

Inputs : work/trapezium/listed_quartets.json (from 08_tables.py)
Outputs: work/trapezium/audit_targets.json, pixel_check_targets.json, plate_targets.json
Run    : .venv/bin/python code/trapezium/17_targets.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *

j = json.load(open(os.path.join(W, "listed_quartets.json")))


def codes(f):
    """'G2: ...; I1 (strict isolation): ...' -> 'G2, I1'"""
    return ", ".join(c.split(":")[0].split(" (")[0].strip() for c in f.split("; ") if c.strip()) or "see table"


T = []; P = []
t2 = j["track2"][:5] if j["track2"] else j["near"][:2]
for e in t2:
    T.append(dict(name=e["name"], source_ids=[str(s) for s in e["source_ids"]]))
    cand = bool(j["track2"])
    P.append(dict(name=e["name"], file_stem=("track2_" if cand else "track2_nearmiss_") + e["name"], source_ids=[str(s) for s in e["source_ids"]], dpc=e["distance_pc"],
                  title=("%s: Gaia DR3 astrometric Trapezium candidate pending radial velocities" % e["name"]) if cand else
                        ("%s: NOT a candidate - nearest miss of the blind search (fails %s)" % (e["name"], codes(e.get("fails", "")))),
                  note="" if cand else "Fails: " + e.get("fails", "")))
for e in j["track1_all"]:
    wid = e["name"].split()[1]
    nm = "T1-WDS" + wid
    T.append(dict(name=nm, source_ids=[str(s) for s in e["source_ids"]]))
    P.append(dict(name=nm, file_stem="track1_carina_WDS" + wid, source_ids=[str(s) for s in e["source_ids"]], dpc=e["distance_pc"],
                  title="%s: catalogued, FAILS the Gaia DR3 tests (%s)" % (e["name"], codes(e.get("fails", ""))), note="Fails: " + e.get("fails", "")))
for f, v in (("audit_targets.json", T), ("pixel_check_targets.json", T), ("plate_targets.json", P)):
    json.dump(v, open(os.path.join(W, f), "w"), indent=1)
print(json.dumps(P, indent=1))
