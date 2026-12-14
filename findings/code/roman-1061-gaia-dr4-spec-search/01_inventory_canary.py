import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, time, datetime, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import pandas as pd
from taplib import tapdf, MODE
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/"work/muse_gaiadr41061spec"; RAW=OUT/"raw"; RAW.mkdir(parents=True,exist_ok=True)
LOG=RAW/"inventory_log.txt"; open(LOG,"w").close()
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
Q=chr(39)
def tap(name,adql,tries=3):
    (RAW/(name+".adql.txt")).write_text(adql+"\n")
    df=tapdf(adql,tries=tries)
    if df is None:
        log(f"{name} FAILED :: NOT CHECKED"); return None
    df.to_csv(RAW/(name+".csv"),index=False)
    log(f"{name} OK n={len(df)} cols={','.join(map(str,df.columns[:30]))} endpoint={MODE[0]}")
    return df
CAND=["gaiadr4.gaia_source","gaiadr4.galaxy_candidates","gaiadr4.qso_candidates",
 "gaiadr4.grav_lens_redshift","gaiadr4.gum_galaxy","gaiadr4.gum_qso","gaiadr4.ap_class"]
def canary_round(rnd):
    log(f"=== canary round {rnd} start UA sky-gaiadr41061spec/1.0 ===")
    df=tap(f"tap_schema_tables_r{rnd}","SELECT table_name,schema_name,table_type,description FROM TAP_SCHEMA.tables WHERE schema_name="+Q+"gaiadr4"+Q+" ORDER BY table_name")
    listed=set()
    if df is not None:
        listed=set(str(x) for x in df.table_name.values)
        spec=[t for t in sorted(listed) if any(k in t.lower() for k in ("galaxy","qso","gum_","ap_class","grav_lens"))]
        log("SPEC-RELATED listed: %s"%spec)
    else:
        log("TAP_SCHEMA.tables FAILED -> spec tables NOT CHECKED (controls still attempted on frozen names)")
    for t in CAND:
        log("CANDIDATE %s listed=%s"%(t,(t in listed) if df is not None else None))
        tap("cols_"+t.replace(".","_")+f"_r{rnd}","SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name",tries=2)
    c1=tap(f"control_C1_r{rnd}","SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag,pmra,pmdec,parallax FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",187.277,2.052,0.1))")
    c1pass=c1 is not None and len(c1)>0
    log(f"CONTROL C1 gaia_source 3C273: {'PASS' if c1pass else 'FAIL'} n={0 if c1 is None else len(c1)}")
    c4pass=False
    if c1pass:
        r0=c1.iloc[0]
        c4=tap(f"control_C4_r{rnd}",f"SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(r0.ra)!r},{float(r0.dec)!r},{2/3600!r})) AND source_id={int(r0.source_id)}")
        c4pass=c4 is not None and len(c4)>0 and int(c4.iloc[0].source_id)==int(r0.source_id)
        log(f"CONTROL C4 roundtrip {int(r0.source_id)}: {'PASS' if c4pass else 'FAIL'} n={0 if c4 is None else len(c4)}")
    else:
        log("CONTROL C4 SKIPPED (C1 no row)")
    c2=tap(f"control_C2_r{rnd}","SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,q.redshift_qsoc,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',187.277,2.052,0.1))")
    c2pass=c2 is not None and len(c2)>0
    log(f"CONTROL C2 qso 3C273: {'PASS' if c2pass else 'FAIL'} n={0 if c2 is None else len(c2)}")
    c3=tap(f"control_C3_r{rnd}","SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,gc.redshift_ugc,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',10.684,41.269,1.0))")
    c3pass=c3 is not None and len(c3)>0
    log(f"CONTROL C3 galaxy M31: {'PASS' if c3pass else 'FAIL'} n={0 if c3 is None else len(c3)}")
    c5=tap(f"control_C5_r{rnd}","SELECT TOP 20 source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',52.67917,-52.53056,0.1))")
    c5pass=c5 is not None and len(c5)>=20
    log(f"CONTROL C5 1061 TOP20: {'PASS' if c5pass else 'FAIL'} n={0 if c5 is None else len(c5)}")
    ok=bool(c1pass and c4pass and c2pass and c3pass and c5pass)
    verdict={"round":rnd,"C1":bool(c1pass),"C4":bool(c4pass),"C2":bool(c2pass),"C3":bool(c3pass),"C5":bool(c5pass),
             "endpoint":MODE[0],"PASS":ok,
             "schema_tables_ok":bool(df is not None)}
    return verdict
verdict=None
for rnd in (1,2,3):
    verdict=canary_round(rnd)
    (OUT/"canary_verdict.json").write_text(__import__("json").dumps(verdict,indent=1))
    if verdict["PASS"]:
        break
    if rnd<3:
        wait=[45,90][rnd-1]
        log(f"canary round {rnd} NOT PASS; spaced waiter sleeping {wait}s before next round")
        time.sleep(wait)
final="PASS" if verdict and verdict["PASS"] else "NOT_CHECKED"
(OUT/"canary_verdict.txt").write_text(final+"\n")
log(f"CANARY FINAL: {final} endpoint={MODE[0] if MODE[0] else 'none'} verdict={verdict}")
print("CANARY",final,flush=True)
