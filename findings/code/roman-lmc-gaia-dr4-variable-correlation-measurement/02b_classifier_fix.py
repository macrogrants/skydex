import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Amendment A1: per-table classifier queries (full-cone classifier hit MAXREC, cache deleted).
import io, time, datetime
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4varlmc/raw"); LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4varlmc-measurement/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out); log(name+" cached reuse n=%d"%len(df)); return df
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=110)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                log(name+" FAILED HTTP %d %r"%(r.status_code,r.text[:200])); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(out,index=False); log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            log(name+" FAILED %s %s"%(type(e).__name__,e)); time.sleep(3*(a+1))
    log(name+" FAILED recorded"); return None
CONE="1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",80.2826,-69.4822,0.65))"
parts=[]
for t in ["vari_rrlyrae","vari_cepheid","vari_eclipsing_binary","vari_short_timescale","vari_long_period_variable","vari_rotation_modulation"]:
    adql="SELECT g.source_id,s.classifier_best_class_name,s.classifier_best_class_prob,s.classifier_name FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_classifier_result AS s ON g.source_id=s.source_id JOIN gaiadr4."+t+" AS v ON g.source_id=v.source_id WHERE "+CONE
    df=tap("dr4_classifier_"+t,adql)
    if df is not None and len(df): parts.append(df)
if parts:
    allc=pd.concat(parts,ignore_index=True)
    allc.to_csv(os.path.join(RAW,"dr4_classifier_allrows.csv"),index=False)
    prob=pd.to_numeric(allc.classifier_best_class_prob,errors="coerce")
    allc=allc.assign(_p=prob).sort_values("_p",ascending=False).drop_duplicates("source_id",keep="first").drop(columns=["_p"])
    allc.to_csv(os.path.join(RAW,"dr4_classifier.csv"),index=False)
    log("merged classifier unique sources=%d from part rows=%d classifiers=%s"%(len(allc),sum(len(x) for x in parts),sorted(allc.classifier_name.astype(str).unique().tolist())[:10] if "classifier_name" in allc else "n/a"))
log("DONE02b")
