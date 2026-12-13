import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD cones near the 1018 centre (80.3472,-69.5552) / lmcbe centre
# (80.3867,-69.5657): an all-object cone for generic disposition and a wide
# red-class cone. Must-return controls NGC 6543 and BAT99 109 first.
import requests, urllib.parse, io, datetime
import pandas as pd
H={"User-Agent":"astro-catalog-client/1.0"}
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
W="work/muse_lmc213excess"
def tap(q,label):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    for attempt in (1,2,3,4):
        r=requests.get(url,headers=H,timeout=300); print(label,"attempt",attempt,"status",r.status_code,flush=True)
        if r.status_code==200: break
        print(r.text[:300],flush=True)
    if r.status_code!=200:
        print(r.text[:800],flush=True); return pd.DataFrame()
    t=r.text.strip()
    return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame()
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id = 'NGC 6543'","CONTROL_NGC6543")
print("CONTROL NGC6543:",ctrl.to_string() if len(ctrl) else ctrl,flush=True)
assert len(ctrl) and any("6543" in str(x) for x in ctrl.main_id), "must-return NGC6543 failed"
ctrl2=tap("SELECT main_id, ra, dec, otype, sp_type FROM basic WHERE main_id = 'BAT99 109'","CONTROL_BAT99")
print("CONTROL BAT99-109:",ctrl2.to_string() if len(ctrl2) else ctrl2,flush=True)
assert len(ctrl2) and any("BAT99" in str(x) for x in ctrl2.main_id), "must-return BAT99 failed"
ra,dec=80.3867,-69.5657
res=tap("SELECT TOP 40000 main_id, ra, dec, otype, sp_type FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',80.3867,-69.5657,0.60))","cone060_all")
print("cone060_all rows",len(res),flush=True)
if len(res): print(res.otype.value_counts().head(25).to_dict(),flush=True)
res.to_csv(f"{W}/simbad_cone060_all.csv",index=False)
otypes=["Y*O","Y*?","TT*","Or*","C*","Mi*","Be*","Em*","PN","HII","WR*","Ab*"]
cases=",".join("'%s'"%o for o in otypes)
res2=tap("SELECT TOP 20000 main_id, ra, dec, otype, sp_type FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',80.3867,-69.5657,2.0)) AND otype IN ("+cases+")","cone2deg_red")
print("cone2deg_red rows",len(res2),flush=True)
if len(res2): print(res2.otype.value_counts().to_dict(),flush=True)
res2.to_csv(f"{W}/simbad_cone2deg_red.csv",index=False)
print("wrote simbad cones")
