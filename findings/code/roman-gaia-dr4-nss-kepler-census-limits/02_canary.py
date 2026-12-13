import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Canary (RULES frozen): post-fetch 2-arcsec cone round-trip per fetched NSS table must
# return the TOP-1 fetched row's source_id (1=CONTAINS syntax, gaia4nss diagnosis).
# Sequential, timeout 120s x3. Failure = that table NOT CHECKED for matching.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_kepnss4/raw")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-kepnss4/1.0 public-data research read-only TAP"}
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(os.path.join(RAW,"canary_log.txt"),"a").write(line+"\n")
res={}
for key,table in [("nss2","gaiadr4.nss_two_body_orbit"),("nss2s","gaiadr4.nss_two_body_orbit_supp"),("nssm","gaiadr4.nss_multiple_orbits")]:
    d=pd.read_csv(os.path.join(RAW,"%s_1087.csv"%key))
    r0=d.iloc[0]; sid=int(r0.source_id); ra=float(r0.ra); dec=float(r0.dec)
    q=("SELECT TOP 5 source_id,ra,dec FROM %s WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%r,%r,%r))"%(table,ra,dec,2.0/3600.0))
    ok=False; last=""
    for a in range(3):
        try:
            rr=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=HDR,timeout=120)
            if rr.status_code!=200 or rr.text.lstrip().startswith("<"):
                last="HTTP %d %r"%(rr.status_code,rr.text[:150]); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(rr.text))
            ok = sid in df.source_id.astype("int64").values if len(df) else False
            last="n=%d ids=%s"%(len(df),list(df.source_id.values)[:5]); break
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); time.sleep(5*(a+1))
    res[key]={"source_id":sid,"ra":ra,"dec":dec,"pass":bool(ok),"detail":last}
    log("%s canary sid=%d pass=%s %s"%(key,sid,ok,last))
json.dump(res,open(os.path.join(RAW,"canary_summary.json"),"w"),indent=1)
print(json.dumps(res,indent=1))
