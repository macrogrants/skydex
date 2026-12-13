import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# 02 canary (RULES sec2): 2as 1=CONTAINS round-trip on TOP-1 fetched row per NEW table.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_eclipticnss"); RAW=os.path.join(W,"raw")
LOG=os.path.join(RAW,"canary_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-eclipticnss/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def taponce(name,adql):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(3):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=120)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                log(name+" att%d HTTP %d head=%r"%(a+1,r.status_code,r.text[:200])); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str})
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            log(name+" att%d FAIL %s: %s"%(a+1,type(e).__name__,e)); time.sleep(5*(a+1))
    return None
TABLES={"nss2":"gaiadr4.nss_two_body_orbit","nss2s":"gaiadr4.nss_two_body_orbit_supp",
        "nssm":"gaiadr4.nss_multiple_orbits","nssms":"gaiadr4.nss_multiple_orbits_supp"}
out={}
for key,table in TABLES.items():
    p=os.path.join(RAW,"%s_allfields.csv"%key)
    if not os.path.exists(p):
        out[key]={"status":"NOT_CHECKED no fetched rows"}; log(key+" no file"); continue
    d=pd.read_csv(p,dtype={"source_id":str},usecols=["source_id","ra","dec"])
    if len(d)==0:
        out[key]={"status":"NO_ROWS fetched n=0"}; log(key+" n=0"); continue
    r0=d.iloc[0]; sid=str(r0.source_id); ra=float(r0.ra); dec=float(r0.dec)
    adql=("SELECT TOP 5 source_id,ra,dec FROM %s WHERE 1=CONTAINS(POINT(%sICRS%s,ra,dec),CIRCLE(%sICRS%s,%r,%r,%r))"
          %(table,Q,Q,Q,Q,ra,dec,2.0/3600.0))
    df=taponce("canary_%s_roundtrip"%key,adql)
    ok = df is not None and sid in set(df.source_id.astype(str))
    out[key]={"status":"PASS" if ok else "FAIL","source_id":sid,"n":(None if df is None else len(df))}
    log("%s canary %s sid=%s"%(key,out[key]["status"],sid))
json.dump(out,open(os.path.join(W,"canary_results.json"),"w"),indent=1)
log("CANARY DONE "+json.dumps(out))
