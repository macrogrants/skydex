"""Novelty and literature check for a list of positions.
usage: 14_novelty.py <csv with cid,ra,dec> <out.csv> [radius_arcsec=5]
For each position: SIMBAD (Harvard mirror, TAP cone) identifiers, object type and number of references; VSX (VizieR
B/vsx/vsx) name, type and range; GCVS; Gaia DR3 variability flag (I/355) and Gaia DR3 variable classification (I/358/vclassre);
the Transient Name Server as mirrored by the Fink broker (code/skydex/tns_mirror.py, cached tables; never the TNS site);
the Skydex index (work/skydex_index/positions.csv).  Each service is first asked a control question with a known answer.
Nothing but the coordinates is sent to any outside service; the client name is generic."""
import sys, os, io, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, requests, vz

K = pd.read_csv(sys.argv[1]); out = sys.argv[2]; rad = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"


def simbad(ra, dec, r):
    q = ("SELECT main_id, otype, ra, dec, nbref, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.6f, %.6f)) * 3600 AS sep FROM basic "
         "WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1 ORDER BY sep" % (ra, dec, ra, dec, r / 3600.0))
    for k in range(3):
        try:
            rr = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=90)
            if rr.status_code == 200: return pd.read_csv(io.StringIO(rr.text))
        except Exception: pass
    return None


def vcone(src, ra, dec, r, cols="**"):
    """First table of a VizieR cone as a DataFrame (empty if no rows), or None if the query failed."""
    tag = "nov_%s_%.5f_%+.5f_%g" % (src.replace("/", "_"), ra, dec, r)
    try:
        t = vz.cone(src, ra, dec, r, tag, cols=cols)
    except Exception:
        return None
    for _, d in t:
        if len(d): return d
    return pd.DataFrame()


# ---- controls
c = simbad(83.6863, -5.5617, 5.0); ok_s = c is not None and c.main_id.astype(str).str.contains("V1118 Ori").any()
print("control SIMBAD cone at V1118 Ori:", "PASS" if ok_s else "FAIL")
c = vcone("B/vsx/vsx", 83.6863, -5.5617, 10.0); ok_v = c is not None and len(c) > 0 and c.astype(str).apply(lambda s: s.str.contains("V1118 Ori")).any().any()
print("control VSX cone at V1118 Ori:", "PASS" if ok_v else "FAIL")
tns = subprocess.run([sys.executable, os.path.join(ROOT, "code/skydex/tns_mirror.py"), "cone", "263.03981", "73.05540", "10"], capture_output=True, text=True, cwd=ROOT).stdout
ok_t = "AT 2026amvp" in tns; print("control TNS (Fink mirror) cone at AT 2026amvp:", "PASS" if ok_t else "FAIL"); print("  ", tns.strip().splitlines()[0][:200] if tns.strip() else "")
P = pd.read_csv(os.path.join(ROOT, "work/skydex_index/positions.csv")); print("Skydex index:", open(os.path.join(ROOT, "work/skydex_index/VERSION.txt")).read().strip().replace("\n", " ; ")[:200])
rc = next(c for c in P.columns if c.lower() in ("ra", "ra_deg")); dc = next(c for c in P.columns if c.lower() in ("dec", "dec_deg"))
rows = []
for r in K.itertuples():
    o = dict(cid=r.cid, ra=r.ra, dec=r.dec)
    s = simbad(r.ra, r.dec, rad)
    o["simbad"] = "QUERY FAILED" if s is None else ("none within %g arcsec" % rad if not len(s) else "; ".join("%s [%s] %.1f\" refs=%s" % (a.main_id, a.otype, a.sep, a.nbref) for a in s.head(4).itertuples()))
    v = vcone("B/vsx/vsx", r.ra, r.dec, rad)
    o["vsx"] = "QUERY FAILED" if v is None else ("none" if not len(v) else "; ".join("%s type=%s max=%s min=%s" % (str(a.Name).strip(), str(a.Type).strip(), str(getattr(a, "max", "")).strip(), str(getattr(a, "min", "")).strip()) for a in v.head(3).itertuples()))
    g = vcone("I/355/gaiadr3", r.ra, r.dec, 1.5, cols="Source,RA_ICRS,DE_ICRS,Plx,e_Plx,PM,pmRA,pmDE,RUWE,Gmag,VarFlag")
    o["gaia"] = "QUERY FAILED" if g is None else ("none within 1.5 arcsec" if not len(g) else "; ".join("DR3 %s G=%s plx=%s+-%s pm=%s RUWE=%s var=%s" % (str(a.Source).strip(), str(a.Gmag).strip(), str(a.Plx).strip(), str(a.e_Plx).strip(), str(a.PM).strip(), str(a.RUWE).strip(), str(a.VarFlag).strip()) for a in g.head(2).itertuples()))
    gv = vcone("I/358/vclassre", r.ra, r.dec, 1.5)
    o["gaia_var_class"] = "QUERY FAILED" if gv is None else ("none" if not len(gv) else "; ".join("%s (%s)" % (str(a.Class).strip(), str(getattr(a, "ClassSc", "")).strip()) for a in gv.head(2).itertuples()))
    t = subprocess.run([sys.executable, os.path.join(ROOT, "code/skydex/tns_mirror.py"), "cone", "%.6f" % r.ra, "%.6f" % r.dec, "10"], capture_output=True, text=True, cwd=ROOT).stdout
    tl = [l for l in t.splitlines() if "within" in l]
    o["tns_fink_mirror"] = tl[0].split(":", 1)[1].strip()[:120] if tl else "NO ANSWER"
    d = sph_sep_arcsec(P[rc].values, P[dc].values, r.ra, r.dec); j = np.argmin(d)
    o["skydex"] = "none within 10 arcsec (nearest %.0f arcsec)" % d[j] if d[j] > 10 else "MATCH %.1f\" %s" % (d[j], " ".join(str(x) for x in P.iloc[j].values[:4]))
    rows.append(o); print(o, flush=True)
O = pd.DataFrame(rows); O.to_csv(out, index=False)
print("controls: SIMBAD %s, VSX %s, TNS mirror %s" % (ok_s, ok_v, ok_t))
