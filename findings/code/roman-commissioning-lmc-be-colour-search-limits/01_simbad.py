import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# SIMBAD positive-control sample: known Be*/Em* stars near the 1018 centre, plus the
# broader emitter classes for disposition. Must-return control first (NGC 6543).
import requests, csv, urllib.parse, io, datetime
import pandas as pd
H={"User-Agent":"astro-catalog-client/1.0"}
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=180); print("status",r.status_code,flush=True)
    if r.status_code!=200: print(r.text[:400]); return pd.DataFrame()
    t=r.text.strip()
    return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame()
print(datetime.datetime.now(datetime.timezone.utc).isoformat())
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("CONTROL NGC6543:",ctrl.to_string() if len(ctrl) else ctrl,flush=True)
assert len(ctrl) and "6543" in str(ctrl.main_id.iloc[0]), "must-return control failed"
ra,dec,rad=80.3867,-69.5657,0.45
q=f"""SELECT TOP 5000 main_id, ra, dec, otype, sp_type FROM basic
WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad}))
AND otype IN ('Be*','Em*','WR','sg*','Y*','H*','PN','HII','Mi*','SR*','C*')"""
res=tap(q); print("cone rows",len(res)); print(res.otype.value_counts().to_dict() if len(res) else "")
res.to_csv("work/muse_lmcbe/simbad_cone045.csv",index=False)
print("wrote simbad_cone045.csv")
