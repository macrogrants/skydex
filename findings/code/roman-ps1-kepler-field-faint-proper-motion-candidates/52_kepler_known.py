"""Field C: known-object checks for a list (rules A11, KNOWN AND NEW), each path with a control object, 4 requests at a
time per host: SIMBAD cone 3" (Harvard mirror), CatWISE2020 cone 3" with its motion (IRSA), GPS1 of Tian et al. 2017
(VizieR I/343, CfA mirror) cone 2", PPMXL, USNO-B1.0 and the Kepler Input Catalog (VizieR I/317, I/284, V/133; one request,
cone 3" at the 2000.0 position), Montreal White Dwarf Database (table file, if it was downloaded), Skydex index.
Cones are centred on the object's position at the catalogue epoch when the list carries the motion (columns pmE, pmN).
usage: 52_kepler_known.py <list.csv name,ra,dec[,pmE,pmN]> <out_prefix> [mwdd.json]
out: <out_prefix>_known.csv, <out_prefix>_known.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io, json, subprocess
from concurrent.futures import ThreadPoolExecutor
L = pd.read_csv(sys.argv[1]); pre = sys.argv[2]; mw = sys.argv[3] if len(sys.argv) > 3 else None
SIMBAD = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
CTL = dict(name="CONTROL", ra=float(os.environ.get("CTL_RA", "nan")), dec=float(os.environ.get("CTL_DEC", "nan")))       # a faint Gaia star with a large motion, set by the caller
rows = [r for _, r in L.iterrows()] + ([pd.Series(CTL)] if np.isfinite(CTL["ra"]) else [])
def at(r, ep):
    """position of the object at epoch ep, from its Roman position (2026.8) and the measured motion when the list gives one"""
    if "pmE" not in r or not np.isfinite(r.get("pmE", np.nan)): return r.ra, r.dec
    return r.ra + r.pmE * (ep - 2026.8) / 3.6e6 / np.cos(np.radians(r.dec)), r.dec + r.pmN * (ep - 2026.8) / 3.6e6
def vizurl(src, ra, dec, rs):
    # written out by hand: the service reads "-out.all=" (as an encoder writes it) as a constraint and then returns no table
    return VIZ + "?-source=%s&-c=%.6f%%20%s%.6f&-c.rs=%g&-out.all" % (src, ra, "%2B" if dec >= 0 else "-", abs(dec), rs)
SCTL = dict(name="SIMBAD CONTROL", ra=301.564392, dec=44.456875)      # KIC 8462852, a star of this field that SIMBAD holds
def simbad(r):
    ra, dec = at(r, 2000.0)          # SIMBAD positions are for epoch 2000.0 when a motion is known
    q = "SELECT main_id,otype,pmra,pmdec,sp_type,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%.6f,%.6f))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1" % (ra, dec, ra, dec, 3 / 3600.)
    try:
        d = tap_sync(SIMBAD, q, "simbad cone", tries=2, timeout=60); return "none" if len(d) == 0 else "; ".join("%s [%s] pm=(%s,%s) %.1f\"" % (a.main_id, a.otype, a.pmra, a.pmdec, a.sep) for _, a in d.iterrows())
    except Exception as e: return "NOT CHECKED"
def catwise(r):
    ra, dec = at(r, 2015.4)
    q = "SELECT source_name,ra,dec,w1mpro,w2mpro,pmra,pmdec,sigpmra,sigpmdec FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1" % (ra, dec, 3 / 3600.)
    try:
        d = tap_sync(IRSA, q, "catwise cone", tries=2, timeout=90)
        if len(d) == 0: return "none"
        a = d.iloc[0]; return "%s W1=%.2f W2=%.2f pm=(%.0f,%.0f)+-(%.0f,%.0f) mas/yr" % (a.source_name, a.w1mpro, a.w2mpro, 1000 * a.pmra, 1000 * a.pmdec, 1000 * a.sigpmra, 1000 * a.sigpmdec)
    except Exception as e: return "NOT CHECKED"
def gps1(r):
    for a in range(2):
        try:
            ra, dec = at(r, 2012.1)
            t0 = time.time(); q = requests.get(vizurl("I/343/gps1", ra, dec, 2), headers=UA, timeout=60); log_query("gps1 cone", VIZ, "%.5f %.5f" % (ra, dec), q.status_code, len(q.content), time.time() - t0)
            ls = [l for l in q.text.split("\n") if l and not l.startswith("#")]
            if q.status_code != 200 or "#Table" not in q.text and "-c=" not in q.text: continue
            if len(ls) < 4 or "RAICRS" not in ls[0]: return "none" if "#INFO\t-c=" in q.text else "NOT CHECKED"
            h = ls[0].split("\t"); d = [l.split("\t") for l in ls[3:] if l.strip()]
            if not d: return "none"
            v = dict(zip(h, d[0])); return "GPS1 %s pm=(%s,%s)+-(%s,%s) mas/yr" % (v["objid"].strip(), v["pmRA"].strip(), v["pmDE"].strip(), v["e_pmRA"].strip(), v["e_pmDE"].strip())
        except Exception as e: pass
    return "NOT CHECKED"
def viz3(r):
    """PPMXL (I/317), USNO-B1.0 (I/284) and the Kepler Input Catalog (V/133) in one request: cone of 3" at the 2000.0 position"""
    ra, dec = at(r, 2000.0)
    for a in range(2):
        try:
            t0 = time.time(); q = requests.get(vizurl("I/317/sample%20I/284/out%20V/133/kic", ra, dec, 3), headers=UA, timeout=60)
            log_query("ppmxl usnob kic cone", VIZ, "%.5f %.5f" % (ra, dec), q.status_code, len(q.content), time.time() - t0)
            if q.status_code != 200 or "#INFO" in q.text and "Error" in q.text[:400] or not q.text.startswith("#"): continue
            res = {"ppmxl": "none", "usnob": "none", "kic": "none"}
            for blk in q.text.split("#Table")[1:]:
                ls = [l for l in blk.split("\n")[1:] if l and not l.startswith("#")]
                if len(ls) < 4: continue
                h = [c.strip() for c in ls[0].split("\t")]; v = dict(zip(h, [c.strip() for c in ls[3].split("\t")]))
                if "PPMXL" in h: res["ppmxl"] = "PPMXL %s pm=(%s,%s)+-(%s,%s) r1=%s %s\"" % (v["PPMXL"], v["pmRA"], v["pmDE"], v["e_pmRA"], v["e_pmDE"], v.get("r1mag", ""), v["_r"])
                elif "USNO-B1.0" in h: res["usnob"] = "USNO-B1.0 %s pm=(%s,%s)+-(%s,%s) R1=%s R2=%s %s\"" % (v["USNO-B1.0"], v["pmRA"], v["pmDE"], v["e_pmRA"], v["e_pmDE"], v.get("R1mag", ""), v.get("R2mag", ""), v["_r"])
                elif "KIC" in h: res["kic"] = "KIC %s pm=(%s,%s) kepmag=%s %s\"" % (v["KIC"], v["pmRA"], v["pmDE"], v.get("kepmag", ""), v["_r"])
            return res
        except Exception as e: pass
    return {"ppmxl": "NOT CHECKED", "usnob": "NOT CHECKED", "kic": "NOT CHECKED"}
