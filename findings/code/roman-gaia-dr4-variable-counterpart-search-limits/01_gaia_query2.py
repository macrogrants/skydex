import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# v2 per RULES amendment 2026-12-13T05:58Z: summary cone tiles (cached reuse),
# then by-id fetches restricted to vari_summary flag-positive ids.
import io, time, datetime
import pandas as pd, numpy as np, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4var/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4var/1.0 public-data research read-only TAP"}
Q=chr(39); failures=[]
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=240):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out,dtype={"source_id":str}); log("%s EXISTS reuse n=%d"%(name,len(df))); return df
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:200]); log(name+" :: "+last[:160]); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str}); df.to_csv(out,index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last[:160]); time.sleep(3*(a+1))
    log(name+" NOT_CHECKED "+last); failures.append(name); return None
BOXES={"1049":(149.0,151.5,1.2,3.2),"1062":(57.5,60.5,-50.5,-48.0),"1084":(259.5,267.5,71.5,74.5)}
SRC="g.source_id,g.ra,g.dec,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.ref_epoch,g.ruwe"
INFLAGS=["in_vari_agn","in_vari_cepheid","in_vari_classifier_feature","in_vari_classifier_result","in_vari_compact_companion","in_vari_eclipsing_binary","in_vari_flaring_star","in_vari_gvd_classifier_feature","in_vari_long_period_variable","in_vari_microlensing","in_vari_planetary_transit","in_vari_pms_oscillator","in_vari_rotation_modulation","in_vari_rrlyrae","in_vari_short_timescale","in_vari_unsupervised","in_vari_yso"]
SUMCOLS=SRC+",s.range_mag_g_fov,s.trimmed_range_mag_g_fov,s.std_dev_mag_g_fov,s.iqr_mag_g_fov,s.num_selected_g_fov,s.median_mag_g_fov,s.time_duration_g_fov,"+",".join("s."+c for c in INFLAGS)
TABLES={ # tname: (table, cols, summary flag)
 "classifier":("vari_classifier_result","s.classifier_best_class_name,s.classifier_best_class_prob,s.classifier_name","in_vari_classifier_result"),
 "rrlyrae":("vari_rrlyrae","s.pf,s.p1_o,s.best_classification,s.peak_to_peak_g","in_vari_rrlyrae"),
 "cepheid":("vari_cepheid","s.pf,s.p1_o,s.type_best_classification,s.mode_best_classification,s.peak_to_peak_g","in_vari_cepheid"),
 "eclipsing":("vari_eclipsing_binary","s.frequency,s.sample_classification,s.derived_primary_ecl_depth,s.global_ranking","in_vari_eclipsing_binary"),
 "long_period":("vari_long_period_variable","s.model_phot_frequency,s.model_g_amplitude,s.chemical_type,s.score_lpv","in_vari_long_period_variable"),
 "short_timescale":("vari_short_timescale","s.frequency,s.amplitude_estimate","in_vari_short_timescale"),
 "rotation":("vari_rotation_modulation","s.best_rotation_period,s.best_rotation_period_error,s.max_fit_amplitude","in_vari_rotation_modulation"),
 "flaring":("vari_flaring_star","s.num_flares,s.flares_g_amplitude","in_vari_flaring_star"),
 "yso":("vari_yso","s.timescale_g,s.amplitude_g,s.periodicity_index_g","in_vari_yso"),
 "agn":("vari_agn","s.fractional_variability_g,s.half_range_g,s.qso_variability","in_vari_agn"),
 "pms_oscillator":("vari_pms_oscillator","s.membership_pms_osc,s.num_frequencies","in_vari_pms_oscillator"),
}
STEP=0.7; RAD=0.55
def truthy(s): return s.astype(str).str.lower().isin(["true","1"])
for prog,(ra1,ra2,dec1,dec2) in BOXES.items():
    summ_path=os.path.join(RAW,f"summary_{prog}.csv")
    if os.path.exists(summ_path):
        G=pd.read_csv(summ_path,dtype={"source_id":str}); log(f"{prog} summary EXISTS n={len(G)}")
    else:
        dec_c=(dec1+dec2)/2; cosd=np.cos(np.radians(dec_c)); ra_step=STEP/max(cosd,0.05)
        racs=[]; x=ra1+0.35*ra_step
        while x<ra2: racs.append(round(float(x),4)); x+=ra_step
        if not racs or racs[-1]<ra2-0.35*ra_step: racs.append(round(float(ra2-0.1*ra_step),4))
        decs=[]; y=dec1+0.35
        while y<dec2: decs.append(round(float(y),4)); y+=STEP
        if not decs or decs[-1]<dec2-0.35: decs.append(round(float(dec2-0.1),4))
        log(f"{prog} summary cone tiles n={len(racs)*len(decs)} r={RAD}")
        parts=[]
        for cra in racs:
            for cdec in decs:
                tag=f"summary_{prog}_c{cra:.2f}_{cdec:.2f}".replace("-","m").replace(".","p")
                adql=(f"SELECT {SUMCOLS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id "
                      f"WHERE 1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},{cra},{cdec},{RAD}))")
                df=tap(tag,adql)
                if df is not None and len(df): parts.append(df)
        if not parts: log(f"{prog} summary NO PARTS"); failures.append(prog+"_summary"); continue
        G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
        G=G[(G.ra>=ra1)&(G.ra<=ra2)&(G.dec>=dec1)&(G.dec<=dec2)].copy()
        G.to_csv(summ_path,index=False); log(f"{prog} summary TOTAL unique in-box={len(G)}")
    for tname,(tab,cols,flag) in TABLES.items():
        final=os.path.join(RAW,f"{tname}_{prog}.csv")
        # reuse completed all-id fetch for 1049 classifier/period tables already totalled (detected by log TOTAL lines handled manually: keep existing file if present and prog==1049 and tname in done set)
        done1049={"classifier","rrlyrae","cepheid","eclipsing","long_period"}
        if prog=="1049" and tname in done1049 and os.path.exists(final):
            log(f"{prog} {tname} keep completed all-id fetch n={len(pd.read_csv(final,dtype={'source_id':str}))}"); continue
        ids=G.loc[truthy(G[flag]),"source_id"].astype(str).tolist() if flag in G else []
        log(f"{prog} {tname} flag-positive ids={len(ids)}")
        tparts=[]
        for i in range(0,len(ids),250):
            chunk=ids[i:i+250]
            adql=f"SELECT s.source_id,{cols} FROM gaiadr4.{tab} AS s WHERE s.source_id IN ({','.join(chunk)})"
            df=tap(f"{tname}flag_{prog}_{i//250}",adql)
            if df is not None and len(df): tparts.append(df)
        if tparts:
            T=pd.concat(tparts,ignore_index=True).drop_duplicates("source_id"); T.to_csv(final,index=False); log(f"{prog} {tname} TOTAL={len(T)} (flag={len(ids)})")
        elif ids:
            log(f"{prog} {tname} TOTAL=0 despite flag-positive ids (recorded)"); pd.DataFrame(columns=["source_id"]).to_csv(final,index=False)
        else:
            pd.DataFrame(columns=["source_id"]).to_csv(final,index=False); log(f"{prog} {tname} TOTAL=0 (no flag-positive ids)")
log("FAILURES/NOT_CHECKED: %s"%(failures if failures else "none")); log("QUERY2 DONE")
