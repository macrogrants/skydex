import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# DR4 cone queries (frozen in RULES.md 2026-12-13T05:14Z). Canaries already passed (01).
# Centre (80.2826,-69.4822) r=0.65deg. Every ADQL+response cached in raw/; cached files reused.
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
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out); log(name+" cached reuse n=%d"%len(df)); return df,"CACHED"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=110)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:300]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(out,index=False)
            log("%s OK n=%d"%(name,len(df))); return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last); return None,last
CONE="1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",80.2826,-69.4822,0.65))"
BASE="g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.phot_g_mean_mag,g.bp_rp,g.ruwe"
queries={
 "dr4_vari_summary": "SELECT "+BASE+",s.in_vari_rrlyrae,s.in_vari_cepheid,s.in_vari_eclipsing_binary,s.in_vari_short_timescale,s.in_vari_long_period_variable,s.in_vari_rotation_modulation,s.in_vari_agn,s.in_vari_microlensing,s.range_mag_g_fov,s.trimmed_range_mag_g_fov,s.median_mag_g_fov,s.num_selected_g_fov FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id WHERE "+CONE,
 "dr4_classifier": "SELECT g.source_id,s.classifier_best_class_name,s.classifier_best_class_prob FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_classifier_result AS s ON g.source_id=s.source_id WHERE "+CONE,
 "dr4_vari_rrlyrae": "SELECT "+BASE+",s.pf,s.p1_o,s.best_classification,s.peak_to_peak_g FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_rrlyrae AS s ON g.source_id=s.source_id WHERE "+CONE,
 "dr4_vari_cepheid": "SELECT "+BASE+",s.pf,s.p1_o,s.type_best_classification,s.mode_best_classification,s.peak_to_peak_g FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_cepheid AS s ON g.source_id=s.source_id WHERE "+CONE,
 "dr4_vari_eclipsing_binary": "SELECT "+BASE+",s.frequency FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_eclipsing_binary AS s ON g.source_id=s.source_id WHERE "+CONE,
 "dr4_vari_short_timescale": "SELECT "+BASE+",s.frequency FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_short_timescale AS s ON g.source_id=s.source_id WHERE "+CONE,
 "dr4_vari_long_period_variable": "SELECT "+BASE+",s.score_lpv,s.model_phot_frequency FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_long_period_variable AS s ON g.source_id=s.source_id WHERE "+CONE,
 "dr4_vari_rotation_modulation": "SELECT "+BASE+",s.best_rotation_period FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_rotation_modulation AS s ON g.source_id=s.source_id WHERE "+CONE,
}
fails=0
for name,adql in queries.items():
    df,st=tap(name,adql)
    if df is None: fails+=1; log(name+" FAILED (recorded; continuing, table treated as not checked)")
    elif "source_id" in df.columns:
        nd=int(df.source_id.duplicated().sum())
        if nd: log("%s duplicate source_id rows=%d (kept in cache; dedup in match step)"%(name,nd))
log("DONE cone queries fails=%d"%fails)
