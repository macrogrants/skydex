"""Step 5b: wide-radius check for the queue. In crowded fields a bright catalogued eclipsing binary several TESS pixels away can
imprint its eclipses on a target's light curve. For each queued hit: every Gaia DR3 classified variable / eclipsing binary and every
VSX and ASAS-SN variable within 150 arcsec; a catalogued period equal to the hit period (P, P/2 or 2P within 1%) drops the hit.
Usage: 05b_wide.py queue.csv wide.csv"""
import sys, csv, io, os, re, json, time, requests, importlib
from concurrent.futures import ThreadPoolExecutor
K = importlib.import_module("05_known_hits")
def gaia_wide(ra, dec, rad=150.0):
    q = ("SELECT g.source_id, DISTANCE(POINT('ICRS', g.ra, g.dec), POINT('ICRS', %.7f, %.7f))*3600 AS sep, g.phot_g_mean_mag AS g, c.best_class_name AS cls, e.frequency AS eb_freq "
         "FROM gaiadr3.vari_classifier_result AS c JOIN gaiadr3.gaia_source AS g ON g.source_id = c.source_id LEFT JOIN gaiadr3.vari_eclipsing_binary AS e ON e.source_id = c.source_id "
         "WHERE 1 = CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) ORDER BY sep" % (ra, dec, ra, dec, rad / 3600))
    for k in range(3):
        try:
            r = requests.post(K.GAIA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=K.UA, timeout=120)
            if r.status_code == 200 and r.text.startswith("source_id"): return list(csv.DictReader(io.StringIO(r.text)))
        except Exception: pass
        time.sleep(4 * (k + 1))
    return None
def match(P, q, tol=0.01): return q > 0 and any(abs(P / q - r) < tol * r for r in (0.5, 1.0, 2.0))
def one(r):
    fn = "wide_cache/%s.json" % r["tic"]
    if os.path.exists(fn): return json.load(open(fn))
    ra, dec = float(r["ra"]), float(r["dec"]); Ps = [float(r["P"])] + ([float(r["ls_P"])] if r.get("ls_P") not in ("", None, "nan") else [])
    o = dict(tic=r["tic"], errors="", wide_match="", n_gaia_var_150=0, n_vsx_150=0)
    g = gaia_wide(ra, dec); v = K.viz(ra, dec, 150.0)
    if g is None: o["errors"] += "gaia_wide|"
    if v is None: o["errors"] += "vizier_wide|"
    m = []
    for x in g or []:
        if x["eb_freq"]:
            q = 1 / float(x["eb_freq"])
            if any(match(P, q) for P in Ps): m.append("Gaia DR3 %s [%s] P=%.6f sep=%.1f G=%s" % (x["source_id"], x["cls"], q, float(x["sep"]), x["g"]))
    for k in ("vsx", "asassn"):
        for x in (v or {}).get(k, []):
            try: q = float(x.get(K.SRC[k][1][2], ""))
            except ValueError: continue
            if any(match(P, q) for P in Ps): m.append("%s %s [%s] P=%.6f sep=%s" % (k, x.get(K.SRC[k][1][0]), x.get(K.SRC[k][1][1]), q, x["_r"]))
    o["wide_match"] = " || ".join(m); o["n_gaia_var_150"] = len(g or []); o["n_vsx_150"] = len((v or {}).get("vsx", []))
    if not o["errors"]: json.dump(o, open(fn, "w"))
    return o
if __name__ == "__main__":
    os.makedirs("wide_cache", exist_ok=True)
    rows = list(csv.DictReader(open(sys.argv[1])))
    with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, rows))
    w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=["tic", "errors", "wide_match", "n_gaia_var_150", "n_vsx_150"]); w.writeheader(); w.writerows(out)
    print("rows", len(out), "errors", sum(1 for o in out if o["errors"]), "wide period match", sum(1 for o in out if o["wide_match"]))
