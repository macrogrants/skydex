"""Step 6: is the signal already known? Run on the day, each path with a positive control. A failed lookup is
recorded as an error, never as a non-match. Usage: 06_novelty.py vet.csv -> novelty.csv, novelty_controls.json"""
import csv, sys, json, re, time, requests, os
from astropy.table import Table
from tap import tap, GAIA
UA = {"User-Agent": "python-requests (tess-search)"}
SIM = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
rows = [r for r in csv.DictReader(open(sys.argv[1])) if r.get("vet_status") == "ok"]
CT = {}
def sep(ra1, de1, ra2, de2):
    import math
    return 3600 * math.hypot((ra1 - ra2) * math.cos(math.radians(de1)), de1 - de2)
# ---- TOI, CTOI, NASA Exoplanet Archive (local tables fetched today) ----
toi = list(csv.DictReader(open("cats/toi.csv"))); ctoi = list(csv.DictReader(open("cats/ctoi.csv"))); nea = list(csv.DictReader(open("cats/nea.csv")))
def hms(s, hours):
    try:
        if ":" not in s: return float(s)
        sg = -1 if s.strip().startswith("-") else 1; a, b, c = [abs(float(x)) for x in s.split(":")]
        return sg * (a + b / 60 + c / 3600) * (15 if hours else 1)
    except Exception: return float("nan")
toi_pos = [(r["TIC ID"].strip(), "TOI " + r["TOI"], hms(r["RA"], True), hms(r["Dec"], False), r.get("Period (days)", "")) for r in toi]
ctoi_pos = [(r["TIC ID"].strip(), "CTOI " + r["CTOI"], hms(r["RA"], True), hms(r["Dec"], False), r.get("Period (days)", "")) for r in ctoi]
nea_pos = [(r["tic_id"].replace("TIC ", "").strip(), r["pl_name"], float(r["ra"] or "nan"), float(r["dec"] or "nan"), r["pl_orbper"]) for r in nea]
CT["toi"] = "ok" if any(t[0] == "261136679" for t in toi_pos) else "FAILED"          # pi Men
CT["ctoi_rows"] = len(ctoi_pos); CT["nea"] = "ok" if any(n[1].startswith("TRAPPIST-1") for n in nea_pos) else "FAILED"
def local(tic, ra, dec, lst):
    return "; ".join(f"{n} P={p} ({'same TIC' if t == tic else '%.0f arcsec' % sep(ra, dec, a, d)})" for t, n, a, d, p in lst if t == tic or (a == a and sep(ra, dec, a, d) < 42))
# ---- MAST TCEs ----
def tce(tic):
    try:
        r = requests.get(f"https://exo.mast.stsci.edu/api/v0.1/dvdata/tess/{tic}/tces/", headers=UA, timeout=60)
        if r.status_code != 200: return "error", f"HTTP {r.status_code}"
        t = r.json().get("TCE", [])
        return ("match", " ".join(t)) if t else ("no_match", "")
    except Exception as e: return "error", repr(e)[:80]
