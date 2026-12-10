"""Step 5c: Kostov et al. 2025 (ApJS 279, 50; VizieR J/ApJS/279/50), "TESS Ten Thousand" eclipsing-binary catalogue and its
list of ~1.2 million machine-selected eclipsing-binary candidates. A queued star within 10 arcsec of an entry is dropped as already
listed; an entry 10-63 arcsec away is dropped as a listed neighbour (the same eclipses seen in a nearby TIC entry).
Positive control: the table's own first row; negative control: an empty position.
Usage: 05c_kostov.py queue.csv kostov.csv"""
import sys, csv, os, json, importlib
from concurrent.futures import ThreadPoolExecutor
N = importlib.import_module("09_novelty_final")
SRC = "J/ApJS/279/50"
def one(r):
    fn = "kostov_cache/%s.json" % r["tic"]
    if os.path.exists(fn): return json.load(open(fn))
    o = dict(tic=r["tic"], status="ok", near="", nb="")
    try:
        b = N._viz_rows([("-source", SRC), ("-c", "%.6f %+.6f" % (float(r["ra"]), float(r["dec"]))), ("-c.rs", "63"), ("-out.max", "50"), ("-out.add", "_r"), ("-out", "TIC"), ("-out", "Tmag")])
        if b is None: o["status"] = "error"
        else:
            o["near"] = ";".join("TIC %s r=%s" % (x.get("TIC", "?"), x["_r"]) for x in b if float(x["_r"]) <= 10)
            o["nb"] = ";".join("TIC %s r=%s T=%s" % (x.get("TIC", "?"), x["_r"], x.get("Tmag", "")) for x in b if float(x["_r"]) > 10)
    except Exception as e: o["status"] = "error"
    if o["status"] == "ok": json.dump(o, open(fn, "w"))
    return o
if __name__ == "__main__":
    os.makedirs("kostov_cache", exist_ok=True)
    assert N.viz_source_control(SRC) == "ok", "Kostov positive control failed"
    assert N._viz_rows([("-source", SRC), ("-c", "10.0 +10.0"), ("-c.rs", "10"), ("-out", "_r")]) == [], "negative control failed"
    rows = list(csv.DictReader(open(sys.argv[1])))
    with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, rows))
    w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=["tic", "status", "near", "nb"]); w.writeheader(); w.writerows(out); del w
    print("rows", len(out), "errors", sum(o["status"] != "ok" for o in out), "listed", sum(bool(o["near"]) for o in out), "listed neighbour only", sum(bool(o["nb"]) and not o["near"] for o in out))
