"""SIMBAD (CfA mirror TAP) check of companions and primaries. A match = SIMBAD object within 3" of the object's
co-moving track (Gaia DR4 position and motion) at any epoch 1990-2027. Failed lookups are written as 'error'.
usage: python3 06_simbad.py <pairs.csv> <out.tsv>"""
import sys, io, csv, time, math, urllib.request, urllib.parse
import pandas as pd
URL = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
UA = {"User-Agent": "Mozilla/5.0 (generic research client)"}
def q(adql):
    for k in range(3):
        try:
            d = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="tsv", QUERY=adql)).encode()
            t = urllib.request.urlopen(urllib.request.Request(URL, data=d, headers=UA), timeout=60).read().decode()
            if t.startswith("main_id"): return list(csv.DictReader(io.StringIO(t), delimiter="\t"))
        except Exception: pass
        time.sleep(2 * (k + 1))
    return None
def track(ra, dec, pmra, pmdec, t0, tag):
    rad = 3 + 40 * math.hypot(pmra, pmdec) / 1000
    rows = q("select b.main_id,b.ra,b.dec,b.otype,b.sp_type,b.nbref from basic b where contains(point('ICRS',b.ra,b.dec),circle('ICRS',%.7f,%.7f,%.6f))=1" % (ra, dec, rad / 3600))
    if rows is None: return "error"
    hits = []
    for x in rows:
        try: xr, xd = float(x["ra"]), float(x["dec"])
        except ValueError: continue
        best = min(math.hypot((xr - (ra + pmra * (ep - t0) / 3.6e6 / math.cos(math.radians(dec)))) * math.cos(math.radians(dec)),
                              xd - (dec + pmdec * (ep - t0) / 3.6e6)) * 3600 for ep in [1990 + 0.25 * k for k in range(150)])
        if best <= 3: hits.append('%s [%s %s, %s refs] %.1f"' % (x["main_id"].strip('"'), x["otype"].strip('"'), x["sp_type"].strip('"'), x["nbref"], best))
    return "; ".join(hits) if hits else "none"
P = pd.read_csv(sys.argv[1])
with open(sys.argv[2], "w") as out:
    out.write("prim_id\tcomp_id\tcomp_simbad\tprim_simbad\n")
    for _, r in P.iterrows():
        c = track(r.ra_c, r.dec_c, r.pmra_c, r.pmdec_c, r.ref_epoch_c, "c")
        p = track(r.ra_p, r.dec_p, r.pmra_p, r.pmdec_p, r.ref_epoch_p, "p")
        out.write(f"{r.prim_id}\t{r.comp_id}\t{c}\t{p}\n"); out.flush(); time.sleep(0.3)
print(open(sys.argv[2]).read())
