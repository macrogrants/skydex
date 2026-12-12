import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import csv, io, time, urllib.parse, numpy as np, pandas as pd, requests
H={"User-Agent":"astro-catalog-client/1.0"}
def tap(q):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=120)
    if r.status_code!=200: return None,r.status_code
    lines=r.text.strip().splitlines()
    if len(lines)<2: return [],200
    return list(csv.DictReader(io.StringIO(r.text))),200
ctrl,st=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("CONTROL NGC6543 status",st,ctrl,flush=True)
assert ctrl, "SIMBAD control failed"
# objects lacking SIMBAD/DESI in prior waves: prism_052727 only (excl5 have wave-1 SIMBAD cones in passers_novelty.csv)
T=pd.read_csv("work/muse_prism/search_all.csv",low_memory=False)
r=T[T.cid=="prism_052727"].iloc[0]
ra,dec=float(r.ra),float(r.dec)
q=f"SELECT TOP 20 main_id, ra, dec, otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{10/3600}))"
res,st2=tap(q); time.sleep(0.3)
print("052727 zz",res,st2)
D=pd.read_csv("work/muse_grism/spec/objects_desi.csv")
dd=np.hypot((D.ra.values-ra)*np.cos(np.radians(dec)),D.dec.values-dec)*3600
k=int(np.argmin(dd))
row=dict(cid="prism_052727",ra=ra,dec=dec,
  simbad_status=("checked, no match within 10 arcsec" if not res else "checked"),
  simbad=("" if not res else "; ".join("%s (%s)"%(x.get("main_id"),x.get("otype")) for x in res)),
  desi=("%s sep=%.1f arcsec"%(D.cid.values[k],dd[k]) if dd[k]<10 else ""),
  desi_status="checked vs wave-1 DESI list (objects_desi.csv)",
  note="SIMBAD Harvard TAP queried 2026-12-12 by muse_linesynth (object lacked checks in waves 1-2); control NGC 6543 returned.")
pd.DataFrame([row]).to_csv("work/muse_linesynth/catalogue_052727.csv",index=False)
print(row)
