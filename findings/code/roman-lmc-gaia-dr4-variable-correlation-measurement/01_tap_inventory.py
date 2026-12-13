import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Gaia DR4 TAP_SCHEMA inventory + canaries FIRST. No Roman matching. Every query+response cached in work/.../raw/.
import io, time, datetime, sys
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4varlmc/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4varlmc-measurement/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=110)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:300]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns[:20]))))
            return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last); return None,last
# CANARY A: TAP_SCHEMA must list gaiadr4 vari tables
df,st=tap("tap_schema_tables_gaiadr4","SELECT table_name, schema_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
if df is None: log("CANARY-A FAILED stop"); sys.exit(2)
names=[str(x) for x in df.table_name.values]
vari=[n for n in names if "vari" in n]
log("CANARY-A gaiadr4 tables n=%d vari=%s"%(len(names),vari))
if not any("vari_rrlyrae" in n for n in names):
    log("CANARY-A FAILED: no vari_rrlyrae in TAP_SCHEMA; stop"); sys.exit(2)
# CANARY B: columns for gaia_source + each vari table found
cols=[]
for t in ["gaiadr4.gaia_source"]+[n if n.startswith("gaiadr4.") else "gaiadr4."+n.split(".")[-1] for n in vari]:
    short=t.split(".")[-1]
    d,st=tap("tap_schema_columns_"+short,"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name")
    if d is not None: cols.append(short+": "+",".join(str(x) for x in d.column_name.values))
for c in cols: log("COLUMNS "+c)
# CANARY C: tiny LMC cone count in vari_rrlyrae (table-presence canary only; no Roman matching yet)
cone="1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",80.35,-69.55,0.1))"
df,st=tap("canary_rrlyrae_lmc0p1deg","SELECT COUNT(*) AS n FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_rrlyrae AS s ON g.source_id=s.source_id WHERE "+cone)
if df is None or len(df)==0 or int(df.iloc[0,0])<1:
    log("CANARY-C FAILED stop"); sys.exit(2)
log("CANARY-C PASSED n=%s"%df.iloc[0,0])
log("INVENTORY DONE")
