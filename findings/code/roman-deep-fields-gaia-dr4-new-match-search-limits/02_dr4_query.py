import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, sys, requests, pandas as pd, numpy as np, glob
# Usage: 02_dr4_query.py <dr4_table>   (table name from 01 inventory; no table -> do not run)
TABLE=sys.argv[1] if len(sys.argv)>1 else "gaiadr4.gaia_source"
UA={"User-Agent":"sky-gaia4new/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
OUT="work/muse_gaia4new/gaia"; os.makedirs(OUT,exist_ok=True)
log=open("work/muse_gaia4new/dr4_query_log.txt","a")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()
def query(adql,label,timeout=300,tries=3):
    last=None
    for a in range(1,tries+1):
        try:
            r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
            logmsg(f"{label} attempt{a}: HTTP {r.status_code} len {len(r.text)}")
            if r.status_code==200 and len(r.text.strip())>0 and "source_id" in r.text[:500]:
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:300]!r}"
        except Exception as e:
            last=f"FAIL {e!r}"; logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(5)
    logmsg(f"{label}: FAILED :: {last}"); return None

# Column list: intersect desired with actual TAP_SCHEMA columns cached by 01 if present
desired=["source_id","ra","dec","pmra","pmra_error","pmdec","pmdec_error","parallax","parallax_error",
         "phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","ruwe","astrometric_params_solved","ref_epoch"]
colfile=f"{OUT}/tap_schema_columns_"+TABLE.replace(".","_")+".csv"
cols=desired
if os.path.exists(colfile):
    cd=pd.read_csv(colfile)
    avail=set(cd.column_name.astype(str))
    cols=[c for c in desired if c in avail]
    logmsg(f"columns for {TABLE}: {cols} (of desired {desired})")
    missing=[c for c in desired if c not in avail]
    if missing: logmsg(f"WARNING missing desired columns (recorded): {missing}")
COLS=",".join(cols)
# must-return control on the DR4 table itself before boxes
ctrl=f"SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM {TABLE} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1"
txt=query(ctrl,"DR4 CONTROL Sirius cone",timeout=120)
n=(len(txt.strip().splitlines())-1) if txt else 0
logmsg(f"DR4 CONTROL rows: {n}")
if n<=0:
    logmsg("DR4 CONTROL FAILED — boxes not queried, DR4 branch stopped"); sys.exit(2)
logmsg("DR4 CONTROL PASS")
BOXES={"1049":(149.0,151.5,1.2,3.2),"1062":(56.5,61.0,-50.8,-48.0),"1084":(259.5,267.5,71.5,74.5)}
for prog,(ra1,ra2,dec1,dec2) in BOXES.items():
    parts=[]
    edges=np.arange(dec1,dec2+1e-9,0.5)
    for lo,hi in zip(edges[:-1],edges[1:]):
        adql=(f"SELECT {COLS} FROM {TABLE} WHERE ra BETWEEN {ra1} AND {ra2} AND dec BETWEEN {lo} AND {hi}")
        txt=query(adql,f"{prog} dec[{lo:.1f},{hi:.1f})")
        if txt is None: logmsg(f"{prog} dec[{lo:.1f},{hi:.1f}): FAILED (recorded, strip missing)"); continue
        lines=txt.strip().splitlines()
        logmsg(f"{prog} dec[{lo:.1f},{hi:.1f}): {len(lines)-1} rows")
        open(f"{OUT}/gaia4_{prog}_{lo:.1f}.csv","w").write(txt)
        parts.append(pd.read_csv(io.StringIO(txt)))
    if parts:
        G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
        G.to_csv(f"{OUT}/gaia4_{prog}.csv",index=False)
        logmsg(f"{prog} TOTAL unique DR4 rows {len(G)}")
    else:
        logmsg(f"{prog} NO STRIPS SUCCEEDED")
logmsg("DR4 QUERY DONE")
