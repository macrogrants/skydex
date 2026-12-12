import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, csv, io, time, urllib.parse, numpy as np, pandas as pd, requests
H = {"User-Agent": "astro-catalog-client/1.0"}
def tap(q):
    url = "https://simbad.harvard.edu/simbad/sim-tap/sync?" + urllib.parse.urlencode({"request": "doQuery", "lang": "ADQL", "query": q, "format": "csv"})
    r = requests.get(url, headers=H, timeout=120)
    if r.status_code != 200: return None, r.status_code
    lines = r.text.strip().splitlines()
    if len(lines) < 2: return [], 200
    return list(csv.DictReader(io.StringIO(r.text))), 200
# usage: 06_catalogue.py <csv cid,ra,dec> <out.csv>
T = pd.read_csv(sys.argv[1]); out = sys.argv[2]
ctrl, st = tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("CONTROL NGC6543 status", st, ctrl, flush=True)
assert ctrl, "SIMBAD control failed - not trusting empty answers"
rows = []
session_note = "SIMBAD Harvard TAP queried 2026-12-12; control NGC 6543 returned."
for r in T.itertuples():
    q = f"""SELECT TOP 20 main_id, ra, dec, otype FROM basic
    WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{10/3600}))"""
    try:
        res, st2 = tap(q)
    except Exception as e:
        res, st2 = None, repr(e)[:80]
    time.sleep(0.3)
    if res is None:
        rows.append(dict(cid=r.cid, ra=r.ra, dec=r.dec, simbad_status="not checked: query failed status %s" % st2, simbad=""))
    elif len(res) == 0:
        rows.append(dict(cid=r.cid, ra=r.ra, dec=r.dec, simbad_status="checked, no match within 10 arcsec", simbad=""))
    else:
        for x in res:
            rows.append(dict(cid=r.cid, ra=r.ra, dec=r.dec, simbad_status="checked", simbad="%s (%s) ra=%s dec=%s" % (x.get("main_id"), x.get("otype"), x.get("ra"), x.get("dec"))))
R = pd.DataFrame(rows)
# DESI list (wave-1 control list, read-only)
try:
    D = pd.read_csv("work/muse_grism/spec/objects_desi.csv")
    dra = D.ra.values; ddec = D.dec.values
    def desi(ra, dec):
        dd = np.hypot((dra - ra) * np.cos(np.radians(dec)), ddec - dec) * 3600
        k = int(np.argmin(dd)); return "%s sep=%.1f arcsec" % (D.cid.values[k], dd[k]) if dd[k] < 10 else ""
    R["desi"] = [desi(r.ra, r.dec) for r in R.itertuples()]
    R["desi_status"] = "checked vs wave-1 DESI list (objects_desi.csv)"
except Exception as e:
    R["desi"] = ""; R["desi_status"] = "not checked: %r" % e
R["note"] = session_note
R.to_csv(out, index=False); print(R.to_string(index=False))
print("Skydex: run code/skydex/match.py --csv <this file> --id-col cid --radius 10 --out skydex_matches.csv (existing index, no rebuild)")