out = pd.DataFrame({"name": [r["name"] for r in rows], "ra": [r.ra for r in rows], "dec": [r.dec for r in rows]})
# answers of an earlier run of this script (same object names) are reused when KNOWN_CACHE names its output; only "NOT CHECKED" and new objects are queried
cache = pd.read_csv(os.environ["KNOWN_CACHE"]).set_index("name") if os.environ.get("KNOWN_CACHE") and os.path.exists(os.environ["KNOWN_CACHE"]) else None
for nm, fn in (("simbad", simbad), ("catwise", catwise), ("gps1", gps1)):
    old = [cache[nm].get(r["name"]) if cache is not None and nm in os.environ.get("KNOWN_CACHE_COLS", "catwise,gps1").split(",") and r["name"] != "CONTROL" else None for r in rows]
    todo = [k for k, v in enumerate(old) if v is None or (isinstance(v, float) and np.isnan(v)) or v == "NOT CHECKED"]
    with ThreadPoolExecutor(4) as ex: new = list(ex.map(fn, [rows[k] for k in todo]))
    for k, v in zip(todo, new): old[k] = v
    out[nm] = old; print(nm, "queried", len(todo), "reused", len(rows) - len(todo), flush=True)
old = [({k: cache[k].get(r["name"]) for k in ("ppmxl", "usnob", "kic")} if cache is not None and "ppmxl" in cache and r["name"] != "CONTROL" else None) for r in rows]
todo = [k for k, v in enumerate(old) if v is None or any(not isinstance(x, str) or x == "NOT CHECKED" for x in v.values())]
with ThreadPoolExecutor(4) as ex: new = list(ex.map(viz3, [rows[k] for k in todo]))
for k, v in zip(todo, new): old[k] = v
for c in ("ppmxl", "usnob", "kic"): out[c] = [v[c] for v in old]
print("ppmxl/usnob/kic queried", len(todo), "reused", len(rows) - len(todo), flush=True)
# Montreal White Dwarf Database (table file fetched once by the caller)
if mw and os.path.exists(mw):
    from astropy.coordinates import SkyCoord; import astropy.units as u
    T = pd.DataFrame(json.load(open(mw))["data"]); T = T[T.icrsra.astype(str).str.len() > 5]; c = SkyCoord(T.icrsra.values, T.icrsdec.values, unit=(u.hourangle, u.deg)); cl = SkyCoord(out.ra.values * u.deg, out.dec.values * u.deg)
    i, sep, _ = cl.match_to_catalog_sky(c); out["mwdd"] = np.where(sep.arcsec < 5, T.wdid.values[i], "none"); nmw = len(T); infield = int(((c.ra.deg > 279) & (c.ra.deg < 303) & (c.dec.deg > 36) & (c.dec.deg < 53)).sum())
    # control of the table file and of the coordinate parsing: in-field entries against the Gaia DR3 sources of this search (GAIA_ALL = gaia_all.parquet)
    mwctl = "no Gaia table given"
    if os.environ.get("GAIA_ALL") and os.path.exists(os.environ["GAIA_ALL"]):
        g = pd.read_parquet(os.environ["GAIA_ALL"], columns=["ra", "dec"]); inb = (c.ra.deg > g.ra.min()) & (c.ra.deg < g.ra.max()) & (c.dec.deg > g.dec.min() + 0.5) & (c.dec.deg < g.dec.max() - 0.5)
        from scipy.spatial import cKDTree
        xyz = lambda ra, dec: np.c_[np.cos(np.radians(dec)) * np.cos(np.radians(ra)), np.cos(np.radians(dec)) * np.sin(np.radians(ra)), np.sin(np.radians(dec))]
        dd, _ = cKDTree(xyz(g.ra.values, g.dec.values)).query(xyz(c.ra.deg[inb], c.dec.deg[inb])); mwctl = "%d entries inside the Gaia box of this search, %d with a Gaia DR3 source within 2 arcsec" % (inb.sum(), (dd < np.radians(2 / 3600.)).sum())
