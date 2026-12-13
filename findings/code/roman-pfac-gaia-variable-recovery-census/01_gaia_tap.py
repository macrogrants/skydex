import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, time, datetime, sys
import pandas as pd, requests
RAW="work/muse_gaiavars/raw"
LOG="work/muse_gaiavars/raw/query_log.txt"
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-pfac-measurement/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line, flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(adql, tries=3):
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC="500000", QUERY=adql), headers=HDR, timeout=110)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"FAILED HTTP {r.status_code} bodyhead={r.text[:200]!r}"; log(adql[:80]+" :: "+last); continue
            return pd.read_csv(io.StringIO(r.text)), "OK"
        except Exception as e:
            last=f"FAILED {type(e).__name__} {e}"; log(adql[:80]+" :: "+last)
        time.sleep(3*(a+1))
    return None, last
def cone():
    return f"1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},264.094,73.103,1.0))"
# CANARY a: known M13 eclipsing source by id
df,st=tap(f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_eclipsing_binary AS s ON g.source_id=s.source_id WHERE g.source_id=1328057733933165056")
log(f"CANARY-A vari_eclipsing_binary by-id {st} n={0 if df is None else len(df)}")
if df is None or len(df)!=1:
    log("CANARY-A FAILED stop"); sys.exit(2)
# CANARY b: small PFAC cone count in vari_summary
df,st=tap(f"SELECT COUNT(*) AS n FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_summary AS s ON g.source_id=s.source_id WHERE 1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},264.094,73.103,0.1))")
log(f"CANARY-B vari_summary PFAC 0.1deg {st} df={None if df is None else df.to_dict(chr(114)+chr(101)+chr(99)+chr(111)+chr(114)+chr(100)+chr(115))}")
if df is None or len(df)==0 or int(df.iloc[0,0])<1:
    log("CANARY-B FAILED stop"); sys.exit(2)
log("CANARIES PASSED querying main cone radius 1.0 deg centre 264.094 73.103")
queries={
 "vari_summary": "SELECT g.source_id,g.ra,g.dec,g.pmra,g.pmdec,g.phot_g_mean_mag,g.ruwe,g.bp_rp,s.range_mag_g_fov,s.trimmed_range_mag_g_fov,s.iqr_mag_g_fov,s.std_dev_mag_g_fov,s.num_selected_g_fov,s.median_mag_g_fov FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_summary AS s ON g.source_id=s.source_id WHERE "+cone(),
 "vari_classifier_result": "SELECT g.source_id,s.best_class_name,s.best_class_score FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_classifier_result AS s ON g.source_id=s.source_id WHERE "+cone(),
 "vari_rrlyrae": "SELECT g.source_id,s.pf,s.p1_o FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_rrlyrae AS s ON g.source_id=s.source_id WHERE "+cone(),
 "vari_cepheid": "SELECT g.source_id,s.pf,s.p1_o FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_cepheid AS s ON g.source_id=s.source_id WHERE "+cone(),
 "vari_eclipsing_binary": "SELECT g.source_id,s.frequency FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_eclipsing_binary AS s ON g.source_id=s.source_id WHERE "+cone(),
 "vari_short_timescale": "SELECT g.source_id,s.frequency FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_short_timescale AS s ON g.source_id=s.source_id WHERE "+cone(),
 "vari_ms_oscillator": "SELECT g.source_id,s.frequency1 FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_ms_oscillator AS s ON g.source_id=s.source_id WHERE "+cone(),
}
for name,adql in queries.items():
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        log(name+" exists on disk, reuse"); continue
    df,st=tap(adql)
    log(f"{name} {st} n={0 if df is None else len(df)}")
    if df is not None: df.to_csv(out,index=False)
log("DONE")
