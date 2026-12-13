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
            if r.status_code==200 and len(r.text.strip())>0 and "QUERY_STATUS" not in r.text[:200]:
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:300]!r}"
        except Exception as e:
            last=f"FAIL {e!r}"; logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(5)
    logmsg(f"{label}: ALL FAILED :: {last}")
    return None
def save(txt,name):
    if txt is None: return None
    open(f"{OUT}/{name}","w").write(txt)
    try:
        df=pd.read_csv(io.StringIO(txt)); logmsg(f"saved {name}: {len(df)} rows")
        return df
    except Exception as e:
        logmsg(f"saved {name} parse fail {e!r} head={txt[:200]!r}"); return None

logmsg("=== muse_gaia4pm control refinement (Amendment A1) ===")
tests=[
 ("gaiadr4.gaia_source",269.454,4.734,"Barnard","phot_g_mean_mag"),
 ("gaiadr4.bright_source_astrometry",269.454,4.734,"Barnard","matched_source_id"),
 ("gaiadr4.all_source_astrometry",269.454,4.734,"Barnard","raw_g_mean_mag"),
 ("gaiadr4.gaia_source",217.427,-62.680,"Proxima","phot_g_mean_mag"),
 ("gaiadr4.all_source_astrometry",217.427,-62.680,"Proxima","raw_g_mean_mag"),
]
for t,ra,dec,name,magcol in tests:
    adql=(f"SELECT TOP 50 source_id,ra,dec,pmra,pmdec,parallax,ref_epoch,{magcol} FROM {t} "
          f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.02))=1")
    txt=query(adql,f"CONTROL {name} r0.02deg on {t}")
    df=save(txt,f"control_{name}_{t.replace('.','_')}.csv")
    if df is None or len(df)==0:
        logmsg(f"CONTROL_RESULT {name} on {t}: FAIL (no rows)"); continue
    pm=(df.pmra**2+df.pmdec**2)**0.5
    logmsg(f"CONTROL {name} on {t}: {len(df)} rows maxPMtot={pm.max():.1f} n>1000={int((pm>1000).sum())}")
    if (pm>1000).any():
        b=df.loc[pm.idxmax()]
        logmsg(f"  maxPM row source_id={b.source_id} ra={b.ra} dec={b.dec} pmra={b.pmra} pmdec={b.pmdec} plx={b.get('parallax')} ref={b.get('ref_epoch')} mag={b.get(magcol)}")
        logmsg(f"CONTROL_RESULT {name} on {t}: PASS (high-PM row verified)")
        # roundtrip
        adql2=f"SELECT source_id,ra,dec,pmra,pmdec FROM {t} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(b.ra)},{float(b.dec)},{2/3600}))=1"
        txt2=query(adql2,f"CONTROL2 roundtrip {name} {t}")
        df2=save(txt2,f"control2_{name}_{t.replace('.','_')}.csv")
        logmsg(f"CONTROL2 {name} on {t}: rows={len(df2) if df2 is not None else 'FAILED'} -> {'PASS' if df2 is not None and len(df2)>0 else 'FAIL'}")
    else:
        logmsg(f"CONTROL_RESULT {name} on {t}: FAIL (rows but no PMtot>1000)")
logmsg("CONTROLS DONE")
