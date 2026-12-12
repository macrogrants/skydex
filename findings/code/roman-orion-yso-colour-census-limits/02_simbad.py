import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import pandas as pd, json, datetime, requests, io, time
OUT="./work/muse_orionyso"
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=q),headers={"User-Agent":"astro-research-script/1.0"},timeout=300)
    print("HTTP",r.status_code,"bytes",len(r.content),flush=True)
    if r.status_code!=200: raise IOError(r.text[:500])
    return pd.read_csv(io.StringIO(r.text))
log={"date_utc":datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),"host":URL,"centre":[83.88,-5.37],"radius_deg":1.7,"controls":{}}
for nm in ["2MASS J05345802-0537587","V2455 Ori"]:
    try:
        d=tap(f"SELECT main_id, otype, ra, dec FROM basic WHERE main_id=\x27{nm}\x27")
        log["controls"][nm]=d.to_dict("records")
    except Exception as e: log["controls"][nm]=f"FAILED {e}"
q="SELECT main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(\x27ICRS\x27,ra,dec),CIRCLE(\x27ICRS\x27,83.88,-5.37,1.7))=1"
d=tap(q)
print("cone rows",len(d)); print(d.otype.value_counts().head(30).to_string())
d.to_csv(os.path.join(OUT,"simbad_cone17.csv"),index=False)
log["n_rows"]=int(len(d)); log["otype_top"]={str(k):int(v) for k,v in d.otype.value_counts().head(30).items()}
json.dump(log,open(os.path.join(OUT,"simbad_log.json"),"w"),indent=1)
print("DONE")
