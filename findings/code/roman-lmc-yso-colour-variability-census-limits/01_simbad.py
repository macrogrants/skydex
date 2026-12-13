import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# SIMBAD cones near 1018 centre: YSO classes (positive) + contaminants.
# Must-return control NGC 6543 (PN) first, as lmcpn. Harvard TAP mirror.
import requests, urllib.parse, io, datetime
import pandas as pd
H={"User-Agent":"astro-catalog-client/1.0"}
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=180); print("status",r.status_code,flush=True)
    if r.status_code!=200: print(r.text[:500]); return pd.DataFrame()
    t=r.text.strip()
    return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame()
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("CONTROL NGC6543:",ctrl.to_string() if len(ctrl) else ctrl,flush=True)
assert len(ctrl) and "6543" in str(ctrl.main_id.iloc[0]), "must-return control failed"
ra,dec,rad=80.3867,-69.5657,0.60
otypes=["Y*O","Y*?","TT*","Or*","Be*","Em*","PN","HII","WR*","Ab*","C*"]
cases=",".join("'%s'"%o for o in otypes)
q=f"""SELECT TOP 20000 main_id, ra, dec, otype, sp_type FROM basic
WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad}))
AND otype IN ({cases})"""
res=tap(q); print("cone060 rows",len(res))
if len(res): print(res.otype.value_counts().to_dict())
res.to_csv("work/muse_lmcyso/simbad_cone060.csv",index=False)
# YSO-only wide cone (2 deg) for denominator context: LMC YSO catalogues are sparse in SIMBAD
q2=f"""SELECT TOP 20000 main_id, ra, dec, otype, sp_type FROM basic
WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},2.0))
AND otype IN ('Y*O','Y*?','TT*','Or*')"""
res2=tap(q2); print("YSO cone2deg rows",len(res2))
if len(res2): print(res2.otype.value_counts().to_dict())
res2.to_csv("work/muse_lmcyso/simbad_yso_cone2deg.csv",index=False)
print("wrote simbad cones")
