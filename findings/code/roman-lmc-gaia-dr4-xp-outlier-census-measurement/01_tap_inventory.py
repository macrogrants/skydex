import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Gaia DR4 TAP_SCHEMA inventory + must-return canaries FIRST (frozen RULES 2026-12-13T06:28Z). No outlier selection.
import io, time, datetime, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4lmcxp/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4lmcxp/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    if os.path.exists(os.path.join(RAW,name+".csv")):
        df=pd.read_csv(os.path.join(RAW,name+".csv")); log(name+" cached reuse n=%d"%len(df)); return df,"CACHED"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:300]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns[:20])))); return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1)); continue
    log(name+" "+last); return None,last
def stop(m):
    log(m); sys.exit(2)
df,st=tap("tap_schema_tables_gaiadr4","SELECT table_name, schema_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
if df is None: stop("CANARY-A FAILED stop")
names=[str(x).split(".")[-1] for x in df.table_name.values]
need_tables=["gaia_source","ap_xp","xp_summary","ap_class"]
log("CANARY-A gaiadr4 tables n=%d xp_tables_present=%s"%((len(names)),[t for t in need_tables if t in names]))
if not all(t in names for t in need_tables): stop("CANARY-A FAILED missing xp tables; stop (FULL XP NOT CHECKED)")
log("ALL gaiadr4 tables sorted: "+" ".join(sorted(names)))
cols_need={
 "gaiadr4.gaia_source":"source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe",
 "gaiadr4.ap_xp":"source_id,teff_gspphot,logg_gspphot,mh_gspphot,feh_gspphot,libname_gspphot,teff_espucd,youthindex_espucd,spectraltype_espels,ew_espels_halpha,ew_espels_halpha_probability,flags_espels_halpha",
 "gaiadr4.xp_summary":"source_id,bp_n_transits,rp_n_transits,bp_chi_squared,rp_chi_squared,bp_standard_deviation,rp_standard_deviation,bp_n_relevant_bases,rp_n_relevant_bases,bp_relative_shrinking,rp_relative_shrinking,bp_n_contaminated_transits,rp_n_contaminated_transits,bp_n_blended_transits,rp_n_blended_transits",
 "gaiadr4.ap_class":"source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,classprob_dsc_specmod_star,classprob_dsc_specmod_galaxy,classprob_dsc_specmod_quasar,classlabel_dsc_joint,classlabel_oa,neuron_oa_dist,neuron_oa_dist_percentile_rank,classlabel_uca,neuron_uca_dist",
}
for tbl,need in cols_need.items():
    cols,st=tap("tap_schema_columns_"+tbl.split(".")[1],"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name="+Q+tbl+Q+" ORDER BY column_name")
    have=[str(x) for x in cols.column_name.values] if cols is not None else []
    missing=[c for c in need.split(",") if c not in have]
    log("COLUMNS %s present=%d missing_frozen=%s"%(tbl,len(have),missing))
    if missing: stop("CANARY-B FAILED missing frozen columns in "+tbl+"; stop")
# no per-source spectrum table check
has_spec=[n for n in names if ("xp" in n and "mean_spectrum" in n)]
log("PER-SOURCE XP spectrum tables in gaiadr4: %s (empty=frozen assumption holds)"%has_spec)
# C-C must-return by source_id in each xp table
SID="3836258810193119360"
for tbl,sel in [("ap_xp","source_id,teff_gspphot,logg_gspphot"),("xp_summary","source_id,bp_n_transits,rp_n_transits,bp_chi_squared,rp_chi_squared"),("ap_class","source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,neuron_oa_dist_percentile_rank")]:
    d,st=tap("canary_sid_"+tbl, "SELECT "+sel+" FROM gaiadr4."+tbl+" WHERE source_id="+SID)
    ok = d is not None and len(d)>=1 and np.isfinite(pd.to_numeric(d.iloc[0,1],errors="coerce")) if (d is not None and len(d)) else False
    # ap_xp col1 is teff; xp_summary col1 bp_n_transits; ap_class col1 star prob: all must be finite
    log("CANARY-C %s sid rows=%s firstvals=%s %s"%(tbl, (0 if d is None else len(d)), (list(d.iloc[0].values) if d is not None and len(d) else []), "PASSED" if ok else "FAILED"))
    if not ok: stop("CANARY-C FAILED "+tbl+"; stop")
# C-D Barnard PM control (pattern from gaiadr4lmcpm 01)
adql="SELECT TOP 50 source_id,ra,dec,pmra,pmdec,pmra_error,pmdec_error,phot_g_mean_mag,ref_epoch FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",269.454,4.734,0.02))"
df,st=tap("canary_barnard",adql)
ok=False
if df is not None and len(df):
    pmtot=np.sqrt(df.pmra.values**2+df.pmdec.values**2)
    pmtot=np.where(np.isfinite(df.pmra.values)&np.isfinite(df.pmdec.values),pmtot,np.nan)
    ok=bool(np.nanmax(pmtot)>1000) if np.isfinite(pmtot).any() else False
    log("CANARY-D Barnard rows=%d maxPMtot=%.1f %s"%(len(df),float(np.nanmax(pmtot)) if np.isfinite(pmtot).any() else -1,"PASSED" if ok else "FAILED"))
if not ok: stop("CANARY-D FAILED stop")
JOIN="FROM gaiadr4.gaia_source gs JOIN gaiadr4.ap_xp ax ON gs.source_id=ax.source_id JOIN gaiadr4.xp_summary xs ON gs.source_id=xs.source_id JOIN gaiadr4.ap_class ac ON gs.source_id=ac.source_id"
def cone_where(ra,dec,r):
    return " WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",gs.ra,gs.dec),CIRCLE("+Q+"ICRS"+Q+","+format(float(ra),".6f")+","+format(float(dec),".6f")+","+format(float(r),".6f")+"))"
# C-E LMC centre join count r=0.10
df,st=tap("canary_lmc_join_count01", "SELECT COUNT(*) AS n "+JOIN+cone_where(80.2826,-69.4822,0.10))
n01=int(df.iloc[0,0]) if df is not None and len(df) else None
log("CANARY-E LMC join r0.1 n=%s %s"%(n01,"PASSED" if (n01 is not None and n01>=500) else "FAILED"))
if not (n01 is not None and n01>=500): stop("CANARY-E FAILED; JOIN form untrusted (amendment fallback in RULES may be used)")
# cone counts for retrieval decision (mechanics only)
for lab,dec in [("main065",-69.4822),("control065",-68.1822)]:
    d,st=tap("count_join_"+lab, "SELECT COUNT(*) AS n "+JOIN+cone_where(80.2826,dec,0.65))
    log("COUNT join %s n=%s"%(lab,(None if d is None or len(d)==0 else int(d.iloc[0,0]))))
log("INVENTORY DONE")
