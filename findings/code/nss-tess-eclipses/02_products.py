"""Step 2: attach TIC IDs (MAST TIC 8.2, matched on the Gaia source id, cone fallback) and list the
public TESS light-curve products at MAST for every star. Writes sample.csv (period order) and products.csv."""
import io, sys, time, csv, os, numpy as np, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from astropy.table import Table, join, unique
from astroquery.mast import Observations
UA = {"User-Agent": "python-requests (tess-eb-search)"}
t = Table.read("sample_gaia.csv")
# Gaia DR3 -> TIC. On 2026-12-09 the CDS services (TAPVizieR, XMatch, SIMBAD Strasbourg) were down and the
# MAST TIC service timed out on Gaia-id lookups, so: (a) SIMBAD (Harvard mirror) identifiers, Gaia DR3 -> TIC;
# (b) for the remainder, a 3 arcsec MAST TIC cone at the epoch-2000 position, accepted on a matching
# Gaia id or, failing that, the nearest star within 1.5 mag of G-0.5. Pass "cone" as argv[1] to run (b).
from astroquery.mast import Catalogs
from tap import tap, SIMBAD
ids = sorted({str(v) for v in t["source_id"]})
m = {}
if os.path.exists("tic_match.csv"):
    m = {r["source_id"]: r for r in csv.DictReader(open("tic_match.csv")) if r["tic"]}
else:
    open("tic_match.csv", "w").write("source_id,tic,how,simbad_main_id,simbad_otype\n")
fm = open("tic_match.csv", "a")
todo = [v for v in ids if v not in m]
if len(sys.argv) < 2:
  for i in range(0, len(todo), 5000):
    b = todo[i:i + 5000]
    r = tap(SIMBAD, "SELECT u.gid, i2.id AS tic, b.main_id, b.otype FROM TAP_UPLOAD.u AS u JOIN ident AS i1 ON i1.id = u.gid "
            "JOIN ident AS i2 ON i2.oidref = i1.oidref JOIN basic AS b ON b.oid = i1.oidref WHERE i2.id LIKE \'TIC %\'",
            upload=("u", Table({"gid": ["Gaia DR3 " + v for v in b]})))
    for row in r:
        v = str(row["gid"]).replace("Gaia DR3 ", "")
        if v in m: continue
        m[v] = dict(source_id=v, tic=str(row["tic"]).replace("TIC ", "").strip(), how="simbad")
        fm.write(f"{v},{m[v]['tic']},simbad,\"{row['main_id']}\",{row['otype']}\n")
    fm.flush(); print("simbad match", i, len(todo), len(m), flush=True)
else:
  pos = {str(r["source_id"]): r for r in t}
  tt = t.copy(); tt.sort("period"); left = []
  for v in tt["source_id"]:
    v = str(v)
    if v not in m and v not in left: left.append(v)
  print("cone matching", len(left), flush=True)
  def cone(v):
    r = pos[v]
    pmra = 0 if np.ma.is_masked(r["pmra"]) else float(r["pmra"]); pmde = 0 if np.ma.is_masked(r["pmdec"]) else float(r["pmdec"])
    ra0 = float(r["ra"]) - pmra * 16.0 / 3.6e6 / np.cos(np.radians(float(r["dec"]))); de0 = float(r["dec"]) - pmde * 16.0 / 3.6e6
    import json
    req = {"service": "Mast.Catalogs.Filtered.Tic.Position", "format": "json", "params": {"columns": "ID,GAIA,Tmag,disposition,dstArcSec", "filters": [], "ra": ra0, "dec": de0, "radius": 3.0 / 3600}}
    for k in range(3):
        try:
            d = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, headers=UA, timeout=90).json()["data"]
            d = [x for x in d if x.get("disposition") not in ("DUPLICATE", "ARTIFACT")]
            same = [x for x in d if str(x.get("GAIA")) == v]
            if same: return v, str(same[0]["ID"]), "cone_gaia_id"
            d = [x for x in d if x.get("Tmag") is not None and abs(x["Tmag"] - (float(r["phot_g_mean_mag"]) - 0.5)) < 1.5]
            d.sort(key=lambda x: x["dstArcSec"])
            return (v, str(d[0]["ID"]), "cone_nearest") if d else (v, "", "none")
        except Exception as e:
            time.sleep(3)
    return v, "", "failed"
  from concurrent.futures import ThreadPoolExecutor
  with ThreadPoolExecutor(3) as ex:
    for n, (v, tic, how) in enumerate(ex.map(cone, left)):
        if tic: m[v] = dict(source_id=v, tic=tic, how=how)
        fm.write(f"{v},{tic},{how},,\n")
        if n % 100 == 0: fm.flush(); print("cone", n, len(left), flush=True)
fm.close()
t["tic"] = [m.get(str(v), {}).get("tic", "") for v in t["source_id"]]
t["tic_how"] = [m.get(str(v), {}).get("how", "") for v in t["source_id"]]
t.sort("period")
t.write("sample.csv", overwrite=True)
print("sample rows", len(t), "unique sources", len(ids), "with TIC", sum(1 for v in ids if m.get(v, {}).get("tic")))
# product listing, in period order
order = []
seen = set()
for v in t["tic"]:
    v = str(v)
    if not v or v == "--": continue
    if v not in seen: seen.add(v); order.append(v)
new = not os.path.exists("products.csv")
have = set()
if not new:
    have = {r["tic"] for r in csv.DictReader(open("products_done.csv"))}
fh = open("products.csv", "a"); fd = open("products_done.csv", "a")
if new: fh.write("tic,provenance,sector,exptime,uri\n"); fd.write("tic\n")
todo = [v for v in order if v not in have]
B = 150
for i in range(0, len(todo), B):
    batch = todo[i:i + B]
    for k in range(4):
        try:
            o = Observations.query_criteria(target_name=batch, provenance_name=["QLP", "TESS-SPOC", "SPOC"], dataproduct_type="timeseries")
            break
        except Exception as e:
            print("retry", k, repr(e)[:100], flush=True); time.sleep(10 * (k + 1)); o = None
    if o is None:
        print("FAILED batch", i, flush=True); continue
    for row in o:
        u = str(row["dataURL"])
        if not u.endswith("lc.fits"): continue   # light curves only (QLP _llc.fits, SPOC _lc.fits)
        fh.write(f"{row['target_name']},{row['provenance_name']},{row['sequence_number']},{row['t_exptime']},{u}\n")
    for v in batch: fd.write(v + "\n")
    fh.flush(); fd.flush()
    if (i // B) % 10 == 0: print(time.strftime("%T"), i, "/", len(todo), len(o), flush=True)
print("products done")
