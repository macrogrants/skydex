import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, sys, requests, pandas as pd

UA={"User-Agent":"sky-gaia4new/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
OUT="work/muse_gaia4new/gaia"
os.makedirs(OUT,exist_ok=True)
log=open("work/muse_gaia4new/tap_inventory_log.txt","a")

def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()

def query(adql,label,timeout=120,tries=3):
    """Sequential TAP query; returns text or None; logs every attempt."""
    last=None
    for a in range(1,tries+1):
        try:
            r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},
                           headers=UA,timeout=timeout)
            logmsg(f"{label} attempt{a}: HTTP {r.status_code} len {len(r.text)}")
            if r.status_code==200 and len(r.text.strip())>0:
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:200]!r}"
        except Exception as e:
            last=f"FAIL {e!r}"; logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(5)
    logmsg(f"{label}: ALL {tries} ATTEMPTS FAILED :: {last}")
    return None

def save(txt,name):
    if txt is None: return None
    open(f"{OUT}/{name}","w").write(txt)
    try:
        df=pd.read_csv(io.StringIO(txt))
        logmsg(f"saved {name}: {len(df)} rows, cols {list(df.columns)}")
        return df
    except Exception as e:
        logmsg(f"saved {name} but CSV parse failed: {e!r} head {txt[:200]!r}")
        return None

logmsg(f"=== DR4 TAP inventory start (endpoint {EP}, UA sky-gaia4new/1.0, timeout 120s) ===")
# 1. TAP_SCHEMA inventory
txt=query("SELECT table_name, table_type, description FROM TAP_SCHEMA.tables","TAP_SCHEMA.tables")
tables=save(txt,"tap_schema_tables.csv")
dr4_tables=[]
if tables is not None and len(tables):
    tn=tables["table_name"].astype(str)
    for pat in ("gaia","dr4"):
        sub=tables[tn.str.lower().str.contains(pat,regex=False)]
        logmsg(f"TAP_SCHEMA.tables matching '{pat}': {len(sub)}")
        for _,r in sub.iterrows():
            logmsg(f"  TABLE {r['table_name']} | {r.get('table_type','')} | {str(r.get('description',''))[:120]}")
    cand=tables[tn.str.lower().str.contains("dr4",regex=False) & tn.str.lower().str.contains("gaia",regex=False)]
    dr4_tables=list(cand["table_name"].astype(str))
    logmsg(f"DR4 candidate tables (name contains gaia+dr4): {dr4_tables}")
    # also any gaiadr* tables
    cand2=tables[tn.str.lower().str.contains("gaiadr",regex=False)]
    logmsg(f"All gaiadr* tables: {list(cand2['table_name'].astype(str))}")
else:
    logmsg("TAP_SCHEMA.tables EMPTY/UNREACHABLE -> per-table NOT CHECKED (see log)")

txt=query("SELECT schema_name, description FROM TAP_SCHEMA.schemas","TAP_SCHEMA.schemas")
save(txt,"tap_schema_schemas.csv")

# column lists for candidate DR4 tables (+ gaiadr3 reference)
targets=[]
for t in dr4_tables:
    targets.append(t)
if "gaiadr3.gaia_source" not in targets: targets.append("gaiadr3.gaia_source")
for t in targets:
    txt=query(f"SELECT column_name, datatype, unit, description FROM TAP_SCHEMA.columns WHERE table_name='{t}'",f"cols {t}")
    save(txt,"tap_schema_columns_"+t.replace(".","_")+".csv")

# 2. Must-return controls. Prefer DR4 table if listed; else DR3 TAP-path control.
ctrl_table=None
for t in dr4_tables:
    if t.lower().endswith("gaia_source"): ctrl_table=t; break
if ctrl_table is None and dr4_tables: ctrl_table=dr4_tables[0]
use_table=ctrl_table if ctrl_table else "gaiadr3.gaia_source"
logmsg(f"CONTROL table chosen: {use_table} (DR4 table found: {ctrl_table is not None})")
ctrl=f"SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM {use_table} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1"
txt=query(ctrl,"CONTROL1 Sirius-field 0.1deg cone")
save(txt,"control_sirius_origin.csv")
nrows=0; ra0=dec0=None
if txt:
    lines=txt.strip().splitlines()
    nrows=len(lines)-1
    logmsg(f"CONTROL1 rows (excl header): {nrows}")
    if nrows>=1 and len(lines)>1:
        parts=lines[1].split(",")
        try: ra0,dec0=float(parts[1]),float(parts[2])
        except Exception as e: logmsg(f"CONTROL1 parse of first row failed: {e!r}")
save(txt,"control1.csv")
if ra0 is not None:
    ctrl2=f"SELECT source_id,ra,dec FROM {use_table} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra0},{dec0},{2/3600}))=1"
    txt2=query(ctrl2,"CONTROL2 2arcsec round-trip cone")
    save(txt2,"control2.csv")
    n2=(len(txt2.strip().splitlines())-1) if txt2 else -1
    logmsg(f"CONTROL2 rows: {n2}")
else:
    logmsg("CONTROL2 SKIPPED: CONTROL1 returned no usable row")

ok = (nrows>0)
logmsg(f"CONTROL RESULT: {'PASS' if ok else 'FAIL — empties not trusted'}")
logmsg(f"DR4_TABLES_LISTED: {dr4_tables}")
logmsg(f"DR4_STATUS: {'REACHABLE_AND_CONTROL_PASS' if (ctrl_table and ok) else ('TABLE_LISTED_CONTROL_FAIL' if ctrl_table else 'NOT_LISTED_OR_UNREACHABLE')}")
print("INVENTORY DONE")