else: out["mwdd"] = "NOT CHECKED"; nmw = 0; infield = 0; mwctl = "table file not available"
# Skydex index
tmp = pre + "_skydex_in.csv"; out[["name", "ra", "dec"]].to_csv(tmp, index=False)
try:
    r = subprocess.run([sys.executable, ROOT + "/code/skydex/match.py", "--csv", tmp, "--ra-col", "ra", "--dec-col", "dec", "--id-col", "name", "--radius", "10"], capture_output=True, text=True, timeout=600); sk = r.stdout
except Exception as e: sk = "NOT CHECKED " + repr(e)[:80]
open(pre + "_skydex.txt", "w").write(sk); os.remove(tmp)
# "published motion" (rule A11, definition fixed in A11e): a SIMBAD object with a motion, a GPS1 entry, a PPMXL entry, a USNO-B1.0 or KIC entry with a
# non-zero motion, a CatWISE2020 motion of 3 sigma or more, or a Montreal White Dwarf Database entry. "new" needs every path answered.
import re
def pmof(sv):
    m = re.search(r"pm=\(\s*([-+0-9.eE]+)\s*,\s*([-+0-9.eE]+)\s*\)(?:\+-\(\s*([-+0-9.eE]+)\s*,\s*([-+0-9.eE]+)\s*\))?", str(sv))
    if not m: return None
    try: return tuple(float(x) if x not in (None, "") else np.nan for x in m.groups())
    except ValueError: return None
