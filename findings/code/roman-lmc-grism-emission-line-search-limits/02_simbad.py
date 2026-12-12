import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# SIMBAD Harvard TAP cone for known emitters near the 1028 grism footprint; must-return control first.
import requests, csv, urllib.parse, io, time
H={"User-Agent":"astro-catalog-client/1.0"}
def tap(q):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=180); print("status",r.status_code,flush=True)
    if r.status_code!=200: print(r.text[:400]); return []
    lines=r.text.strip().splitlines()
    return list(csv.DictReader(io.StringIO(r.text))) if len(lines)>=2 else []
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("CONTROL NGC6543:",ctrl,flush=True)
assert ctrl and "6543" in ctrl[0].get("main_id",""), "must-return control failed"
ra,dec,rad=80.389,-69.431,1.3
q=f"""SELECT TOP 1000 main_id, ra, dec, otype FROM basic
WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad}))
AND otype IN ('PN','HII','WR','Be*','Em*','QSO','Sy1','Sy2','LIN','Seyfert')"""
res=tap(q); print("cone rows",len(res))
with open("work/muse_grism_lmc/simbad_cone.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["main_id","ra","dec","otype"]); w.writeheader()
    for r in res: w.writerow({k:r.get(k,"") for k in w.fieldnames})
print("wrote simbad_cone.csv")
