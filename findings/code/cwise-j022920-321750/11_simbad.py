# SIMBAD (CfA mirror TAP) cone around each survivor and its primary. A match = SIMBAD object within 5 arcsec of the
# candidate's co-moving track between 1995 and 2027. Failed lookups are written as "error", never as "no match".
# usage: 11_simbad.py <surv.csv> <out.tsv>
import sys, io, csv, time, math, requests
from astropy.table import Table
S = requests.Session(); S.headers["User-Agent"] = "python-astro-client"
URL = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
def q(adql):
    for k in range(3):
        try:
            r = S.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="tsv", QUERY=adql), timeout=60)
            if r.status_code == 200 and r.text.startswith("main_id"): return list(csv.DictReader(io.StringIO(r.text), delimiter="\t"))
        except Exception: pass
        time.sleep(2 * (k + 1))
    return None
t = Table.read(sys.argv[1]); out = open(sys.argv[2], "w")
# d12 amendment (2026-12-10 16:40 EST): health probe first; if the mirror does not answer a trivial query in 30 s,
# every row is written as "error" (= not checked) instead of waiting out the retries. Informational step only.
def _probe():
    try:
        r = S.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="tsv", QUERY="select top 1 main_id from basic where main_id='Vega'"), timeout=30)
        return r.status_code == 200 and r.text.startswith("main_id")
    except Exception: return False
if not _probe():
    out.write("source_name\tstatus\tn_on_track\tmatches\tprimary_simbad\n")
    for r in t: out.write(f"{r['source_name']}\terror\t\t\t\n")
    out.close(); print("SIMBAD mirror not answering: all rows not checked"); sys.exit(0)
out.write("source_name\tstatus\tn_on_track\tmatches\tprimary_simbad\n")
for r in t:
    ra, dec = float(r["ra"]), float(r["dec"]); mura, mude = float(r["pmra_prim"]) / 1000, float(r["pmdec_prim"]) / 1000
    t0 = 2000 + (float(r["meanobsmjd"]) - 51544.5) / 365.25; rad = 6 + 21 * math.hypot(mura, mude)
    rows = q("select b.main_id,b.ra,b.dec,b.otype,b.sp_type,b.nbref from basic b where contains(point('ICRS',b.ra,b.dec),circle('ICRS',%.6f,%.6f,%.6f))=1" % (ra, dec, rad / 3600))
    prow = q("select b.main_id,b.ra,b.dec,b.otype,b.sp_type,b.nbref from basic b where contains(point('ICRS',b.ra,b.dec),circle('ICRS',%.6f,%.6f,%.6f))=1" % (float(r["prim_ra"]), float(r["prim_dec"]), 4 / 3600))
    if rows is None: out.write(f"{r['source_name']}\terror\t\t\t\n"); continue
    hits = []
    for x in rows:
        best = 1e9
        for k in range(0, 129):
            ep = 1995 + 0.25 * k; dt = ep - t0
            pr = ra + mura * dt / 3600 / math.cos(math.radians(dec)); pd = dec + mude * dt / 3600
            d = math.hypot((float(x["ra"]) - pr) * math.cos(math.radians(dec)), float(x["dec"]) - pd) * 3600
            best = min(best, d)
        if best <= 5: hits.append('%s [%s %s, %s refs] %.1f"' % (x["main_id"].strip('"'), x["otype"].strip('"'), x["sp_type"].strip('"'), x["nbref"], best))
    pm = "; ".join('%s [%s %s]' % (x["main_id"].strip('"'), x["otype"].strip('"'), x["sp_type"].strip('"')) for x in prow) if prow is not None else "error"
    out.write(f"{r['source_name']}\tok\t{len(hits)}\t{'; '.join(hits)}\t{pm}\n"); out.flush(); time.sleep(0.3)
out.close(); print(open(sys.argv[2]).read())
