import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# TAP_SCHEMA inventory + canaries A-E (frozen RULES 2026-12-14T09:30Z; transport/form
# mechanics per Amendment A1 2026-12-14: ESA sync first, AIP partner async fallback,
# vari-first joins, no-ORDER-BY single fetch). Cached in raw/.
import io, time, datetime, sys, re
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr41026var/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
AIP="https://gaia.aip.de/tap/async"
HDR={"User-Agent":"sky-gaiadr41026var/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
BACKOFF=[5,15,30,60,120]
MODE=[None]
def fetch_text(adql):
    """One attempt: ESA sync first (unless latched to AIP); on non-CSV/failure switch to AIP async once per run."""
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
def tap(name,adql,tries=6):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out); log(name+" cached reuse n=%d"%len(df)); return df
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        txt=fetch_text(adql)
        if txt is not None:
            try:
                df=pd.read_csv(io.StringIO(txt)); df.to_csv(out,index=False)
                log("%s OK endpoint=%s n=%d cols=%s"%(name,MODE[0],len(df),",".join(map(str,df.columns[:24])))); return df
            except Exception as e:
                log(name+" parse FAILED %s"%e)
        if a<tries-1: time.sleep(BACKOFF[min(a,len(BACKOFF)-1)])
    log(name+" FAILED all tries"); return None
# CANARY A: schema tables
df=tap("tap_schema_tables_gaiadr4","SELECT table_name, schema_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
if df is None: log("CANARY-A FAILED stop"); sys.exit(2)
names=[str(x) for x in df.table_name.values]; vari=[n for n in names if "vari" in n]
log("CANARY-A gaiadr4 tables n=%d vari=%s"%(len(names),vari))
need=["vari_rrlyrae","vari_cepheid","vari_eclipsing_binary","vari_short_timescale","vari_long_period_variable","vari_rotation_modulation","vari_summary","vari_classifier_result"]
missing=[n for n in need if not any(n in x for x in names)]
if missing: log("CANARY-A FAILED missing %s stop"%missing); sys.exit(2)
# CANARY B: columns (gaiadr4 tables) + gaiadr3 vari table presence (client-side filter; LIKE form 400s on AIP)
for t in ["gaiadr4.gaia_source","gaiadr4.vari_summary","gaiadr4.vari_classifier_result","gaiadr4.vari_rrlyrae","gaiadr4.vari_cepheid","gaiadr4.vari_eclipsing_binary","gaiadr4.vari_short_timescale","gaiadr4.vari_long_period_variable","gaiadr4.vari_rotation_modulation"]:
    short=t.replace(".","_")
    d=tap("tap_schema_columns_"+short,"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name")
    if d is None: log("CANARY-B FAILED columns %s stop"%t); sys.exit(2)
    log("COLUMNS %s: %s"%(t,",".join(str(x) for x in d.column_name.values)))
d=tap("tap_schema_tables_gaiadr3_all","SELECT table_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr3"+Q+" ORDER BY table_name")
if d is not None:
    v=[str(x) for x in d.table_name.values if "vari" in str(x)]
    log("CANARY-B gaiadr3 vari tables=%s"%v)
    if not any("vari_summary" in x for x in v): log("CANARY-B DR3 vari_summary NOT FOUND (N2 will be NOT CHECKED)")
else:
    log("CANARY-B DR3 tables query FAILED (N2 will be NOT CHECKED)")
# CANARY C (Amendment A1 form): RR count r=2.0deg must return >=1; r=0.1deg count logged (genuinely 0 in probe)
for rad,tag,need1 in [(2.0,"canary_rrlyrae_1026_2p0deg",True),(0.1,"canary_rrlyrae_1026_0p1deg",False)]:
    cone="1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",282.25,38.33334,"+str(rad)+"))"
    df=tap(tag,"SELECT COUNT(*) AS n FROM gaiadr4.vari_rrlyrae AS s JOIN gaiadr4.gaia_source AS g ON g.source_id=s.source_id WHERE "+cone)
    if df is None or len(df)==0: log("CANARY-C FAILED %s stop"%tag); sys.exit(2)
    log("CANARY-C %s n=%s"%(tag,df.iloc[0,0]))
    if need1 and int(df.iloc[0,0])<1: log("CANARY-C FAILED r=2deg count<1 stop"); sys.exit(2)
log("CANARY-C PASSED")
# CANARY D (Amendment A1 form): COUNT-checked single fetch (no ORDER BY) of the eclipsing cone must match COUNT
C08="1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",282.25,38.33334,0.80))"
cnt=tap("canary_d_eclipsing_count","SELECT COUNT(*) AS n FROM gaiadr4.vari_eclipsing_binary AS s JOIN gaiadr4.gaia_source AS g ON g.source_id=s.source_id WHERE "+C08)
rows=tap("canary_d_eclipsing_rows","SELECT g.source_id,s.frequency FROM gaiadr4.vari_eclipsing_binary AS s JOIN gaiadr4.gaia_source AS g ON g.source_id=s.source_id WHERE "+C08)
if cnt is None or rows is None or len(cnt)==0:
    log("CANARY-D FAILED stop"); sys.exit(2)
nc=int(cnt.iloc[0,0]); nu=int(rows.source_id.nunique()) if "source_id" in rows.columns else -1
log("CANARY-D eclipsing cone COUNT=%d fetched_unique=%d"%(nc,nu))
if nc<1 or nu!=nc: log("CANARY-D FAILED (stop)"); sys.exit(2)
log("CANARY-D PASSED")
# CANARY E (Amendment A1): identical-row check vs ESA-recorded sibling values (gaiadr4eclipticxp Amendment A2)
ap=tap("canary_e_apxp_identical","SELECT source_id,teff_gspphot,logg_gspphot FROM gaiadr4.ap_xp WHERE source_id=3836258810193119360")
eok=False
if ap is not None and len(ap)==1:
    te=float(ap.teff_gspphot.iloc[0]); lg=float(ap.logg_gspphot.iloc[0])
    eok=(abs(te-6130.099)<0.01 and abs(lg-4.1784)<0.001)
    log("CANARY-E ap_xp SID row teff=%s logg=%s expected 6130.099/4.1784 match=%s"%(te,lg,eok))
else:
    log("CANARY-E FAILED no identical row")
if not eok: log("CANARY-E FAILED stop (mirror not trusted)"); sys.exit(2)
log("CANARY-E PASSED endpoint=%s"%MODE[0])
log("INVENTORY DONE all canaries passed endpoint=%s"%MODE[0])
