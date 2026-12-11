"""SIMBAD cone search (Harvard mirror TAP) around each object's proper-motion track.

Cone centred on the 2012.0 position with radius max(15", 15 yr x PM + 6"); a SIMBAD object counts as a match
when its coordinates lie within 5" of the track at some epoch 1995-2026.9. Also an identifier lookup by the
CatWISE designation. Writes simbad_results.tsv. Failed lookups are written as status 'error'.
"""
import csv, io, json, math, os, sys, time
from common import *
objs = load_objects()
out = open(os.path.join(HERE, "simbad_results.tsv"), "w")
out.write("object\trole\tquery\tstatus\tn_in_cone\tmain_id\totype\tsp_type\tmin_track_sep_arcsec\tat_epoch\tnbref\tids\n")
for o in objs:
    ra, dec = track(o, 2012.0)
    rad = max(15.0, 15.0 * math.hypot(o["pmra"], o["pmdec"]) + 6.0)
    q = ("select b.main_id,b.ra,b.dec,b.otype,b.sp_type,b.nbref,i.ids from basic b join ids i on i.oidref=b.oid "
         "where contains(point('ICRS',b.ra,b.dec),circle('ICRS',%.6f,%.6f,%.6f))=1" % (ra, dec, rad / 3600.0))
    st, txt = http(SIMBAD_TAP, dict(request="doQuery", lang="adql", format="tsv", query=q))
    rows = list(csv.DictReader(io.StringIO(txt), delimiter="\t")) if st == "ok" else []
    if st == "ok" and not txt.startswith("main_id"):
        st = "error: unexpected answer"; rows = []
    n = 0
    for r in rows:
        s, e = min_track_sep(o, float(r["ra"]), float(r["dec"]))
        if s <= 5.0:
            n += 1
            out.write("\t".join([o["name"], o["role"], "cone", st, str(len(rows)), r["main_id"].strip('"'), r["otype"].strip('"'),
                                 r["sp_type"].strip('"'), "%.2f" % s, "%.1f" % e, r["nbref"], r["ids"].strip('"')]) + "\n")
    if n == 0:
        out.write("\t".join([o["name"], o["role"], "cone", st, str(len(rows)), "", "", "", "", "", "", ""]) + "\n")
    # identifier lookup
    q2 = "select b.main_id,b.otype,b.sp_type,b.nbref from ident i join basic b on b.oid=i.oidref where i.id='%s'" % o["name"]
    st2, txt2 = http(SIMBAD_TAP, dict(request="doQuery", lang="adql", format="tsv", query=q2))
    rows2 = list(csv.DictReader(io.StringIO(txt2), delimiter="\t")) if st2 == "ok" and txt2.startswith("main_id") else []
    if st2 == "ok" and not txt2.startswith("main_id"): st2 = "error: unexpected answer"
    out.write("\t".join([o["name"], o["role"], "ident", st2, str(len(rows2))] +
                        ([rows2[0]["main_id"].strip('"'), rows2[0]["otype"].strip('"'), rows2[0]["sp_type"].strip('"'), "", "", rows2[0]["nbref"], ""] if rows2 else [""] * 7)) + "\n")
    out.flush()
    print(o["name"], o["role"], st, len(rows), "in cone;", n, "on track; ident:", st2, len(rows2), flush=True)
    time.sleep(0.4)
