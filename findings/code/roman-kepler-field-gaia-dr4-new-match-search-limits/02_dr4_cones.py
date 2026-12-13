import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, requests, pandas as pd, numpy as np
TABLE="gaiadr4.gaia_source"
UA={"User-Agent":"sky-kepgaia4new/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
OUT="work/muse_kepgaia4new/gaia"; os.makedirs(OUT,exist_ok=True)
log=open("work/muse_kepgaia4new/dr4_query_log.txt","a")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()
def query(adql,label,timeout=180,tries=3):
    last=None
    for a in range(1,tries+1):
        try:
            r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
            if r.status_code==200 and "source_id" in r.text[:500]:
                logmsg(f"{label} attempt{a}: HTTP 200 len {len(r.text)}")
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:200]!r}"; logmsg(f"{label} attempt{a}: {last}")
        except Exception as e:
            last=f"FAIL {e!r}"; logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(5)
    logmsg(f"{label}: FAILED :: {last}"); return None

COLS="source_id,ra,dec,pmra,pmra_error,pmdec,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,ref_epoch"
# must-return canary on DR4 table FIRST (frozen)
ctrl=f"SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM {TABLE} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1"
txt=query(ctrl,"DR4-CONE CONTROL Sirius",timeout=120)
n=(len(txt.strip().splitlines())-1) if txt else 0
logmsg(f"DR4-CONE CONTROL rows: {n}")
if n<=0: logmsg("CONTROL FAILED — stop, DR4 NOT CHECKED"); raise SystemExit(2)
logmsg("DR4-CONE CONTROL PASS")
# 2-arcsec round-trip on first returned row
cdf=pd.read_csv(io.StringIO(txt)); r0=cdf.iloc[0]
ctrl2=f"SELECT source_id FROM {TABLE} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{r0.ra},{r0.dec},0.0005556))=1"
txt2=query(ctrl2,"DR4-CONE CONTROL roundtrip",timeout=120)
ok2 = txt2 is not None and str(int(r0.source_id)) in txt2
logmsg(f"DR4 roundtrip contains source {int(r0.source_id)}: {ok2}")

cones=pd.read_csv("work/pm/kepler1087/cones.csv")
nfail=0; parts=[]
for i,r in cones.iterrows():
    fn=f"{OUT}/cone_{int(r.cone):03d}.csv"
    if os.path.exists(fn):
        df=pd.read_csv(fn); logmsg(f"cone {int(r.cone)} cached {len(df)} rows"); parts.append(df); continue
    adql=f"SELECT {COLS} FROM {TABLE} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{r.ra:.5f},{r.dec:.5f},0.5))=1"
    txt=query(adql,f"cone {int(r.cone)} ra{r.ra:.3f} dec{r.dec:.3f}")
    if txt is None:
        nfail+=1; logmsg(f"cone {int(r.cone)}: NOT CHECKED (failed after retries)"); continue
    df=pd.read_csv(io.StringIO(txt)); df.to_csv(fn,index=False)
    logmsg(f"cone {int(r.cone)}: {len(df)} rows"); parts.append(df)
if parts:
    G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
    G.to_csv(f"{OUT}/gaia4_1087.csv",index=False)
    logmsg(f"TOTAL unique DR4 rows {len(G)} failed_cones={nfail}/314 ra[{G.ra.min():.4f},{G.ra.max():.4f}] dec[{G.dec.min():.4f},{G.dec.max():.4f}] ref_epoch unique={sorted(G.ref_epoch.dropna().unique())[:10]}")
else:
    logmsg("NO CONES SUCCEEDED")
logmsg("DR4 CONE QUERY DONE")
