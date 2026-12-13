import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Gaia DR4 TAP_SCHEMA inventory + must-return canaries FIRST (frozen RULES 2026-12-13T06:16Z). No outlier selection.
import io, time, datetime, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4lmcpm/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4lmcpm-measurement/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:300]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns[:24]))))
            return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last); return None,last
df,st=tap("tap_schema_tables_gaiadr4","SELECT table_name, schema_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
if df is None: log("CANARY-A FAILED stop"); sys.exit(2)
names=[str(x) for x in df.table_name.values]
log("CANARY-A gaiadr4 tables n=%d has_gaia_source=%s"%(len(names),any("gaia_source" in n for n in names)))
if not any("gaia_source" in n for n in names): log("CANARY-A FAILED stop"); sys.exit(2)
need=["source_id","ra","dec","ref_epoch","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe","ra_error","dec_error"]
cols,st=tap("tap_schema_columns_gaia_source","SELECT column_name, datatype, unit, description FROM TAP_SCHEMA.columns WHERE table_name="+Q+"gaiadr4.gaia_source"+Q+" ORDER BY column_name")
have=[str(x) for x in cols.column_name.values] if cols is not None else []
missing=[c for c in need if c not in have]
log("COLUMNS gaia_source present=%d missing_frozen=%s"%(len(have),missing))
if missing: log("CANARY-B FAILED missing frozen columns; stop"); sys.exit(2)
# CANARY C1: Proxima must-return with PMtot>1000
adql="SELECT TOP 50 source_id,ra,dec,pmra,pmdec,pmra_error,pmdec_error,phot_g_mean_mag,ref_epoch FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",269.454,4.734,0.02))"
df,st=tap("canary_barnard",adql)
ok=False
if df is not None and len(df):
    pmtot=np.sqrt(np.nansum(np.c_[df.pmra.values**2,df.pmdec.values**2],axis=1))
    pmtot=np.where(np.isfinite(df.pmra.values)&np.isfinite(df.pmdec.values),pmtot,np.nan)
    ok=bool(np.nanmax(pmtot)>1000) if np.isfinite(pmtot).any() else False
    log("CANARY-C1 Barnard rows=%d maxPMtot=%.1f %s"%(len(df),float(pmtot.max()) if len(pmtot) else -1,"PASSED" if ok else "FAILED"))
if not ok: log("CANARY-C1 FAILED stop"); sys.exit(2)
# CANARY C2: LMC centre 0.1deg count >=1000
adql="SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",80.2826,-69.4822,0.1))"
df,st=tap("canary_lmc_centre_count",adql)
ok = df is not None and len(df) and int(df.iloc[0,0])>=1000
log("CANARY-C2 LMC0.1deg n=%s %s"%((None if df is None or len(df)==0 else int(df.iloc[0,0])),"PASSED" if ok else "FAILED"))
if not ok: log("CANARY-C2 FAILED stop"); sys.exit(2)
# Cone counts (mechanics for pagination decision, frozen rule >=480000 -> tiles)
for lab,dec in [("main065",-69.4822),("control065",-68.1822)]:
    adql="SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",80.2826,"+str(dec)+",0.65))"
    df,st=tap("count_"+lab,adql)
    log("COUNT %s n=%s"%(lab,(None if df is None or len(df)==0 else int(df.iloc[0,0]))))
log("INVENTORY DONE")
