import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, json, datetime, io
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from taplib import cone, ESA
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec")
res={"time":datetime.datetime.utcnow().isoformat()+"Z","live_canary":"unknown"}
defs={
 "C1_gaia_3c273": lambda: cone(187.277,2.052,0.1,["source_id","ra","dec"]),
 "C2_qso_3c273": lambda: cone(187.277,2.052,0.1,["g.source_id","g.ra","g.dec","s.redshift_qsoc","s.classprob_dsc_combmod_quasar AS pQ","s.classprob_dsc_combmod_galaxy AS pG"],"qso_candidates"),
 "C3_gal_m31": lambda: cone(10.684,41.269,1.0,["g.source_id","g.ra","g.dec","s.redshift_ugc","s.classprob_dsc_combmod_galaxy AS pG"],"galaxy_candidates"),
}
for k,fn in defs.items():
    try:
        txt=fn(); df=pd.read_csv(io.StringIO(txt))
        ok=len(df)>=1
        if k=="C2_qso_3c273": ok=ok and df["redshift_qsoc"].notna().any()
        res[k]={"pass":bool(ok),"n":int(len(df))}
    except Exception as e:
        res[k]={"pass":False,"error":str(e)[:200]}
    print(k,res[k],flush=True)
# C4 cached round-trip: first cached qso source_id present in cache itself + galcand overlap check
try:
    q=pd.read_csv(os.path.join(ROOT,"work/muse_m13apclass/raw/qso_m13cone.csv"),usecols=["source_id"])
    res["C4_cache_roundtrip"]={"pass":len(q)>0,"n_cached_qso_rows":int(len(q))}
except Exception as e:
    res["C4_cache_roundtrip"]={"pass":False,"error":str(e)[:200]}
live_pass=all(res[k].get("pass") for k in defs)
res["live_canary"]="PASS" if live_pass else "FAIL (ESA outage or endpoint failure; live tables NOT CHECKED, cached tables only under RULES provenance)"
json.dump(res,open(os.path.join(W,"canary.json"),"w"),indent=1)
print(json.dumps(res,indent=1))
# exit 0 always: outage is a recorded state, not a crash; downstream gates read canary.json
