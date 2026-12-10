"""Step 10: second-pass 'is it already known?' for stars that pass the light-curve criteria (pre_survivors.csv).
Combines: Gaia DR4 (09a output), SIMBAD types + bibliography (09b output), ASAS-SN variable catalogue (II/366 file),
ExoFOP TOI and CTOI tables, Prizmic (2026) new-EB table, and the live Villanova TESS EB list (one page per TIC).
A star is dropped as already known if any source lists it as eclipsing, transiting or variable of any kind (rules below).
Lookup errors are kept apart: a star with an error in any layer is not counted as unknown.
Usage: 10_known2.py pre_survivors.csv dr4.csv simbad.csv [out.csv, default known2.csv]"""
import csv, sys, gzip, math, re, time, requests, collections, json, os
pre = list(csv.DictReader(open(sys.argv[1])))
dr4 = {r["source_id"]: r for r in csv.DictReader(open(sys.argv[2]))}
sim = {r["tic"]: r for r in csv.DictReader(open(sys.argv[3]))}
def sep(ra1, d1, ra2, d2): return 3600 * math.hypot((ra1 - ra2) * math.cos(math.radians(d1)), d1 - d2)
# ASAS-SN (687,695 rows expected)
asn = collections.defaultdict(list); n = 0
with gzip.open("cats/asassn_catv2021.dat.gz", "rt", errors="replace") as f:
    for l in f:
        p = l.split("|")
        try: a, d = float(p[3]), float(p[4])
        except Exception: continue
        n += 1; asn[int(d * 10 // 1)].append((a, d, p[1].strip(), p[10].strip(), p[9].strip()))
assert n == 687695, n
def asq(ra, dec, rad=10.0):
    return [(n_, t, p) for k in (-1, 0, 1) for a, d, n_, t, p in asn.get(int(dec * 10 // 1) + k, []) if sep(a, d, ra, dec) <= rad]
assert asq(17.71208, 48.10833) and not asq(10.0, 10.0)                       # controls
toi = {r["TIC ID"]: r["TOI"] for r in csv.DictReader(open("cats/toi.csv"))}; ctoi = {r["TIC ID"]: r["CTOI"] for r in csv.DictReader(open("cats/ctoi.csv"))}
assert "261136679" in toi and len(toi) > 5000 and len(ctoi) > 2000            # pi Men is a TOI
priz = {r["tic"] for r in csv.DictReader(open("cats/prizmic/x/tables/table1_new_ebs.csv"))}; assert len(priz) == 24
def villanova(tic):
    for k in range(2):
        try:
            r = requests.get(f"https://tessebs.villanova.edu/{int(tic):010d}", headers={"User-Agent": "python-requests (tess-eb-search)"}, timeout=40)
            if r.status_code == 200: return "match" if (len(r.text) > 3000 and ("%010d" % int(tic)) in r.text) else "no_match"
        except Exception: pass
        time.sleep(3)
    return "error"
vc = (villanova(185259483), villanova(123)); print("Villanova controls (expect match, no_match):", vc, flush=True)
vill_ok = vc == ("match", "no_match")
cache = {}
if os.path.exists("villanova_cache.json"): cache = json.load(open("villanova_cache.json"))
SIMBAD_VAR = {"V*", "Ro*", "RS*", "BY*", "Pu*", "dS*", "gD*", "LP*", "Er*", "Ir*", "Ce*", "cC*", "RR*", "bC*", "a2*", "SX*", "WV*", "Mi*", "Or*", "CV*", "No*", "HB*", "El*", "EB*", "Psr"}
TITLE = re.compile(r"eclips|ellipsoidal|variab|transit(?!ing Exoplanet Survey)", re.I)
out = []
for r in pre:
    tic, sid = r["tic"], r["source_id"]; ra, dec = float(r["ra"]), float(r["dec"])
    o = dict(tic=tic, source_id=sid); known = []; errs = []
    d = dr4.get(sid)
    if d is None or d["dr4_status"] != "ok": errs.append("gaia_dr4")
    else:
        o.update(dr4_source_id=d["dr4_source_id"], dr4_vari_eb=d["dr4_vari_eb"], dr4_eb_period=d["dr4_eb_period"], dr4_class=d["dr4_class"], dr4_nss=d["dr4_nss"])
        if d["dr4_vari_eb"] == "1": known.append("GaiaDR4_vari_EB")
        if "ECL" in d["dr4_class"]: known.append("GaiaDR4_class_ECL")
        # rule added 2026-12-09 22:20 EST after an audit of the first final list: any Gaia DR4 variability class counts as known
        elif re.findall(r"([A-Za-z_]+)\(", d["dr4_class"]): known.append("GaiaDR4_variable_class_other")
        if "Eclipsing" in d["dr4_nss"]: known.append("GaiaDR4_NSS_Eclipsing")
    s = sim.get(tic)
    if s is None: errs.append("simbad")
    else:
        o.update(simbad_host=s["simbad_host"], simbad_objects=s["simbad_objects"], simbad_nrefs=s["simbad_nrefs"])
        if s["simbad_eclipsing_type"] == "1": known.append("SIMBAD_type")
        ots = set(x for m in re.finditer(r"\[([^;\]]*); ([^\]]*)\]", s["simbad_objects"]) for x in [m.group(1)] + m.group(2).split(","))
        if ots & SIMBAD_VAR: known.append("SIMBAD_variable_type_other")      # same late rule: any SIMBAD variable-star type
        hits = [x for x in s["simbad_refs_eclips"].split(" || ") if x and TITLE.search(x.split(" ", 1)[1] if " " in x else "")]
        o["simbad_lit_hits"] = " || ".join(hits)
        if hits: known.append("SIMBAD_literature")
        if "Pl?" in s["simbad_objects"] or "TOI-" in s["simbad_objects"]: known.append("SIMBAD_planet_candidate")
    a = asq(ra, dec); o["asassn"] = "; ".join(f"{x[0]} [{x[1]}] P={x[2]}" for x in a)
    if a: known.append("ASAS-SN")
    o["toi"] = toi.get(tic, ""); o["ctoi"] = ctoi.get(tic, "")
    if o["toi"]: known.append("TOI")
    if o["ctoi"]: known.append("CTOI")
    if tic in priz: known.append("Prizmic2026")
    if vill_ok:
        if cache.get(tic) not in ("match", "no_match"): cache[tic] = villanova(tic); time.sleep(0.5)
        o["villanova_live"] = cache[tic]
        if cache[tic] == "match": known.append("Villanova_live")
        if cache[tic] == "error": errs.append("villanova")
    else:
        o["villanova_live"] = "error"; errs.append("villanova")
    o["known2"] = "|".join(known); o["lookup_errors"] = "|".join(errs)
    out.append(o)
json.dump(cache, open("villanova_cache.json", "w"))
keys = []
for o in out:
    for k in o:
        if k not in keys: keys.append(k)
OUTF = sys.argv[4] if len(sys.argv) > 4 else "known2.csv"
w = csv.DictWriter(open(OUTF, "w"), fieldnames=keys); w.writeheader(); w.writerows(out)
c = collections.Counter()
for o in out:
    for k in o["known2"].split("|"):
        if k: c[k] += 1
print("LC-pass", len(out), "known", sum(1 for o in out if o["known2"]), "errors", sum(1 for o in out if o["lookup_errors"]),
      "unknown", sum(1 for o in out if not o["known2"] and not o["lookup_errors"]))
print(dict(c))
