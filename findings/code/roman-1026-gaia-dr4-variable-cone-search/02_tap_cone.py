import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# DR4 cone queries (frozen RULES 2026-12-14T09:30Z; mechanics per Amendment A1 2026-12-14:
# ESA sync first / AIP partner async fallback, vari-table-first joins, single-query fetch
# when COUNT<9000 else keyset pagination, COUNT-checked, 408/503 backoff, never fabricate).
# All cached in raw/.
import io, time, datetime, json, re
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr41026var/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
AIP="https://gaia.aip.de/tap/async"
HDR={"User-Agent":"sky-gaiadr41026var/1.0 public-data research read-only TAP"}
Q=chr(39); PAGE=4000; BACKOFF=[5,15,30,60,120]
CONE="1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",282.25,38.33334,0.80))"
BASE="g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.phot_g_mean_mag,g.bp_rp,g.ruwe"
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
MODE=[None]
def fetch_text(adql):
    if MODE[0]!="aip":
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=110)
            if r.status_code==200 and r.text.strip() and not r.text.lstrip().startswith("<"):
                if MODE[0] is None: log("TAP endpoint: ESA sync")
                MODE[0]="esa"; return r.text
            log("ESA non-CSV HTTP %d head=%r"%(r.status_code,r.text[:160]))
        except Exception as e:
            log("ESA FAILED %s %s"%(type(e).__name__,e))
        MODE[0]="aip"; log("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (Amendment A1)")
    try:
        r=requests.post(AIP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",PHASE="RUN",MAXREC="10000",QUERY=adql),headers=HDR,timeout=180,allow_redirects=False)
        job=r.headers.get("Location")
        if r.status_code not in (200,303) or not job:
            log("AIP submit HTTP %d head=%r"%(r.status_code,r.text[:200])); return None
        for _ in range(150):
            time.sleep(2)
            g=requests.get(job,headers=HDR,timeout=180)
            if "COMPLETED" in g.text: break
            if "ERROR" in g.text or "ABORTED" in g.text:
                m=re.search(r"errorSummary[^>]*>(.*?)</uws:errorSummary>",g.text,re.S)
                log("AIP job ERROR: %s"%((m.group(1)[:300] if m else g.text[:300]))); return None
        else:
            log("AIP job poll timeout 300s"); return None
        res=job.rstrip("/")+"/results/result"
        g=requests.get(res,params={"FORMAT":"csv"},headers=HDR,timeout=600)
        if g.status_code==200 and g.text.strip() and not g.text.lstrip().startswith("<"):
            return g.text
        log("AIP result HTTP %d head=%r"%(g.status_code,g.text[:200])); return None
    except Exception as e:
        log("AIP FAILED %s %s"%(type(e).__name__,e)); return None
def tap_once(name,adql,tries=6):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        txt=fetch_text(adql)
        if txt is not None:
            try: return pd.read_csv(io.StringIO(txt)),"OK"
            except Exception as e: log(name+" parse FAILED %s"%e)
        if a<tries-1: time.sleep(BACKOFF[min(a,len(BACKOFF)-1)])
    return None,"FAILED all tries"
def fetch_table(name,cols,fromjoin,dedup=True,complete_by="unique"):
    """COUNT-checked fetch: single vari-first query if COUNT<9000, else keyset pagination.
    Complete iff fetched == COUNT (unique ids, or rows when complete_by='rows' for the
    multi-row-per-source classifier joins). Truncated tables keep fetched rows (lower-bound denominators)."""
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out); log(name+" cached reuse n=%d"%len(df))
        cnt=None; cf=os.path.join(RAW,name+"_count.csv")
        if os.path.exists(cf):
            try:
                cdf=pd.read_csv(cf); cnt=int(cdf.iloc[0,0]) if len(cdf) else None
            except Exception: cnt=None
        if cnt is None:
            cdf,cst=tap_once(name+"_count","SELECT COUNT(*) AS n FROM "+fromjoin+" WHERE "+CONE,tries=3)
            if cdf is not None and len(cdf):
                try:
                    cnt=int(cdf.iloc[0,0]); cdf.to_csv(cf,index=False); log(name+" count refetched=%d saved"%cnt)
                except Exception: cnt=None
        u=int(len(df)) if complete_by=="rows" else (int(pd.to_numeric(df.source_id,errors="coerce").nunique()) if "source_id" in df.columns else int(len(df)))
        return df,dict(cached=True,count=cnt,n_unique=u,n_rows=int(len(df)),complete=bool(cnt is not None and u==cnt),truncated=bool(cnt is not None and u!=cnt))
    cdf,st=tap_once(name+"_count","SELECT COUNT(*) AS n FROM "+fromjoin+" WHERE "+CONE)
    cnt=None
    if cdf is not None and len(cdf):
        try: cnt=int(cdf.iloc[0,0])
        except Exception: cnt=None
    if cdf is not None: cdf.to_csv(os.path.join(RAW,name+"_count.csv"),index=False)
    log(name+" COUNT=%s status=%s"%(cnt,st))
    frames=[]; truncated=False
    def uniq(fr):
        if not fr: return 0
        a=pd.concat(fr,ignore_index=True)
        if complete_by=="rows": return int(len(a))
        return int(pd.to_numeric(a.source_id,errors="coerce").nunique()) if "source_id" in a.columns else -1
    if cnt is not None and cnt<9000:
        df,st2=tap_once(name+"_all","SELECT "+cols+" FROM "+fromjoin+" WHERE "+CONE)
        if df is not None and "source_id" in df.columns:
            frames=[df]
            if uniq(frames)!=cnt:
                log(name+" single-fetch fetched=%d != COUNT=%d; falling back to pagination (keeping single-fetch rows)"%(uniq(frames),cnt))
        else:
            log(name+" single-fetch FAILED (%s); falling back to pagination"%st2)
    if not frames:
        last=None; npages=0
        while True:
            npages+=1
            keyset=("" if last is None else " AND g.source_id>"+str(last))
            adql="SELECT TOP %d %s FROM %s WHERE %s%s ORDER BY g.source_id"%(PAGE,cols,fromjoin,CONE,keyset)
            df,st3=tap_once("%s_page%d"%(name,npages),adql)
            if df is None:
                truncated=True; log(name+" page %d FAILED (%s) -> TRUNCATED at fetched rows"%(npages,st3)); break
            if len(df)==0: break
            if "source_id" not in df.columns:
                truncated=True; log(name+" page lacks source_id -> TRUNCATED"); break
            frames.append(df)
            last=int(pd.to_numeric(df.source_id,errors="coerce").max())
            if len(df)<PAGE: break
            if npages>=200:
                truncated=True; log(name+" page cap -> TRUNCATED"); break
    if frames:
        allf=pd.concat(frames,ignore_index=True)
    else:
        allf=pd.DataFrame()
    if len(allf) and "source_id" in allf.columns and dedup:
        allf=allf.drop_duplicates(subset=["source_id"],keep="first").sort_values("source_id").reset_index(drop=True)
    elif len(allf) and "source_id" in allf.columns:
        allf=allf.sort_values("source_id").reset_index(drop=True)
    allf.to_csv(out,index=False)
    u=uniq([allf]) if len(allf) else 0
    complete=(cnt is not None and u==cnt)
    if cnt is not None and u!=cnt: truncated=True
    else: truncated=False
    meta=dict(count=cnt,n_unique=int(u),truncated=bool(truncated),complete=bool(complete),endpoint=MODE[0])
    log(name+" DONE unique=%d count=%s complete=%s truncated=%s endpoint=%s"%(u,cnt,complete,truncated,MODE[0]))
    return allf,meta
