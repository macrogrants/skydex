import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import requests, urllib.parse, io, datetime
import pandas as pd
H={"User-Agent":"astro-catalog-client/1.0"}
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
Q=chr(39)
def tap(q):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=180); print("status",r.status_code,flush=True)
    if r.status_code!=200: print(r.text[:500]); return pd.DataFrame()
    t=r.text.strip(); return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame()
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id="+Q+"omicron Cet"+Q)
print("CONTROL oCet:",ctrl.to_string() if len(ctrl) else ctrl,flush=True)
assert len(ctrl) and "Cet" in str(ctrl.main_id.iloc[0]), "must-return control failed"
ots=",".join(Q+x+Q for x in ("Mi*","SR*","C*"))
q=("SELECT TOP 10000 main_id, ra, dec, otype, sp_type FROM basic "
   "WHERE ra BETWEEN 264.5 AND 269.4 AND dec BETWEEN -31.3 AND -27.0 "
   "AND otype IN ("+ots+")")
res=tap(q); print("box rows",len(res)); print(res.otype.value_counts().to_dict() if len(res) else "",flush=True)
if len(res): print(res.head(20).to_string(),flush=True)
res.to_csv("work/muse_bulgeagb/simbad_box.csv",index=False)
print("wrote simbad_box.csv")
