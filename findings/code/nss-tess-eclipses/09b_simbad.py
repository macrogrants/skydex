"""Step 9b: SIMBAD in bulk (TAP upload, 10 arcsec cone) for a candidate list with ra, dec columns.
Tries Strasbourg first, falls back to the Harvard mirror; records which answered. Positive control: FU Pup
must come back as an eclipsing binary; negative control: an empty position must return nothing.
Usage: 09b_simbad.py cands.csv out.csv"""
import csv, sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tap import tap
from astropy.table import Table
URLS = [("strasbourg", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"), ("harvard_mirror", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync")]
rows = list(csv.DictReader(open(sys.argv[1])))
up = Table({"tic": [int(r["tic"]) for r in rows] + [-1, -2], "ra": [float(r["ra"]) for r in rows] + [116.54204006622017, 10.0],
            "dec": [float(r["dec"]) for r in rows] + [-16.10076483889331, 10.0]})
res = None
for name, url in URLS:
    try:
        t = tap(url, "SELECT u.tic, b.oid, b.main_id, b.otype, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', u.ra, u.dec))*3600 AS d "
                     "FROM TAP_UPLOAD.u AS u JOIN basic AS b ON 1 = CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', u.ra, u.dec, 0.0027778))", upload=("u", up), tries=2)
        oids = sorted({int(x) for x in t["oid"]})
        ot = {}; rf = {}
        for i in range(0, len(oids), 300):
            lst = ",".join(map(str, oids[i:i + 300]))
            for r in tap(url, f"SELECT oidref, otype FROM otypes WHERE oidref IN ({lst})", tries=2): ot.setdefault(int(r["oidref"]), set()).add(str(r["otype"]))
            for r in tap(url, f"SELECT h.oidref, r.bibcode, r.title FROM has_ref AS h JOIN ref AS r ON r.oidbib = h.oidbibref WHERE h.oidref IN ({lst})", tries=2):
                rf.setdefault(int(r["oidref"]), []).append((str(r["bibcode"]), str(r["title"])))
        res = (name, t, ot, rf); break
    except Exception as e:
        print(name, "failed:", str(e)[:120].replace("\n", " "), flush=True)
if res is None: sys.exit("SIMBAD unavailable on both hosts: no result written")
name, t, ot, rf = res
by = {}
for r in t: by.setdefault(int(r["tic"]), []).append(r)
ctrl = by.get(-1, [])
pos = any(("EB*" in ot.get(int(r["oid"]), set()) or str(r["otype"]) == "EB*") for r in ctrl); neg = -2 not in by
print("host:", name, "| positive control FU Pup eclipsing:", pos, [str(r["main_id"]) for r in ctrl], "| negative control empty:", neg)
if not (pos and neg): sys.exit("SIMBAD controls failed: no result written")
ECL = {"EB*", "El*", "EclBin", "ELL"}
out = []
for r0 in rows:
    tic = int(r0["tic"]); m = by.get(tic, [])
    o = dict(tic=tic, simbad_host=name, simbad_n=len(m))
    o["simbad_objects"] = " || ".join(f"{r['main_id']} [{r['otype']}; {','.join(sorted(ot.get(int(r['oid']), set())))}] refs={r['nbref']} d={float(r['d']):.1f}" for r in m)
    types = set().union(*[ot.get(int(r["oid"]), set()) | {str(r["otype"])} for r in m]) if m else set()
    o["simbad_eclipsing_type"] = int(bool(types & ECL))
    refs = [x for r in m for x in rf.get(int(r["oid"]), [])]
    o["simbad_nrefs"] = len(refs)
    o["simbad_refs_eclips"] = " || ".join(f"{b} {ti[:90]}" for b, ti in refs if re.search(r"eclips|ellipsoidal|variab|transit", ti, re.I))
    o["simbad_bibcodes"] = " ".join(sorted({b for b, ti in refs}))
    out.append(o)
w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print("rows", len(out), "with SIMBAD object", sum(1 for o in out if o["simbad_n"]), "eclipsing otype", sum(o["simbad_eclipsing_type"] for o in out), "refs mentioning eclips/transit", sum(1 for o in out if o["simbad_refs_eclips"]))
