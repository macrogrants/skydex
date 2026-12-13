import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# STEP-0: Gaia DR4 TAP_SCHEMA inventory for spec/classification/redshift tables + must-return controls C1-C4 (frozen RULES).
# Sequential, read-only, generic UA. Unreachable = NOT CHECKED per table, no scraping.
import io, time, datetime, sys
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4spec/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"inventory_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4spec/1.0"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=110):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:300]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns[:30]))))
            return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last+" :: NOT CHECKED"); return None,last

open(LOG,"w").close()
log("=== inventory start UA sky-gaia4spec/1.0 endpoint "+TAP+" ===")
CAND=["gaiadr4.gaia_source","gaiadr4.galaxy_candidates","gaiadr4.qso_candidates",
 "gaiadr4.grav_lens_redshift","gaiadr4.gum_galaxy","gaiadr4.gum_qso",
 "gaiadr4.ap_class","gaiadr4.vari_agn","gaiadr4.galaxy_morphology_input_list",
 "gaiadr4.qso_morphology_input_list","gaiadr4.astrophysical_parameters"]
df,st=tap("tap_schema_tables","SELECT table_name,schema_name,table_type,description FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
listed=set()
if df is not None:
    listed=set(str(x) for x in df.table_name.values)
    spec=[t for t in sorted(listed) if any(k in t.lower() for k in ("galaxy","qso","gum_","ap_class","vari_agn","grav_lens","astrophysical"))]
    log("SPEC-RELATED gaiadr4 tables listed: %s"%spec)
else:
    log("TAP_SCHEMA.tables FAILED -> all spec tables NOT CHECKED (controls still attempted on frozen names)")
for t in CAND:
    short="cols_"+t.replace(".","_")
    present = (t in listed) if df is not None else None
    log("CANDIDATE %s listed=%s"%(t,present))
    tap(short,"SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name")
# C1 gaia_source cone 3C273 (187.277,+2.052) 0.1deg
c1,st=tap("control_C1_3c273_gaia_source","SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag,pmra,pmdec,parallax FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",187.277,2.052,0.1))")
c1pass = c1 is not None and len(c1)>0
log("CONTROL C1 gaia_source 3C273 cone: %s n=%s"%(("PASS" if c1pass else "FAIL"), (0 if c1 is None else len(c1))))
# C4 round-trip on first C1 row
if c1pass:
    r0=c1.iloc[0]
    c4,st=tap("control_C4_roundtrip","SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",%r,%r,%r)) AND source_id=%d"%(float(r0.ra),float(r0.dec),2/3600,int(r0.source_id)))
    ok = c4 is not None and len(c4)>0 and int(c4.iloc[0].source_id)==int(r0.source_id)
    log("CONTROL C4 2arcsec roundtrip on %s: %s n=%s"%(r0.source_id,("PASS" if ok else "FAIL"),(0 if c4 is None else len(c4))))
else:
    log("CONTROL C4 SKIPPED (C1 no row)")
# C2 qso_candidates join cone 3C273 0.1deg
c2,st=tap("control_C2_3c273_qso","SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,q.redshift_qsoc,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",187.277,2.052,0.1))")
log("CONTROL C2 qso_candidates 3C273 cone: %s n=%s"%((("PASS" if (c2 is not None and len(c2)>0) else "FAIL/NOT-CHECKED")),(0 if c2 is None else len(c2))))
# C3 galaxy_candidates join cone M31 1.0deg
c3,st=tap("control_C3_m31_galaxy","SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,gc.redshift_ugc,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",10.684,41.269,1.0))")
log("CONTROL C3 galaxy_candidates M31 cone: %s n=%s"%((("PASS" if (c3 is not None and len(c3)>0) else "FAIL/NOT-CHECKED")),(0 if c3 is None else len(c3))))
log("INVENTORY DONE")
