"""SIMBAD (CfA mirror TAP) cone along the motion track for listed sources, with a positive control row.
Usage: 08_simbad.py in.csv out.csv   (in: source_name, ra_pm, dec_pm, pmra, pmdec). Failed lookup => status error, never 'no match'."""
import sys, os, csv, io, time, math, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fl, sep, prop, EPOCH0, UA
TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
rows = list(csv.DictReader(open(sys.argv[1])))
out = []
for r in rows:
    a0, d0, pa, pd = fl(r["ra_pm"]), fl(r["dec_pm"]), fl(r["pmra"]), fl(r["pmdec"]); mu = math.hypot(pa, pd)
    am, dm = prop(a0, d0, pa, pd, EPOCH0, 55197.0)   # 2010.0, middle of 1995-2025
    rad = max(10.0, 16 * mu + 5.0)
    q = ("select main_id,ra,dec,otype,sp_type,pmra,pmdec from basic where contains(point('ICRS',ra,dec),circle('ICRS',%.6f,%.6f,%.6f))=1" % (am, dm, rad / 3600.0))
    st = "error"; hits = []
    for k in range(3):
        try:
            t = requests.post(TAP, data=dict(request="doQuery", lang="adql", format="tsv", query=q), headers={"User-Agent": UA}, timeout=60).text
            if t.startswith("main_id"):
                st = "ok"
                for x in csv.DictReader(io.StringIO(t), delimiter="\t"):
                    if fl(x["ra"]) is None: continue
                    best = min(sep(*prop(a0, d0, pa, pd, EPOCH0, 51544.5 + 365.25 * (y - 2000)), fl(x["ra"]), fl(x["dec"])) for y in range(1995, 2027))
                    if best <= 5.0: hits.append("%s [%s %s] %.1f\"" % (x["main_id"].strip('"'), x["otype"].strip('"'), x["sp_type"].strip('"'), best))
                break
        except Exception as e:
            st = "error: " + repr(e)[:80]
        time.sleep(5 * (k + 1))
    out.append(dict(source_name=r["source_name"], simbad_status=st, simbad_n=len(hits), simbad=" | ".join(hits), utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
    print(out[-1], flush=True); time.sleep(1.1)
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
