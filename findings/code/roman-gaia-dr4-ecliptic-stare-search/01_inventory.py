import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io
import requests, pandas as pd
EP="https://gea.esac.esa.int/tap-server/tap/sync"
UA={"User-Agent":"sky-gaiadr4ecliptic/1.0"}
OUT="work/muse_gaiadr4ecliptic/gaia"; os.makedirs(OUT,exist_ok=True)
log=open("work/muse_gaiadr4ecliptic/tap_query_log.txt","a")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()
def query(adql,label,timeout=180,tries=3):
    last=None
    for a in range(1,tries+1):
        try:
            r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
            logmsg(f"{label} attempt{a}: HTTP {r.status_code} len {len(r.text)}")
            if r.status_code==200 and len(r.text.strip())>0 and "QUERY_STATUS" not in r.text[:300]:
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:200]!r}"
        except Exception as e:
            last=f"FAIL {e!r}"
        logmsg(f"{label}: {last}")
        if a<tries: time.sleep(10 if a==1 else 30)
    logmsg(f"{label}: FAILED :: {last}"); return None
def save(txt,name):
    if txt is None: return None
    open(f"{OUT}/{name}","w").write(txt)
    try:
        df=pd.read_csv(io.StringIO(txt)); logmsg(f"saved {name}: {len(df)} rows cols={list(df.columns)[:12]}")
        return df
    except Exception as e:
        logmsg(f"saved {name} parse failed {e!r}"); return None
logmsg("=== inventory start (rerun, quote fix) ===")
tables=["gaiadr4.gaia_source","gaiadr3.gaia_source","gaiadr4.vari_summary","gaiadr4.vari_classifier_result",
"gaiadr4.vari_rrlyrae","gaiadr4.vari_cepheid","gaiadr4.vari_eclipsing_binary","gaiadr4.vari_long_period_variable",
"gaiadr4.vari_short_timescale","gaiadr4.vari_rotation_modulation","gaiadr4.vari_flaring_star","gaiadr4.vari_yso","gaiadr4.vari_agn","gaiadr4.vari_pms_oscillator"]
for t in tables:
    txt=query(f"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name='{t}'",f"cols {t}")
    save(txt,"tap_schema_columns_"+t.replace(".","_")+".csv")
def cone_count(table,ra,dec,rad,label):
    q=f"SELECT TOP 5 source_id FROM {table} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra},{dec},{rad}))=1"
    txt=query(q,label)
    n=(len(txt.strip().splitlines())-1) if txt else 0
    logmsg(f"{label}: rows={n}")
    return txt,n
txt1,n1=cone_count("gaiadr4.gaia_source",101.287,-16.716,0.1,"C1 Sirius-field DR4 gaia_source")
ok1=n1>=1
if ok1:
    try:
        df=pd.read_csv(io.StringIO(txt1)); sid=int(df.source_id.iloc[0])
        txt=query(f"SELECT source_id, ra, dec FROM gaiadr4.gaia_source WHERE source_id={sid}","C1s coords")
        df2=pd.read_csv(io.StringIO(txt)); ra0,dec0=float(df2.ra.iloc[0]),float(df2.dec.iloc[0])
        txt2,n2=cone_count("gaiadr4.gaia_source",ra0,dec0,2/3600,"C2 2arcsec round-trip")
        logmsg(f"C2 pass={n2>=1} sid_present={str(sid) in (txt2 or chr(34))}")
    except Exception as e:
        logmsg(f"C2 failed local {e!r}")
q="SELECT TOP 5 vs.source_id FROM gaiadr4.vari_summary vs JOIN gaiadr4.gaia_source gs ON vs.source_id=gs.source_id WHERE CONTAINS(POINT('ICRS',gs.ra,gs.dec), CIRCLE('ICRS',46.196,40.956,0.05))=1"
txt=query(q,"C3 Algol-field vari_summary join"); n3=(len(txt.strip().splitlines())-1) if txt else 0
logmsg(f"C3 rows={n3} pass={n3>=1}")
q="SELECT TOP 5 source_id FROM gaiadr4.vari_summary WHERE source_id=1328057733933165056"
txt=query(q,"C4 M13 canary id vari_summary"); n4=(len(txt.strip().splitlines())-1) if txt else 0
logmsg(f"C4 rows={n4} pass={n4>=1}")
logmsg(f"CANARY SUMMARY C1={ok1} C3={n3>=1} C4={n4>=1}")
logmsg("=== inventory done ===")