CT["tce"] = [tce(261136679)[0], tce(999999999999)[0]]
# ---- VSX through VizieR, and SIMBAD (CfA mirror), in one upload each ----
def vsx(ra, dec):
    try:
        r = requests.get(VIZ, params={"-source": "B/vsx/vsx", "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "20", "-out": "Name,Type,Period", "-out.max": "5"}, headers=UA, timeout=60)
        if r.status_code != 200 or "VizieR" not in r.text[:200] or "#INFO\tError" in r.text: return "error", ""
        L = [l for l in r.text.split("\n") if l and not l.startswith("#")]
        i = [k for k, l in enumerate(L) if l.startswith("---")]
        hit = [" ".join(l.split()) for l in L[i[0] + 1:]] if i else []
        return ("match", "; ".join(hit)) if hit else ("no_match", "")
    except Exception as e: return "error", repr(e)[:80]
CT["vsx"] = [vsx(116.54204006622017, -16.10076483889331)[0], vsx(10.0, 10.0)[0]]       # FU Pup, empty field
up = Table({"tic": [int(r["tic"]) for r in rows] + [-1, -2], "ra": [float(r["ra"]) for r in rows] + [116.54204006622017, 10.0], "dec": [float(r["dec"]) for r in rows] + [-16.10076483889331, 10.0]})
sim = {}
try:
    t = tap(SIM, "SELECT u.tic, b.oid, b.main_id, b.otype, b.nbref FROM TAP_UPLOAD.u AS u JOIN basic AS b ON 1 = CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', u.ra, u.dec, 0.0041667))", upload=("u", up), tries=2)
    oids = sorted({int(x) for x in t["oid"]}); ot = {}; rf = {}
    for i in range(0, len(oids), 300):
        lst = ",".join(map(str, oids[i:i + 300]))
        for r in tap(SIM, f"SELECT oidref, otype FROM otypes WHERE oidref IN ({lst})", tries=2): ot.setdefault(int(r["oidref"]), set()).add(str(r["otype"]))
        for r in tap(SIM, f"SELECT h.oidref, r.bibcode, r.title FROM has_ref AS h JOIN ref AS r ON r.oidbib = h.oidbibref WHERE h.oidref IN ({lst})", tries=2):
            rf.setdefault(int(r["oidref"]), []).append((str(r["bibcode"]), str(r["title"])))
    for r in t: sim.setdefault(int(r["tic"]), []).append((str(r["main_id"]), str(r["otype"]), sorted(ot.get(int(r["oid"]), [])), rf.get(int(r["oid"]), [])))
    CT["simbad"] = "ok" if (-1 in sim and -2 not in sim) else "FAILED"
except Exception as e:
    CT["simbad"] = "FAILED " + repr(e)[:80]
VAR = {"V*", "Ro*", "RS*", "BY*", "Pu*", "dS*", "gD*", "LP*", "Er*", "Ir*", "Ce*", "RR*", "bC*", "CV*", "El*", "EB*", "Pl", "Pl?", "SB*"}
TITLE = re.compile(r"eclips|transit(?!ing Exoplanet Survey)|planet|variab|rotation period", re.I)
# ---- Gaia DR3 / DR4 variability and NSS ----
ids = sorted({r["gaia_dr3"] for r in rows if r.get("gaia_dr3")}); g3 = {}; g4 = {}
try:
    if ids:
        for r in tap(GAIA, f"SELECT source_id, best_class_name, best_class_score FROM gaiadr3.vari_classifier_result WHERE source_id IN ({','.join(ids)})", tries=3): g3[str(r["source_id"])] = f"{r['best_class_name']}({float(r['best_class_score']):.2f})"
    CT["gaia_dr3"] = "ok"
except Exception as e: CT["gaia_dr3"] = "FAILED " + repr(e)[:80]
try:
    C0 = "5718992633890406912"; nb = {}
    for r in tap(GAIA, f"SELECT dr3_source_id, source_id, angular_distance FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({','.join(ids + [C0])})", tries=3):
        k = str(r["dr3_source_id"])
        if k not in nb or float(r["angular_distance"]) < nb[k][1]: nb[k] = (str(r["source_id"]), float(r["angular_distance"]))
    lst = ",".join(v[0] for v in nb.values()); cl = {}; ns = {}
    for r in tap(GAIA, f"SELECT source_id, classifier_best_class_name, classifier_best_class_prob FROM gaiadr4.vari_classifier_result WHERE source_id IN ({lst})", tries=3): cl.setdefault(str(r["source_id"]), []).append(f"{r['classifier_best_class_name']}({float(r['classifier_best_class_prob']):.2f})")
    for r in tap(GAIA, f"SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({lst})", tries=3): ns.setdefault(str(r["source_id"]), []).append(f"{r['solution_type']} P={float(r['period']):.4f}")
    for k, (d, a) in nb.items(): g4[k] = ("; ".join(cl.get(d, [])), "; ".join(ns.get(d, [])))
    CT["gaia_dr4"] = "ok" if "ECL" in g4.get(C0, ("", ""))[0] else "FAILED control"
except Exception as e: CT["gaia_dr4"] = "FAILED " + repr(e)[:80]
# ---- arXiv by TIC ----
def arxiv(q):
    try:
        r = requests.get("https://export.arxiv.org/api/query", params={"search_query": q, "max_results": 5}, headers=UA, timeout=40)
        if r.status_code != 200 or "<feed" not in r.text: return "error", f"HTTP {r.status_code}"
        tt = re.findall(r"<entry>.*?<id>(.*?)</id>.*?<title>(.*?)</title>", r.text, re.S)
        return ("match" if tt else "no_match"), "; ".join(f"{a.split('/')[-1]} {' '.join(b.split())[:70]}" for a, b in tt)
    except Exception as e: return "error", repr(e)[:80]
a1 = arxiv('all:"TIC 470710327"'); time.sleep(3.2); a0 = arxiv('all:"TIC 999999999999"'); time.sleep(3.2); CT["arxiv"] = [a1[0], a0[0]]
out = []
for r in rows:
    tic = r["tic"]; ra, dec = float(r["ra"]), float(r["dec"]); o = dict(tic=tic); known = []; err = []
    o["toi"] = local(tic, ra, dec, toi_pos); o["ctoi"] = local(tic, ra, dec, ctoi_pos); o["nea"] = local(tic, ra, dec, nea_pos)
    for k in ("toi", "ctoi", "nea"):
        if o[k]: known.append(k.upper())
    st, tx = tce(tic); o["tce"] = tx if st != "error" else "error"; time.sleep(0.5)
    if st == "match": known.append("MAST_TCE")
    if st == "error" or CT["tce"] != ["match", "no_match"]: err.append("tce")
    st, tx = vsx(ra, dec); o["vsx"] = tx if st != "error" else "error"; time.sleep(0.5)
    if st == "match": known.append("VSX")
    if st == "error" or CT["vsx"] != ["match", "no_match"]: err.append("vsx")
    if CT["simbad"] != "ok": err.append("simbad"); o["simbad"] = "error"
    else:
        m = sim.get(int(tic), []); o["simbad"] = "; ".join(f"{a} [{b}; {','.join(c)}] refs={len(d)}" for a, b, c, d in m)
        o["simbad_titles"] = " || ".join(f"{bc} {ti}" for a, b, c, d in m for bc, ti in d if TITLE.search(ti))[:1500]
        o["simbad_all_titles"] = " || ".join(f"{bc} {ti}" for a, b, c, d in m for bc, ti in d)[:6000]
        if any((set(c) | {b}) & VAR for a, b, c, d in m): known.append("SIMBAD_type")
        if o["simbad_titles"]: known.append("SIMBAD_literature")
    g = r.get("gaia_dr3", ""); o["gaia_dr3_class"] = g3.get(g, ""); o["gaia_dr3_var_flag"] = r.get("gaia_var_flag", ""); o["gaia_dr4_class"], o["gaia_dr4_nss"] = g4.get(g, ("", ""))
    # a classifier row with no class name ("--(nan)") is not a variability class (bug fixed 2026-12-10 14:10 UTC)
    if re.search(r"[A-Za-z_]+\(", o["gaia_dr3_class"]) or o["gaia_dr3_var_flag"] == "VARIABLE" or re.search(r"[A-Za-z_]+\(", o["gaia_dr4_class"]): known.append("Gaia_variable")
    if not CT["gaia_dr3"].startswith("ok") or not CT["gaia_dr4"].startswith("ok") or g not in g4: err.append("gaia")
    if CT["arxiv"] == ["match", "no_match"]:
        st, tx = arxiv(f'all:"TIC {tic}"'); time.sleep(3.2); o["arxiv"] = tx if st != "error" else "error"
        if st == "match": known.append("arXiv")
        if st == "error": err.append("arxiv")
    else: err.append("arxiv"); o["arxiv"] = "error"
    o["known"] = "|".join(known); o["lookup_errors"] = "|".join(err); out.append(o)
    print(tic, "known:", o["known"] or "-", "errors:", o["lookup_errors"] or "-", flush=True)
json.dump(CT, open("novelty_controls.json", "w"), indent=1); print(CT)
if out:
    keys = list(dict.fromkeys(k for r in out for k in r)); w = csv.DictWriter(open("novelty.csv", "w"), fieldnames=keys, restval=""); w.writeheader(); w.writerows(out)
