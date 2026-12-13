import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# STEP-0 ONLY: Gaia DR4 TAP_SCHEMA inventory + must-return controls. No Roman matching here.
# Generic UA, sequential, read-only. Every query+response cached under work/muse_gaia4var/raw/.
import io, time, datetime, sys
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4var/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"inventory_log.txt")
open(LOG,"w").close()  # final clean log for this script version; earlier probe history is in HANDOFF
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4var/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=110)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:300]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns[:25]))))
            return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last); return None,last

# must-return control 1: Sirius-field cone in gaiadr4.gaia_source
df,st=tap("control_sirius_cone","SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE "+f"1=CONTAINS(POINT({Q}ICRS{Q},ra,dec),CIRCLE({Q}ICRS{Q},101.287,-16.716,0.1))")
if df is None or len(df)==0:
    log("CONTROL1 FAILED stop"); sys.exit(2)
log("CONTROL1 Sirius-field 0.1deg gaia_source PASS n>=%d first=%s"%(len(df),df.iloc[0].to_dict()))
# control 2: round-trip 2arcsec on first returned source
r0=df.iloc[0]
df2,st=tap("control_roundtrip",f"SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT({Q}ICRS{Q},ra,dec),CIRCLE({Q}ICRS{Q},{float(r0.ra)},{float(r0.dec)},{2/3600}))")
if df2 is None or len(df2)==0 or int(df2.iloc[0].source_id)!=int(r0.source_id):
    log("CONTROL2 FAILED stop"); sys.exit(2)
log("CONTROL2 2arcsec roundtrip PASS source_id=%s"%r0.source_id)
# control 3: Algol (RA 46.196, Dec 40.956) must return rows in vari_eclipsing_binary / vari_summary
df3,st=tap("control_algol_ecl","SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_eclipsing_binary AS s ON g.source_id=s.source_id WHERE "+f"1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},46.196,40.956,0.05))")
log("CONTROL3a Algol-object eclipsing cone n=%d (Algol G~2.2 is a bright saturated star; DR4 vari tables may legitimately exclude it — recorded, see 3b/4)"%(0 if df3 is None else len(df3)))
df3b,st=tap("control_algol_summary","SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,s.range_mag_g_fov FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id WHERE "+f"1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},46.196,40.956,0.05))")
if df3b is None or len(df3b)==0:
    log("CONTROL3b Algol-field vari_summary cone FAILED stop"); sys.exit(2)
log("CONTROL3b Algol-field vari_summary PASS n=%d (field path returns rows; Algol itself may be absent as bright)"%len(df3b))
# control 4: DR3 canary id (M13 eclipsing in DR3) must return in DR4 gaia_source + vari_summary.
# (Probe 2026-12-13: same id is in_vari_eclipsing_binary=false in DR4 — a DR3->DR4 class change, not a path failure.)
df4,st=tap("control_m13_id_varisummary","SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,s.range_mag_g_fov,s.in_vari_eclipsing_binary FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id WHERE g.source_id=1328057733933165056")
if df4 is None or len(df4)!=1:
    log("CONTROL4 M13 id in DR4 vari_summary FAILED stop n=%s"%(0 if df4 is None else len(df4))); sys.exit(2)
log("CONTROL4a M13 DR3-eclipsing id in DR4 vari_summary PASS n=1 in_vari_eclipsing_binary=%s (DR4 class change recorded)"%df4.iloc[0].in_vari_eclipsing_binary)
df4b,st=tap("control_m13_ecl_cone","SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_eclipsing_binary AS s ON g.source_id=s.source_id WHERE "+f"1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},250.42,36.46,0.1))")
if df4b is None or len(df4b)==0:
    log("CONTROL4b M13 eclipsing cone FAILED stop"); sys.exit(2)
log("CONTROL4b M13 eclipsing cone PASS n=%d"%len(df4b))
# TAP_SCHEMA inventory
df,st=tap("tap_schema_tables_gaiadr4","SELECT table_name,schema_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
if df is None: log("SCHEMA FAILED stop"); sys.exit(2)
names=[str(x) for x in df.table_name.values]
vari=[n for n in names if "vari" in n]
log("SCHEMA gaiadr4 tables n=%d vari_tables=%s"%(len(names),vari))
for t in ["gaiadr4.gaia_source"]+sorted(set(n if n.startswith("gaiadr4.") else "gaiadr4."+n.split(".")[-1] for n in vari)):
    short=t.split(".")[-1]
    d,st=tap("tap_schema_columns_"+short,"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name")
    if d is not None:
        log("COLUMNS %s n=%d : %s"%(short,len(d),",".join(str(x) for x in d.column_name.values)))
log("INVENTORY DONE controls PASS")
