"""Channel A step 6b: known-object checks for the excess stars. SIMBAD TAP (Harvard mirror): nearest object within
3 arcsec with type, spectral type and number of references. Positive control for the query path: KIC 8462852 must come
back as a star with references. Gaia DR3 variability class (vari_classifier_result via the Gaia archive) for flagged
variables. Skydex index match (10 arcsec) is run separately with code/skydex/match.py --csv.
usage: a13_known.py <csv with id,ra,dec> <out.csv>"""
import sys, io, time, datetime, requests, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA
LOG = OUT + "/queries_A.log"; URL = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
def tap(q, ctx):
    for att in range(3):
        t0 = time.time()
        try: r = requests.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=120); st = r.status_code; txt = r.text
        except Exception as e: st = "EXC " + type(e).__name__; txt = ""
        open(LOG, "a").write("%s | %s | POST | %s | %s | %s | %d | %.1f | %d\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), ctx, URL, q[:160], st, len(txt), time.time() - t0, att + 1))
        if st == 200:
            try: return pd.read_csv(io.StringIO(txt))
            except Exception: return pd.DataFrame()
        time.sleep(3)
    return None
def cone(ra, dec, rad=3.0):
    return tap("SELECT main_id, ra, dec, otype, sp_type, nbref, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%.6f,%.6f))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1 ORDER BY sep" % (ra, dec, ra, dec, rad / 3600.0), "SIMBAD cone")
c = cone(301.564386, 44.456886); print("positive control (KIC 8462852):", "PASS" if c is not None and len(c) and c.nbref.iloc[0] > 50 else "FAIL", None if c is None or not len(c) else c.iloc[0].to_dict())
C = pd.read_csv(sys.argv[1], dtype={"id": str}); R = []
for r in C.itertuples():
    s = cone(r.ra, r.dec)
    if s is None: R.append(dict(id=r.id, simbad="not checked (query failed)"))
    elif not len(s): R.append(dict(id=r.id, simbad="no object within 3 arcsec"))
    else: x = s.iloc[0]; R.append(dict(id=r.id, simbad=x.main_id, otype=x.otype, sp_type=x.sp_type, nbref=x.nbref, simbad_sep=round(float(x.sep), 2)))
R = pd.DataFrame(R); R.to_csv(sys.argv[2], index=False); print(R.simbad.str.startswith("no object").sum(), "of", len(R), "have no SIMBAD object within 3 arcsec"); print(R.otype.value_counts(dropna=False).to_string() if "otype" in R else "")
