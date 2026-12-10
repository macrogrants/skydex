"""Positional planet-list check, 60 arcsec: ExoFOP TOI and CTOI tables (fresh download, read only), NASA Exoplanet Archive ps and toi
tables (box query then exact separation), SIMBAD Harvard mirror 30 arcsec (all object types). Positive control: pi Men position.
Usage: 27_positional.py survivors.csv out.json"""
import sys, csv, io, json, math, requests
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}
def sep(a1, d1, a2, d2): return 3600 * math.hypot((a1 - a2) * math.cos(math.radians(d1)), d1 - d2)
def hms(s, hours):
    p = [float(x) for x in s.replace("+", "").split(":")]; sg = -1 if s.strip().startswith("-") else 1
    v = abs(p[0]) + p[1] / 60 + p[2] / 3600
    return v * 15 if hours else sg * v
def exofop(kind):
    r = requests.get("https://exofop.ipac.caltech.edu/tess/download_%s.php?sort=%s&output=csv" % (kind, kind), headers=UA, timeout=180); r.raise_for_status()
    rows = list(csv.DictReader(io.StringIO(r.text))); out = []
    for x in rows:
        try:
            a, d = (hms(x["RA"], True), hms(x["Dec"], False)) if ":" in x["RA"] else (float(x["RA"]), float(x["Dec"]))
            out.append((a, d, x.get("TOI") or x.get("CTOI"), x["TIC ID"]))
        except Exception: pass
    return out
def ea(ra, dec):
    res = []
    for tab, col in (("ps", "pl_name"), ("toi", "toi")):
        q = "select distinct %s,ra,dec from %s where ra between %f and %f and dec between %f and %f" % (col, tab, ra - 0.05, ra + 0.05, dec - 0.02, dec + 0.02)
        r = requests.get("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", params={"query": q, "format": "csv"}, headers=UA, timeout=120)
        if r.status_code != 200 or "ERROR" in r.text[:200].upper(): return "error", r.text[:100]
        for x in list(csv.reader(io.StringIO(r.text)))[1:]:
            if x and sep(ra, dec, float(x[1]), float(x[2])) < 60: res.append("%s:%s" % (tab, x[0]))
    return ("match" if res else "no_match"), "; ".join(sorted(set(res)))
import importlib
N = importlib.import_module("09_novelty_final")
def simbad(ra, dec, rad=30):
    st, tx, refs = N.simbad("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", ra, dec, rad)
    return st, tx, "; ".join("%s %s" % (b, t[:60]) for b, t in refs)[:600]
PI = (84.291188, -80.469119)
toi = exofop("toi"); ctoi = exofop("ctoi")
def near(tab, ra, dec): return "; ".join("%s (TIC %s, %.0f as)" % (n, t, sep(ra, dec, a, d)) for a, d, n, t in tab if abs(d - dec) < 0.02 and sep(ra, dec, a, d) < 60)
C = dict(toi_rows=len(toi), ctoi_rows=len(ctoi), toi_pos_pi_Men=near(toi, *PI), ctoi_pos_first_row=near(ctoi, ctoi[0][0], ctoi[0][1])[:80] if ctoi else "", ea_pos_pi_Men=ea(*PI), simbad_pos_pi_Men=simbad(*PI), simbad_neg=simbad(10.0, 10.0, 5), ea_neg=ea(10.0, 10.0))
out = dict(controls=C, stars={})
for r in csv.DictReader(open(sys.argv[1])):
    ra, dec = float(r["ra"]), float(r["dec"])
    out["stars"][r["tic"]] = dict(toi_60as=near(toi, ra, dec), ctoi_60as=near(ctoi, ra, dec), exoplanet_archive_60as=ea(ra, dec), simbad_30as=simbad(ra, dec))
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