def pub(row):
    why = []
    if any(pmof(x) is not None and np.isfinite(pmof(x)[0]) for x in str(row.simbad).split(";")) and row.simbad not in ("none", "NOT CHECKED"): why.append("SIMBAD")
    if str(row.gps1).startswith("GPS1"): why.append("GPS1")
    if str(row.ppmxl).startswith("PPMXL"): why.append("PPMXL")
    for c, lab in (("usnob", "USNO-B"), ("kic", "KIC")):
        v = pmof(row[c])
        if v is not None and np.isfinite(v[0]) and np.hypot(v[0], v[1]) > 0: why.append(lab)
    v = pmof(row.catwise)
    if v is not None and np.isfinite(v[2]) and np.hypot(v[0], v[1]) >= 3 * np.hypot(v[2], v[3]) / np.sqrt(2): why.append("CatWISE")
    if row.mwdd not in ("none", "NOT CHECKED"): why.append("MWDD")
    return ",".join(why)
def agree(row, r):
    """sources whose catalogued motion is within 50% (of the measured total motion) of the measured one"""
    if "pmE" not in r or not np.isfinite(r.get("pmE", np.nan)): return ""
    mu = np.hypot(r.pmE, r.pmN); ok = []
    for c, lab in (("simbad", "SIMBAD"), ("gps1", "GPS1"), ("ppmxl", "PPMXL"), ("usnob", "USNO-B"), ("kic", "KIC"), ("catwise", "CatWISE")):
        for part in str(row[c]).split(";"):
            v = pmof(part)
            if v is not None and np.isfinite(v[0]) and np.hypot(v[0], v[1]) > 0 and np.hypot(v[0] - r.pmE, v[1] - r.pmN) < 0.5 * mu and lab in row.published_motion.split(","): ok.append(lab); break
    return ",".join(ok)
out["published_motion"] = [pub(r) for _, r in out.iterrows()]; out["published_motion_agrees"] = [agree(out.iloc[k], rows[k]) for k in range(len(rows))]; nc = out[["simbad", "catwise", "gps1", "ppmxl", "usnob", "kic", "mwdd"]].isin(["NOT CHECKED"]).any(axis=1)
out["new"] = np.where(out.published_motion != "", "no", np.where(nc, "unknown (a path was not checked)", "yes"))
out.to_csv(pre + "_known.csv", index=False); o = out[out.name != "CONTROL"]; c = out[out.name == "CONTROL"]
txt = ["known-object checks, %s UTC, %d objects" % (time.strftime("%Y-%m-%d %H:%M", time.gmtime()), len(o))]
for nm in ("simbad", "catwise", "gps1", "ppmxl", "usnob", "kic", "mwdd"):
    txt.append("%s: match %d, none %d, NOT CHECKED %d; control: %s" % (nm, (~o[nm].isin(["none", "NOT CHECKED"])).sum(), (o[nm] == "none").sum(), (o[nm] == "NOT CHECKED").sum(), c[nm].iloc[0] if len(c) else "no control given"))
txt.append("published motion by source (an object can be in several): %s" % {k: int(o.published_motion.str.split(",").apply(lambda x: k in x).sum()) for k in ("SIMBAD", "GPS1", "PPMXL", "USNO-B", "KIC", "CatWISE", "MWDD")})
txt.append("of the %d with a published motion, the catalogued motion is within 50%% of the measured one for %d (by source: %s); the others are chance neighbours inside the cone or catalogue motions that this measurement does not support" %
           ((o.new == "no").sum(), (o.published_motion_agrees != "").sum(), {k: int(o.published_motion_agrees.str.split(",").apply(lambda x: k in x).sum()) for k in ("SIMBAD", "GPS1", "PPMXL", "USNO-B", "KIC", "CatWISE")}))
txt.append("NEW (no published motion in any path, every path answered): %d; published motion: %d; unknown: %d; control: published in %s" % ((o.new == "yes").sum(), (o.new == "no").sum(), o.new.str.startswith("unknown").sum(), c.published_motion.iloc[0] if len(c) else "no control given"))
txt.append("SIMBAD control (KIC 8462852, cone 3 arcsec): %s" % simbad(pd.Series(SCTL)))
txt.append("MWDD table rows %d, inside the field box %d; control: %s" % (nmw, infield, mwctl)); txt.append("Skydex: see %s_skydex.txt" % os.path.basename(pre))
open(pre + "_known.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
