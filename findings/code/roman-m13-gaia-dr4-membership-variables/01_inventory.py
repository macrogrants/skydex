import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, datetime, sys
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4m13/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"inventory_log.txt"); open(LOG,"w").close()
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4m13/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=120)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d %r"%(r.status_code,r.text[:200]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str}); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns[:30])))); return df
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last); return None
# C1 Barnard
d=tap("control_barnard","SELECT TOP 20 source_id,ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE ABS(pmdec)>5000 AND 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",269.454,4.734,0.2))")
if d is None or len(d)==0: log("C1 FAIL stop"); sys.exit(2)
import numpy as np
pm=np.hypot(pd.to_numeric(d.pmra,errors="coerce"),pd.to_numeric(d.pmdec,errors="coerce"))
log("C1 Barnard-field max|PM|=%.1f mas/yr %s"%(np.nanmax(pm),"PASS" if np.nanmax(pm)>1000 else "FAIL"))
if not np.nanmax(pm)>1000: sys.exit(2)
r0=d.iloc[int(np.nanargmax(pm))]
d2=tap("control_roundtrip","SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",%s,%s,%s))"%(float(r0.ra),float(r0.dec),5/3600))
log("C2 roundtrip %s"%("PASS" if d2 is not None and len(d2) and str(d2.iloc[0].source_id)==str(r0.source_id) else "check-rows n=%s"%(0 if d2 is None else len(d2))))
# C3 M13 rrlyrae cone via join
d3=tap("control_m13_rrlyrae","SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,s.pf,s.p1_o FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_rrlyrae AS s ON g.source_id=s.source_id WHERE "+f"1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},250.4218,36.4599,0.05))")
log("C3 M13-centre vari_rrlyrae cone n=%s %s"%(0 if d3 is None else len(d3),"PASS" if d3 is not None and len(d3)>0 else "FAIL"))
if d3 is None or len(d3)==0: sys.exit(2)
# schema
t=tap("tap_schema_tables_gaiadr4","SELECT table_name,schema_name FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
if t is None: sys.exit(2)
log("SCHEMA n=%d vari=%s"%(len(t),[x for x in t.table_name if "vari" in str(x)]))
for tab in ["gaia_source","vari_summary","vari_rrlyrae","vari_cepheid","vari_eclipsing_binary","vari_long_period_variable","vari_short_timescale","vari_rotation_modulation","vari_classifier_result"]:
    d=tap("tap_schema_columns_"+tab,"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name="+Q+"gaiadr4."+tab+Q+" ORDER BY column_name")
    if d is not None: log("COLUMNS %s : %s"%(tab,",".join(str(x) for x in d.column_name.values)))
log("INVENTORY DONE")
