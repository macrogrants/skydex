"""Known-object check in one request: SIMBAD TAP (Harvard mirror) with an uploaded table of positions (id, ra, dec at
J2000-equivalent: Gaia DR3 positions moved back to epoch 2000.0 with the Gaia proper motion, because SIMBAD
coordinates are given at epoch 2000). Match radius 3 arcsec. Positive control rows appended to the upload: KIC 8462852
and HD 23514 must come back. usage: a13b_simbad_bulk.py <cand.csv> <out.csv>"""
import sys, io, time, datetime, requests, numpy as np, pandas as pd
from astropy.table import Table
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA
C = pd.read_csv(sys.argv[1], dtype={"id": str}); dt = 2000.0 - 2016.0
C["ra0"] = C.ra + C.pmra.fillna(0) * dt / 3.6e6 / np.cos(np.radians(C.dec)); C["dec0"] = C.dec + C.pmdec.fillna(0) * dt / 3.6e6
U = pd.concat([C[["id", "ra0", "dec0"]], pd.DataFrame(dict(id=["CONTROL_KIC8462852", "CONTROL_HD23514"], ra0=[301.564386, 56.659968], dec0=[44.456886, 22.919778]))], ignore_index=True)
t = Table.from_pandas(U); buf = io.BytesIO(); t.write(buf, format="votable"); buf.seek(0)
q = "SELECT u.id, b.main_id, b.otype, b.sp_type, b.nbref, DISTANCE(POINT('ICRS',b.ra,b.dec),POINT('ICRS',u.ra0,u.dec0))*3600 AS sep FROM TAP_UPLOAD.tab AS u JOIN basic AS b ON 1=CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',u.ra0,u.dec0,3.0/3600.0))"
url = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; t0 = time.time()
r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q, UPLOAD="tab,param:tab"), files={"tab": ("tab.xml", buf, "application/x-votable+xml")}, headers=UA, timeout=600)
open(OUT + "/queries_A.log", "a").write("%s | SIMBAD bulk upload %d rows | POST | %s | %s | %s | %d | %.1f | 1\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), len(U), url, q[:150], r.status_code, len(r.content), time.time() - t0))
if r.status_code != 200: print("SIMBAD bulk query failed:", r.status_code, r.text[:300]); sys.exit(1)
S = pd.read_csv(io.StringIO(r.text), dtype={"id": str}); S = S.sort_values("sep").drop_duplicates("id")
ctl = S[S.id.str.startswith("CONTROL")]; print("positive controls returned: %d of 2" % len(ctl), ctl.main_id.tolist())
o = C[["id"]].merge(S, on="id", how="left"); o["simbad"] = o.main_id.fillna("no object within 3 arcsec" if len(ctl) == 2 else "not checked (control failed)"); o.to_csv(sys.argv[2], index=False)
print("with a SIMBAD object:", int(o.main_id.notna().sum()), "of", len(o)); print(o.otype.value_counts(dropna=False).head(30).to_string())
