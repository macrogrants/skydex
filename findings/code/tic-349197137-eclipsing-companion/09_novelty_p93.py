"""[p93 copy, 2026-12-11 ~03:40 EST, after the coordinator warned that the VizieR CfA mirror returns empty replies: (1) a VizieR reply
with an Error= line or without a table is a failed lookup; (2) each table is self-tested again immediately before every cone, and the cone
is counted only if that control passes; (3) cone radius 21 arcsec (was 10). Otherwise identical to 09_novelty_final.py.]
Step 9: per-candidate novelty check on the day, for the stars that survive vetting. Every query path is first run on a
positive control (and a negative control where that makes sense). Every lookup returns match / no_match / error; an error is never
counted as a non-match. Paths:
  SIMBAD (TAP cone 10 arcsec, object types and bibliography; Strasbourg and the Harvard mirror), Gaia DR4 variability and NSS tables
  through dr3_neighbourhood, a list of VizieR variability tables (Harvard mirror, 10 arcsec cone; each table self-tested by asking for its own first row back:
  VSX, GCVS, ASAS-SN, ASAS-3, ATLAS, ZTF, WISE, TESS EB, Gaia DR3 variability, OGLE bulge and disk binaries, KELT and others), AAVSO VSX live API (10 and 63 arcsec), the live Villanova TESS
  EB list, ExoFOP TOI and CTOI tables (fresh download), arXiv full-text API by TIC and Gaia identifier.
Usage: 09_novelty_final.py survivors.csv novelty.csv novelty_log.json   (survivors.csv: tic, ra, dec, gaia_source_id)"""
import csv, sys, os, json, time, re, io, requests, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tap import tap, GAIA, UA
SIM = [("strasbourg", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"), ("harvard", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync")]
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
LOG = {"run_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "controls": {}}
VARPAT = re.compile(r"variab|eclips|binar|period|rotat|pulsat|transit|OGLE|ASAS|ZTF|ATLAS|flare|TESS|Kepler|K2|WISE cat.*var|light curve|Cepheid|RR Lyr|delta Sct|spectroscop", re.I)
STD = re.compile(r"Gaia (E?DR[1-4]|DR3 Part)|TESS Input Catalog|GaiaSimu|StarHorse|Distances to|unWISE|CatWISE|AllWISE|WISE All-Sky|ATLAS all-sky stellar ref|Guide Star|2MASS|USNO|PPMXL|NOMAD", re.I)
def vsx_live(ra, dec, rad=10.0):
    try:
        r = requests.get("https://vsx.aavso.org/index.php", params=dict(view="api.list", ra=ra, dec=dec, radius=rad / 3600.0, format="json"), headers=UA, timeout=40)
        if r.status_code != 200 or not r.text.lstrip().startswith("{"): return "error", "HTTP %s / non-JSON" % r.status_code
        o = r.json().get("VSXObjects")
        if not o: return "no_match", ""
        o = o["VSXObject"]; o = o if isinstance(o, list) else [o]
        return "match", "; ".join(f"{x.get('Name')} [{x.get('VariabilityType')}] P={x.get('Period')}" for x in o)
    except Exception as e: return "error", repr(e)[:100]
def simbad(url, ra, dec, rad=10.0):
    try:
        t = tap(url, f"SELECT b.oid, b.main_id, b.otype, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', {ra}, {dec}))*3600 AS d FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', {ra}, {dec}, {rad/3600.0})) = 1", tries=1, timeout=45)
        if len(t) == 0: return "no_match", "", []
        objs = []; refs = []
        for row in t:
            ot = tap(url, f"SELECT otype FROM otypes WHERE oidref = {row['oid']}", tries=1, timeout=45)
            rf = tap(url, f"SELECT r.bibcode, r.title FROM has_ref AS h JOIN ref AS r ON r.oidbib = h.oidbibref WHERE h.oidref = {row['oid']}", tries=1, timeout=45)
            objs.append(f"{row['main_id']} [{row['otype']}; all: {','.join(sorted(set(str(x) for x in ot['otype']))) if len(ot) else ''}] nbref={row['nbref']} d={float(row['d']):.1f}")
            refs += [(str(x["bibcode"]), str(x["title"])) for x in rf] if len(rf) else []
        return "match", " || ".join(objs), refs
    except Exception as e: return "error", str(e)[:120], []
def gaia_dr4(sid):
    out = {}
    try:
        n = tap(GAIA, f"SELECT source_id, angular_distance FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id = {sid} ORDER BY angular_distance", tries=2)
        if len(n) == 0: return dict(dr4_status="error", dr4_note="no DR4 neighbour")
        d4 = int(n["source_id"][0]); out["dr4_source_id"] = d4
        e = tap(GAIA, f"SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary WHERE source_id = {d4}", tries=2)
        c = tap(GAIA, f"SELECT classifier_name, classifier_best_class_name, classifier_best_class_prob FROM gaiadr4.vari_classifier_result WHERE source_id = {d4}", tries=2)
        o = tap(GAIA, f"SELECT solution_type, period FROM gaiadr4.nss_two_body_orbit WHERE source_id = {d4}", tries=2)
        out["dr4_vari_eb"] = int(len(e) > 0); out["dr4_eb_period"] = (1.0 / float(e["frequency"][0])) if len(e) else ""
        out["dr4_class"] = "; ".join(f"{r['classifier_name']}:{r['classifier_best_class_name']}({float(r['classifier_best_class_prob']):.2f})" for r in c) if len(c) else ""
        out["dr4_nss"] = "; ".join(f"{r['solution_type']} P={float(r['period']):.5f}" for r in o) if len(o) else ""
        out["dr4_status"] = "ok"
    except Exception as ex:
        out["dr4_status"] = "error"; out["dr4_note"] = str(ex)[:150]
    return out
VSRC = ["B/vsx/vsx", "B/gcvs/gcvs_cat", "II/366/catv2021", "II/264/asas3", "J/AJ/156/241/table4", "J/ApJS/249/18/table2", "J/ApJS/237/28/table2",
        "J/ApJS/258/16/tess-ebs", "I/358/vclassre", "I/358/veb", "I/358/varisum", "I/358/vrm", "J/AcA/66/405", "J/AcA/63/115",
        "J/ApJS/279/50", "J/A+A/652/A120", "J/ApJS/268/4", "J/MNRAS/503/200", "J/ApJS/247/44", "J/MNRAS/469/3688", "J/ApJS/213/9"]
def _viz_rows(params):
    r = requests.get(VIZ, params=params, headers=UA, timeout=90)
    if r.status_code != 200 or not r.text.startswith("#") or "Error=" in r.text: return None
    rows = []; hdr = None; st = 0
    for l in r.text.split("\n"):
        if l.startswith("#Name:"): st = 0; hdr = None; continue
        if l.startswith("#"): continue
        if not l.strip(): st = 0 if st >= 3 else st; continue
        if st == 0: hdr = l.split("\t"); st = 1
        elif st in (1, 2): st += 1
        else: rows.append(dict(zip(hdr, [x.strip() for x in l.split("\t")])))
    return rows
def viz_source_control(src):
    """Self-test of one VizieR table: take its first row and ask for it back by position. Returns 'ok' or a reason."""
    try:
        a = _viz_rows([("-source", src), ("-out.max", "1"), ("-out", "_RAJ2000"), ("-out", "_DEJ2000"), ("-oc.form", "dec")])
        if not a: return "error: no rows / unknown table"
        ra, dec = float(a[0]["_RAJ2000"]), float(a[0]["_DEJ2000"])
        b = _viz_rows([("-source", src), ("-c", "%.6f %+.6f" % (ra, dec)), ("-c.rs", "3"), ("-out.max", "5"), ("-out", "_r")])
        return "ok" if b else "error: cone at own row returned nothing"
    except Exception as e: return "error: " + repr(e)[:80]
def viz_sources(ra, dec, ok_src, rad=21.0):
    """Cone search of each controlled VizieR table. Returns {src: n_rows or 'error'}."""
    out = {}
    for src in ok_src:
        try:
            if viz_source_control(src) != "ok": out[src] = "error"; continue
            b = _viz_rows([("-source", src), ("-c", "%.6f %+.6f" % (ra, dec)), ("-c.rs", str(rad)), ("-out.max", "20"), ("-out", "_r")])
            out[src] = "error" if b is None else len(b)
        except Exception as e: out[src] = "error"
    return out
def villanova(tic):
    try:
        r = requests.get(f"https://tessebs.villanova.edu/{int(tic):010d}", headers=UA, timeout=40)
        if r.status_code != 200: return "error", f"HTTP {r.status_code}"
        return ("match" if (len(r.text) > 3000 and ("%010d" % int(tic)) in r.text) else "no_match"), f"page {len(r.text)} bytes"
    except Exception as e: return "error", repr(e)[:100]
def arxiv(q):
    try:
        r = requests.get("https://export.arxiv.org/api/query", params={"search_query": f'all:"{q}"', "max_results": 5}, headers=UA, timeout=40)
        if r.status_code != 200 or "<feed" not in r.text: return "error", f"HTTP {r.status_code}"
        tt = re.findall(r"<entry>.*?<id>(.*?)</id>.*?<title>(.*?)</title>", r.text, re.S)
        return ("match" if tt else "no_match"), "; ".join(f"{a.split('/')[-1]} {' '.join(b.split())[:70]}" for a, b in tt)
    except Exception as e: return "error", repr(e)[:100]
def exofop(kind):
    try:
        r = requests.get(f"https://exofop.ipac.caltech.edu/tess/download_{kind}.php?sort={kind}&output=csv", headers=UA, timeout=180)
        rows = list(csv.DictReader(io.StringIO(r.text)))
        return {x["TIC ID"]: x for x in rows}
    except Exception as e: return None
if __name__ == "__main__":
    rows = list(csv.DictReader(open(sys.argv[1]))); C = LOG["controls"]
    FU = (116.54204006622017, -16.10076483889331); EMPTY = (10.0, 10.0)      # FU Pup (EA); an empty high-latitude position
    C["vsx_live_pos"] = vsx_live(*FU); time.sleep(3); live_ok = C["vsx_live_pos"][0] == "match"
    sim_ok = {}
    for nm, url in SIM:
        print("control", nm, flush=True)
        s = simbad(url, *FU); C[f"simbad_{nm}_pos"] = s[:2]; C[f"simbad_{nm}_neg"] = simbad(url, *EMPTY)[:2]
        sim_ok[nm] = s[0] == "match" and "FU Pup" in s[1] and C[f"simbad_{nm}_neg"][0] == "no_match"
    C["vizier_tables"] = {}
    for src in VSRC:
        C["vizier_tables"][src] = viz_source_control(src); print("vizier table", src, C["vizier_tables"][src], flush=True)
    ok_src = [k for k, v in C["vizier_tables"].items() if v == "ok"]
    fu = viz_sources(*FU, ok_src); C["vizier_pos_FU_Pup"] = {k: v for k, v in fu.items() if v}; C["vizier_neg"] = {k: v for k, v in viz_sources(*EMPTY, ok_src).items() if v}
    C["villanova_pos"] = villanova(185259483); C["villanova_neg"] = villanova(123)
    vill_ok = C["villanova_pos"][0] == "match" and C["villanova_neg"][0] == "no_match"
    C["arxiv_pos"] = arxiv("TIC 470710327"); time.sleep(3); arx_ok = C["arxiv_pos"][0] == "match"
    try:
        e3 = tap(GAIA, "SELECT d.source_id FROM gaiadr4.dr3_neighbourhood AS d JOIN gaiadr4.vari_eclipsing_binary AS e ON e.source_id = d.source_id WHERE d.dr3_source_id = 5718992633890406912", tries=2)
        C["gaia_dr4_eb_pos_FU_Pup"] = int(len(e3))
    except Exception as ex: C["gaia_dr4_eb_pos_FU_Pup"] = "error " + str(ex)[:100]
    toi = exofop("toi"); ctoi = exofop("ctoi")
    C["toi_rows"] = len(toi) if toi else "error"; C["ctoi_rows"] = len(ctoi) if ctoi else "error"; C["toi_pos_TIC_261136679"] = bool(toi and "261136679" in toi)
    print(json.dumps(C, indent=1, default=str), flush=True)
    out = []
    for r in rows:
        tic, sid = r["tic"], r["gaia_source_id"]; ra, dec = float(r["ra"]), float(r["dec"])
        o = dict(tic=tic, gaia_source_id=sid, checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
        if live_ok:
            o["vsx_live_10_status"], o["vsx_live_10"] = vsx_live(ra, dec, 10); time.sleep(3)
            o["vsx_live_63_status"], o["vsx_live_63"] = vsx_live(ra, dec, 63); time.sleep(3)
        else: o["vsx_live_10_status"] = o["vsx_live_63_status"] = "error"; o["vsx_live_10"] = o["vsx_live_63"] = "live API not usable (positive control failed)"
        for nm, url in SIM:
            if sim_ok[nm]:
                st, tx, refs = simbad(url, ra, dec)
                o[f"simbad_{nm}_status"], o[f"simbad_{nm}"] = st, tx; o[f"simbad_{nm}_nrefs"] = len(refs)
                o[f"simbad_{nm}_refs"] = "; ".join(f"{b} {t[:70]}" for b, t in refs)
            else: o[f"simbad_{nm}_status"], o[f"simbad_{nm}"] = "error", "control failed"
        o.update(gaia_dr4(sid))
        vz = viz_sources(ra, dec, ok_src)
        o["vizier_tables_checked"] = len(ok_src); o["vizier_errors"] = "|".join(k for k, v in vz.items() if v == "error")
        o["vizier_matches_21as"] = "|".join("%s(%d)" % (k, v) for k, v in vz.items() if v not in ("error", 0))
        st, tx = villanova(tic) if vill_ok else ("error", "control failed"); o["villanova_status"], o["villanova"] = st, tx; time.sleep(1)
        o["toi_status"] = "ok" if toi else "error"; o["toi"] = toi.get(tic, {}).get("TOI", "") if toi else ""
        o["ctoi_status"] = "ok" if ctoi else "error"; o["ctoi"] = ctoi.get(tic, {}).get("CTOI", "") if ctoi else ""
        if arx_ok:
            st1, tx1 = arxiv(f"TIC {tic}"); time.sleep(3); st2, tx2 = arxiv(f"Gaia DR3 {sid}"); time.sleep(3)
            o["arxiv_status"] = "error" if "error" in (st1, st2) else ("match" if "match" in (st1, st2) else "no_match"); o["arxiv"] = (tx1 + " " + tx2).strip()
        else: o["arxiv_status"], o["arxiv"] = "error", "control failed"
        out.append(o); print(json.dumps(o)[:1500], flush=True)
    keys = []
    for o in out:
        for k in o:
            if k not in keys: keys.append(k)
    w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=keys, restval=""); w.writeheader(); w.writerows(out)
    json.dump(LOG, open(sys.argv[3], "w"), indent=1, default=str)
