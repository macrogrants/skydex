import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, datetime
import pandas as pd, numpy as np, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4m13/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt"); open(LOG,"w").close()
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4m13/1.0 public-data research read-only TAP"}
Q=chr(39); failures=[]
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out,dtype={"source_id":str}); log("%s EXISTS n=%d"%(name,len(df))); return df
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d %r"%(r.status_code,r.text[:200]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str}); df.to_csv(out,index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" NOT_CHECKED "+last); failures.append(name); return None
CRA,CDEC=250.4218,36.4599
def tiles(cra,cdec):
    dra=0.25/max(np.cos(np.radians(cdec)),0.05)
    return [(cra+dx*dra,cdec+dy*0.25) for dx in (-1,1) for dy in (-1,1)]
def sep_deg(ra,dec,cra,cdec):
    return np.hypot((ra-cra)*np.cos(np.radians(cdec)),dec-cdec)
SRC="g.source_id,g.ra,g.dec,g.ra_error,g.dec_error,g.pmra,g.pmra_error,g.pmdec,g.pmdec_error,g.parallax,g.parallax_error,g.phot_g_mean_mag,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.bp_rp,g.ruwe,g.ref_epoch,g.visibility_periods_used,g.astrometric_params,g.phot_variable_flag"
def cone_query(tag,cra,cdec,cols,join=None):
    parts=[]
    for i,(ta,td) in enumerate(tiles(cra,cdec)):
        tbl=f"gaiadr4.gaia_source AS g"+(f" JOIN gaiadr4.{join} AS s ON g.source_id=s.source_id" if join else "")
        adql=f"SELECT {cols} FROM {tbl} WHERE 1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},{ta:.5f},{td:.5f},0.50))"
        df=tap(f"{tag}_{i}",adql)
        if df is not None and len(df): parts.append(df)
        elif df is None: failures.append(f"{tag}_{i}")
    if not parts: return None
    G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
    G=G[sep_deg(G.ra.values,G.dec.values,cra,cdec)<=0.75].copy()
    log(f"{tag} TOTAL unique r<=0.75 of ({cra},{cdec}) n={len(G)}")
    return G
G=cone_query("gaia_source_m13",CRA,CDEC,SRC)
if G is not None: G.to_csv(os.path.join(RAW,"gaia_source_m13.csv"),index=False)
INFLAGS=["in_vari_agn","in_vari_cepheid","in_vari_classifier_result","in_vari_compact_companion","in_vari_eclipsing_binary","in_vari_flaring_star","in_vari_long_period_variable","in_vari_microlensing","in_vari_planetary_transit","in_vari_pms_oscillator","in_vari_rotation_modulation","in_vari_rrlyrae","in_vari_short_timescale","in_vari_unsupervised","in_vari_yso"]
SUMCOLS="g.source_id,g.ra,g.dec,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.ref_epoch,g.ruwe,s.range_mag_g_fov,s.trimmed_range_mag_g_fov,s.std_dev_mag_g_fov,s.num_selected_g_fov,s.median_mag_g_fov,s.time_duration_g_fov,"+",".join("s."+c for c in INFLAGS)
S=cone_query("vari_summary_m13",CRA,CDEC,SUMCOLS,join="vari_summary")
if S is not None:
    S.to_csv(os.path.join(RAW,"vari_summary_m13.csv"),index=False)
    def truthy(s): return s.astype(str).str.lower().isin(["true","1"])
    TABLES={
     "classifier":("vari_classifier_result","s.classifier_best_class_name,s.classifier_best_class_prob,s.classifier_name","in_vari_classifier_result"),
     "rrlyrae":("vari_rrlyrae","s.pf,s.p1_o,s.best_classification,s.peak_to_peak_g","in_vari_rrlyrae"),
     "cepheid":("vari_cepheid","s.pf,s.p1_o,s.type_best_classification,s.mode_best_classification,s.peak_to_peak_g","in_vari_cepheid"),
     "eclipsing":("vari_eclipsing_binary","s.frequency,s.sample_classification,s.derived_primary_ecl_depth,s.global_ranking","in_vari_eclipsing_binary"),
     "long_period":("vari_long_period_variable","s.model_phot_frequency,s.model_g_amplitude,s.chemical_type,s.score_lpv","in_vari_long_period_variable"),
     "short_timescale":("vari_short_timescale","s.frequency,s.amplitude_estimate","in_vari_short_timescale"),
     "rotation":("vari_rotation_modulation","s.best_rotation_period,s.best_rotation_period_error,s.max_fit_amplitude","in_vari_rotation_modulation"),
    }
    for tname,(tab,cols,flag) in TABLES.items():
        ids=S.loc[truthy(S[flag]),"source_id"].astype(str).tolist() if flag in S else []
        log(f"{tname} flag-positive ids={len(ids)}")
        tparts=[]
        for i in range(0,len(ids),250):
            chunk=ids[i:i+250]
            adql=f"SELECT s.source_id,{cols} FROM gaiadr4.{tab} AS s WHERE s.source_id IN ({chr(39)+chr(44).join([]) if False else chr(39)+chr(39)+chr(44)+chr(39) if False else chr(39)})"  # placeholder overwritten below
            adql="SELECT s.source_id,"+cols+" FROM gaiadr4."+tab+" AS s WHERE s.source_id IN ("+",".join(chunk)+")"
            df=tap(f"{tname}flag_m13_{i//250}",adql)
            if df is not None and len(df): tparts.append(df)
        if tparts:
            T=pd.concat(tparts,ignore_index=True).drop_duplicates("source_id"); T.to_csv(os.path.join(RAW,f"{tname}_m13.csv"),index=False); log(f"{tname} TOTAL={len(T)}")
        else:
            pd.DataFrame(columns=["source_id"]).to_csv(os.path.join(RAW,f"{tname}_m13.csv"),index=False); log(f"{tname} TOTAL=0 ids={len(ids)}")
O=cone_query("gaia_source_offset",CRA,CDEC+1.0,SRC)
if O is not None: O.to_csv(os.path.join(RAW,"gaia_source_offset.csv"),index=False)
log("FAILURES: %s"%(failures if failures else "none")); log("QUERY DONE")
