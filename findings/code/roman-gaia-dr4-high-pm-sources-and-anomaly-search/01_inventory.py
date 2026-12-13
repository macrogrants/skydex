import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, requests, pandas as pd

UA={"User-Agent":"sky-gaia4pm/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
OUT="work/muse_gaia4pm/gaia"; os.makedirs(OUT,exist_ok=True)
log=open("work/muse_gaia4pm/tap_inventory_log.txt","a")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()
def query(adql,label,timeout=180,tries=3):
    last=None
    for a in range(1,tries+1):
        try:
            r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
            logmsg(f"{label} attempt{a}: HTTP {r.status_code} len {len(r.text)}")
            if r.status_code==200 and len(r.text.strip())>0 and "503" not in r.text[:50]:
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:200]!r}"
        except Exception as e:
            last=f"FAIL {e!r}"; logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(5)
    logmsg(f"{label}: ALL ATTEMPTS FAILED :: {last}")
    return None
def save(txt,name):
    if txt is None: return None
    open(f"{OUT}/{name}","w").write(txt)
    try:
        df=pd.read_csv(io.StringIO(txt)); logmsg(f"saved {name}: {len(df)} rows cols={list(df.columns)[:14]}")
        return df
    except Exception as e:
        logmsg(f"saved {name} parse fail {e!r} head={txt[:200]!r}"); return None

logmsg("=== muse_gaia4pm DR4 TAP inventory start ===")
txt=query("SELECT table_name, table_type, description FROM TAP_SCHEMA.tables WHERE table_name LIKE '%dr4%'","TAP_SCHEMA dr4 tables")
T=save(txt,"tap_schema_dr4_tables.csv")
dr4=[]
if T is not None and len(T):
    dr4=list(T.table_name.astype(str))
    logmsg(f"gaiadr4 tables ({len(dr4)}):")
    for t in dr4: logmsg(f"  {t}")
else:
    logmsg("TAP_SCHEMA dr4 tables EMPTY/FAILED -> listed tables NOT CHECKED if this persists")
txt=query("SELECT schema_name, description FROM TAP_SCHEMA.schemas","TAP_SCHEMA.schemas")
save(txt,"tap_schema_schemas.csv")

KEY=["gaiadr4.gaia_source","gaiadr4.all_source_astrometry"]
for t in KEY+([x for x in dr4 if "astrom" in x.lower() and x not in KEY]):
    txt=query(f"SELECT column_name, datatype, unit, description FROM TAP_SCHEMA.columns WHERE table_name='{t}'",f"cols {t}")
    df=save(txt,"tap_schema_columns_"+t.replace(".","_")+".csv")
    if df is not None:
        cols=list(df.column_name.astype(str))
        keep=[c for c in cols if any(k in c for k in ("source_id","ra","dec","pmra","pmdec","parallax","ref_epoch","phot_g","phot_bp","phot_rp","astrometric_params","ruwe"))]
        logmsg(f"{t} relevant cols: {keep}")

# Must-return controls on a known high-PM star: Barnard (269.454,+4.734, PM ~10280 mas/yr)
for t in KEY:
    if dr4 and t not in dr4:
        logmsg(f"CONTROL {t}: table not listed -> NOT CHECKED for this table"); continue
    ctrl=(f"SELECT TOP 20 source_id,ra,dec,pmra,pmdec,parallax,ref_epoch,phot_g_mean_mag "
          f"FROM {t} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',269.454,4.734,0.1))=1")
    txt=query(ctrl,f"CONTROL Barnard cone on {t}")
    df=save(txt,"control_barnard_"+t.replace(".","_")+".csv")
    if df is None or len(df)==0:
        logmsg(f"CONTROL {t}: FAIL (no rows)"); continue
    pm=((df.pmra**2+df.pmdec**2)**0.5) if "pmra" in df else pd.Series(dtype=float)
    logmsg(f"CONTROL {t}: {len(df)} rows; max PMtot={pm.max() if len(pm) else 'NA'} mas/yr; n PMtot>1000: {int((pm>1000).sum()) if len(pm) else 0}")
    if len(pm) and (pm>1000).any():
        b=df.loc[pm.idxmax()]
        logmsg(f"  Barnard candidate source_id={b.source_id} ra={b.ra} dec={b.dec} pmra={b.pmra} pmdec={b.pmdec} plx={b.get('parallax')} ref_epoch={b.get('ref_epoch')} G={b.get('phot_g_mean_mag')}")
        ctrl2=f"SELECT source_id,ra,dec,pmra,pmdec FROM {t} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(b.ra)},{float(b.dec)},{2/3600}))=1"
        txt2=query(ctrl2,f"CONTROL2 roundtrip {t}")
        df2=save(txt2,"control2_"+t.replace(".","_")+".csv")
        logmsg(f"CONTROL2 {t}: rows={len(df2) if df2 is not None else 'FAILED'}")
        logmsg(f"CONTROL_RESULT {t}: PASS" if df2 is not None and len(df2)>0 else f"CONTROL_RESULT {t}: FAIL roundtrip")
    else:
        logmsg(f"CONTROL_RESULT {t}: FAIL (no PMtot>1000 row; Barnard PM not verified on this table)")
logmsg("INVENTORY DONE")