FLAGS=["in_vari_rrlyrae","in_vari_cepheid","in_vari_eclipsing_binary","in_vari_short_timescale","in_vari_long_period_variable","in_vari_rotation_modulation","in_vari_agn","in_vari_microlensing","in_vari_flaring_star","in_vari_yso"]
def VF(table): return "gaiadr4.%s AS s JOIN gaiadr4.gaia_source AS g ON g.source_id=s.source_id"%table
queries=[
 ("dr4_vari_summary", BASE+"," + ",".join("s."+f for f in FLAGS)+",s.range_mag_g_fov,s.trimmed_range_mag_g_fov,s.median_mag_g_fov,s.num_selected_g_fov", VF("vari_summary")),
 ("dr4_vari_rrlyrae", BASE+",s.pf,s.p1_o,s.best_classification,s.peak_to_peak_g", VF("vari_rrlyrae")),
 ("dr4_vari_cepheid", BASE+",s.pf,s.p1_o,s.type_best_classification,s.mode_best_classification,s.peak_to_peak_g", VF("vari_cepheid")),
 ("dr4_vari_eclipsing_binary", BASE+",s.frequency", VF("vari_eclipsing_binary")),
 ("dr4_vari_short_timescale", BASE+",s.frequency", VF("vari_short_timescale")),
 ("dr4_vari_long_period_variable", BASE+",s.score_lpv,s.model_phot_frequency", VF("vari_long_period_variable")),
 ("dr4_vari_rotation_modulation", BASE+",s.best_rotation_period", VF("vari_rotation_modulation")),
]
status={}
for name,cols,fj in queries:
    df,meta=fetch_table(name,cols,fj); status[name]=meta
