import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, sys, requests, pandas as pd, numpy as np
TABLE="gaiadr4.gaia_source"
UA={"User-Agent":"sky-gaia4pm/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
OUT="work/muse_gaia4pm/gaia"; os.makedirs(OUT,exist_ok=True)
log=open("work/muse_gaia4pm/dr4_query_log.txt","a")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()
def query(adql,label,timeout=300,tries=4):
    last=None
    for a in range(1,tries+1):
        try:
            r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
            logmsg(f"{label} attempt{a}: HTTP {r.status_code} len {len(r.text)}")
            if r.status_code==200 and len(r.text.strip())>0 and "QUERY_STATUS" not in r.text[:200] and "source_id" in r.text[:500]:
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:200]!r}"
        except Exception as e:
            last=f"FAIL {e!r}"; logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(8)
    logmsg(f"{label}: FAILED :: {last}"); return None

desired=["source_id","ra","dec","pmra","pmra_error","pmdec","pmdec_error","parallax","parallax_error",
         "phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","ruwe","astrometric_params_solved",
         "astrometric_params","ref_epoch","ra_error","dec_error"]
colfile=f"{OUT}/tap_schema_columns_"+TABLE.replace(".","_")+".csv"
avail=set(pd.read_csv(colfile).column_name.astype(str)) if os.path.exists(colfile) else set(desired)
cols=[c for c in desired if c in avail]
logmsg(f"table {TABLE} columns used: {cols}; missing desired: {[c for c in desired if c not in avail]}")
COLS=",".join(cols)
BOXES={"1049":(149.0,151.5,1.2,3.2),"1062":(56.5,61.0,-50.8,-48.0),"1084":(259.5,267.5,71.5,74.5)}
for prog,(ra1,ra2,dec1,dec2) in BOXES.items():
    parts=[]
    edges=np.arange(dec1,dec2+1e-9,0.5)
    for lo,hi in zip(edges[:-1],edges[1:]):
        adql=f"SELECT {COLS} FROM {TABLE} WHERE ra BETWEEN {ra1} AND {ra2} AND dec BETWEEN {lo} AND {hi}"
        txt=query(adql,f"{prog} dec[{lo:.1f},{hi:.1f})")
        if txt is None:
            logmsg(f"{prog} dec[{lo:.1f},{hi:.1f}): FAILED strip missing"); continue
        n=len(txt.strip().splitlines())-1
        logmsg(f"{prog} dec[{lo:.1f},{hi:.1f}): {n} rows")
        open(f"{OUT}/gaia4_{prog}_{lo:.1f}.csv","w").write(txt)
        parts.append(pd.read_csv(io.StringIO(txt)))
    if parts:
        G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
        G.to_csv(f"{OUT}/gaia4_{prog}.csv",index=False)
        logmsg(f"{prog} TOTAL unique DR4 rows {len(G)} ref_epoch median={G.ref_epoch.median() if 'ref_epoch' in G else 'NA'} nunique_ref={G.ref_epoch.nunique() if 'ref_epoch' in G else 'NA'}")
    else:
        logmsg(f"{prog} NO STRIPS SUCCEEDED")
logmsg("DR4 QUERY DONE")
