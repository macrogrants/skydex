import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import datetime, sys
sys.path.insert(0,"code/muse_gaiadr41007spec")
import taplib
RAW="work/muse_gaiadr41007spec/raw"; LOG=RAW+"/inventory_log.txt"; open(LOG,"w").close()
Q=chr(39)
def log(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); open(LOG,"a").write(s+"\n")
def save(name,q):
    open(RAW+f"/{name}.adql.txt","w").write(q+"\n")
    df=taplib.tapdf(q)
    if df is None: log(f"{name} FAILED -> NOT CHECKED"); return None
    df.to_csv(RAW+f"/{name}.csv",index=False); log(f"{name} OK n={len(df)} cols={','.join(map(str,df.columns[:20]))} mode={taplib.MODE[0]}"); return df
log("inventory start endpoint_mode=ESA-first/AIP-fallback-once")
CAND=["gaiadr4.gaia_source","gaiadr4.galaxy_candidates","gaiadr4.qso_candidates","gaiadr4.grav_lens_redshift","gaiadr4.gum_galaxy","gaiadr4.gum_qso","gaiadr4.ap_class","gaiadr4.vari_agn"]
df=save("tap_schema_tables","SELECT table_name,schema_name,table_type,description FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
listed=set(str(x) for x in df.table_name.values) if df is not None else set()
for t in CAND:
    log(f"CANDIDATE {t} listed={(t in listed) if df is not None else 'unknown'}")
    save("cols_"+t.replace(".","_"),"SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name")
c1=save("control_C1_3c273_gaia_source","SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag,pmra,pmdec,parallax,ref_epoch FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",187.277,2.052,0.1))")
c1pass=c1 is not None and len(c1)>0; log(f"CONTROL C1 {'PASS' if c1pass else 'FAIL'} n={0 if c1 is None else len(c1)}")
if c1pass:
    r0=c1.iloc[0]
    c4=save("control_C4_roundtrip","SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",%r,%r,%r)) AND source_id=%d"%(float(r0.ra),float(r0.dec),2/3600,int(r0.source_id)))
    ok=c4 is not None and len(c4)>0 and int(c4.iloc[0].source_id)==int(r0.source_id)
    log(f"CONTROL C4 {'PASS' if ok else 'FAIL'} n={0 if c4 is None else len(c4)}")
else: log("CONTROL C4 SKIPPED (C1 no row)")
c2=save("control_C2_3c273_qso","SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,q.redshift_qsoc,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",187.277,2.052,0.1))")
log(f"CONTROL C2 qso {'PASS' if (c2 is not None and len(c2)>0) else 'FAIL/NOT-CHECKED'} n={0 if c2 is None else len(c2)}")
c3=save("control_C3_m31_galaxy","SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,gc.redshift_ugc,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",10.684,41.269,1.0))")
log(f"CONTROL C3 galaxy {'PASS' if (c3 is not None and len(c3)>0) else 'FAIL/NOT-CHECKED'} n={0 if c3 is None else len(c3)}")
log(f"INVENTORY DONE mode={taplib.MODE[0]}")