spec=["vari_rrlyrae","vari_cepheid","vari_eclipsing_binary","vari_short_timescale","vari_long_period_variable","vari_rotation_modulation"]
# Amendment A3: classifier rows fetched by source_id IN-chunks over the cone ids already
# fetched for each specific table (PK lookups; cone membership already established).
# The 3-way cone joins repeatedly hit AIP 30s statement / 60s proxy timeouts.
clf_frames=[]
for sp in spec:
    # Amendment A5: classifier NOT CHECKED via TAP (AIP timeouts on every
    # vari_classifier_result form, attempts logged 2026-12-14; ESA unavailable).
    name="dr4_classifier_in_"+sp
    src=pd.read_csv(os.path.join(RAW,"dr4_"+sp+".csv"))
    nids=int(pd.to_numeric(src.source_id,errors="coerce").nunique()) if len(src) and "source_id" in src.columns else 0
    status[name]=dict(n_rows=0,complete=False,truncated=False,not_checked=True,endpoint=MODE[0],ids=nids)
    log(name+" NOT_CHECKED (Amendment A5; ids=%d)"%nids)
if clf_frames:
    clf=pd.concat(clf_frames,ignore_index=True)
    clf["classifier_best_class_prob"]=pd.to_numeric(clf.classifier_best_class_prob,errors="coerce")
    clf=clf.sort_values(["source_id","classifier_best_class_prob"],ascending=[True,False]).drop_duplicates("source_id",keep="first")
    status["dr4_classifier_merged"]=dict(n_unique=int(clf.source_id.nunique()))
else:
    clf=pd.DataFrame(columns=["source_id","classifier_best_class_name","classifier_best_class_prob"]); status["dr4_classifier_merged"]=dict(n_unique=0)
clf.to_csv(os.path.join(RAW,"dr4_classifier.csv"),index=False)
log("classifier merged unique=%d"%len(clf))
df3,meta3=fetch_table("dr3_vari_summary","g.source_id","gaiadr3.vari_summary AS s JOIN gaiadr3.gaia_source AS g ON g.source_id=s.source_id")
status["dr3_vari_summary"]=meta3
log("DONE cone queries status=%s"%json.dumps(status))
json.dump(status,open(os.path.join(RAW,"tap_status.json"),"w"),indent=1)
