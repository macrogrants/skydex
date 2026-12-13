import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# STEP 1 ONLY: TAP_SCHEMA inventory + must-return controls per DR4 NSS/BH/exoplanet table.
# No Roman matching. Sequential, generic UA, timeout=120s/attempt, 3 attempts/attempt-query.
# Unreachable after retries = UNAVAILABLE, recorded honestly; never scraped.
import io, time, datetime, sys, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4nss/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"inventory_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4nss/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=120):
    safe=name.replace("/","_")
    with open(os.path.join(RAW,safe+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:250]); log(name+" attempt%d "%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,safe+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns))))
            return df,"OK"
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" attempt%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE after %d attempts timeout=%ds :: %s"%(tries,timeout,last))
    return None,"UNAVAILABLE: "+last

results={}
# --- TAP_SCHEMA tables (canary: service must answer) ---
df,st=tap("schema_tables_gaiadr4_nss","SELECT table_name, schema_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
if df is None:
    log("CANARY SCHEMA FAILED -> all DR4 branches NOT CHECKED/UNAVAILABLE; stop"); sys.exit(2)
names=[str(x) for x in df.table_name.values]
log("SCHEMA gaiadr4 tables n=%d"%len(names))
cand=[n for n in names if any(k in n for k in ("bh_","exoplanet","nss_"))]
log("CANDIDATE TABLES "+json.dumps(cand))
results["schema"]={"n":len(names),"candidates":cand}
# --- columns + counts + TOP5 per candidate table (only source_id assumed) ---
want=["gaiadr4.bh_two_body_orbit","gaiadr4.gaia_exoplanet_candidates","gaiadr4.nss_two_body_orbit","gaiadr4.nss_two_body_orbit_supp","gaiadr4.nss_masses","gaiadr4.nss_multiple_orbits"]
for t in want:
    short=t.split(".")[-1]
    present = t in names
    results[short]={"present_in_schema":present}
    log("TABLE %s present=%s"%(t,present))
    if not present: continue
    d,st=tap("schema_columns_"+short,"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name")
    results[short]["columns_status"]=st
    if d is not None: results[short]["columns"]=list(d.column_name.values)
    d,st=tap("count_"+short,"SELECT COUNT(*) AS n FROM "+t)
    results[short]["count_status"]=st
    if d is not None and len(d): results[short]["count"]=int(d.iloc[0,0])
# TOP 5 (server-side limit) per table, sequential
for t in want:
    short=t.split(".")[-1]
    if not results[short].get("present_in_schema"): continue
    d,st=tap("top5b_"+short,"SELECT TOP 5 * FROM "+t)
    results[short]["top5_status"]=st
    if d is not None: results[short]["top5_columns"]=list(d.columns)
with open(os.path.join(RAW,"inventory_summary.json"),"w") as f: json.dump(results,f,indent=1,default=str)
log("INVENTORY-1 DONE")
print(json.dumps(results,indent=1,default=str)[:6000])
