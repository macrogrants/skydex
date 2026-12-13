import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen fetch (RULES.md 2026-12-13T16:00Z): NSS2/NSS2S/NSSM Kepler box, 1.0-deg Dec strips,
# sequential ESA TAP, timeout 180s x3 attempts. BH/EXO global lists reused read-only from
# muse_gaia4nss cached raw/ (provenance in RULES) - not re-queried.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_kepnss4/raw"); LOG=os.path.join(RAW,"fetch_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-kepnss4/1.0 public-data research read-only TAP"}
BOX=(279.18,302.10,36.38,52.76)
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    if os.path.exists(os.path.join(RAW,name+".csv")):
        log(name+" SKIP cached"); return pd.read_csv(os.path.join(RAW,name+".csv"))
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="2000000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:200]); log(name+" att%d "%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%d"%(name,len(df),len(df.columns))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE timeout=%ds tries=%d :: %s"%(timeout,tries,last)); return None

summary={}
BASE="source_id,solution_id,solution_type,subtype,ra,dec,pmra,pmdec,parallax,period,eccentricity,mass_function,significance,gof"
TABLES={"nss2":("gaiadr4.nss_two_body_orbit",BASE),
        "nss2s":("gaiadr4.nss_two_body_orbit_supp",BASE),
        "nssm":("gaiadr4.nss_multiple_orbits",BASE+",period2")}
ra1,ra2,dec1,dec2=BOX
edges=[]; x=dec1
while x<dec2-1e-9: edges.append((x,min(x+1.0,dec2))); x+=1.0
for key,(table,cols) in TABLES.items():
    parts=[]; okstrips=[]
    for lo,hi in edges:
        name="%s_dec%.2f"%(key,lo)
        q=("SELECT %s FROM %s WHERE ra BETWEEN %r AND %r AND dec BETWEEN %r AND %r"%(cols,table,ra1,ra2,lo,hi))
        d=tap(name,q,timeout=180)
        if d is None: okstrips.append((lo,False)); continue
        okstrips.append((lo,True)); parts.append(d)
    if parts:
        allp=pd.concat(parts,ignore_index=True)
        # strip-boundary duplicates impossible (BETWEEN inclusive both edges could dup boundary rows): dedupe on source+solution
        ndup=len(allp)-allp.drop_duplicates(subset=["source_id","solution_id"]).shape[0] if "solution_id" in allp else 0
        if ndup: allp=allp.drop_duplicates(subset=["source_id","solution_id"],keep="first")
        allp.to_csv(os.path.join(RAW,"%s_1087.csv"%key),index=False)
        summary[key]={"n":len(allp),"boundary_dupes_removed":int(ndup),"strips_ok":okstrips}
        log("%s TOTAL n=%d dupes=%d strips=%s"%(key,len(allp),ndup,okstrips))
    else:
        summary[key]={"n":None,"strips_ok":okstrips}; log("%s NO STRIPS OK"%key)
with open(os.path.join(RAW,"fetch_summary.json"),"w") as f: json.dump(summary,f,indent=1,default=str)
log("FETCH DONE "+json.dumps(summary,default=str))
print(json.dumps(summary,indent=1,default=str))
