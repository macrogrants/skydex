import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, requests, pandas as pd, numpy as np
TABLE="gaiadr4.gaia_source"
UA={"User-Agent":"sky-gaia4new/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
OUT="work/muse_gaia4new/gaia"; os.makedirs(OUT,exist_ok=True)
log=open("work/muse_gaia4new/dr4_query_log.txt","a")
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
# must-return control on DR4 table (repeat here so this script is self-contained)
ctrl=f"SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM {TABLE} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1"
txt=query(ctrl,"DR4-CONE CONTROL Sirius",timeout=120)
n=(len(txt.strip().splitlines())-1) if txt else 0
logmsg(f"DR4-CONE CONTROL rows: {n}")
if n<=0: logmsg("CONTROL FAILED — stop"); raise SystemExit(2)
logmsg("DR4-CONE CONTROL PASS")

# footprints: sample extents expanded 0.1 deg (computed from cached samples read-only)
for prog in ("1049","1062","1084"):
    S=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    ra1,ra2=S.ra.min()-0.1,S.ra.max()+0.1; dec1,dec2=S.dec.min()-0.1,S.dec.max()+0.1
    decm=0.5*(dec1+dec2); rasp=0.7/max(np.cos(np.radians(decm)),0.05)
    decs=np.arange(dec1-0.35,dec2+0.351,0.7)
    ras=np.arange(ra1-rasp/2,ra2+rasp*0.51,rasp)
    # ensure coverage: also add exact corners grid alignment is fine given overlap 0.5 vs halfdiag 0.495
    parts=[]; nfail=0
    logmsg(f"{prog} footprint ra[{ra1:.3f},{ra2:.3f}] dec[{dec1:.3f},{dec2:.3f}] raspacing={rasp:.3f} cones={len(ras)*len(decs)} (ra centres {len(ras)} x dec centres {len(decs)})")
    for dc in decs:
        for rc in ras:
            adql=f"SELECT {COLS} FROM {TABLE} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{rc:.5f},{dc:.5f},0.5))=1"
            txt=query(adql,f"{prog} cone ra{rc:.3f} dec{dc:.3f}")
            if txt is None: nfail+=1; continue
            df=pd.read_csv(io.StringIO(txt))
            logmsg(f"{prog} cone ra{rc:.3f} dec{dc:.3f}: {len(df)} rows")
            parts.append(df)
    if parts:
        G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
        G.to_csv(f"{OUT}/gaia4_{prog}.csv",index=False)
        logmsg(f"{prog} TOTAL unique DR4 rows {len(G)} failed_cones={nfail} ra[{G.ra.min():.4f},{G.ra.max():.4f}] dec[{G.dec.min():.4f},{G.dec.max():.4f}] ref_epoch median={G.ref_epoch.median() if 'ref_epoch' in G else 'NA'} unique_ref_epochs={sorted(G.ref_epoch.dropna().unique())[:10]}")
    else:
        logmsg(f"{prog} NO CONES SUCCEEDED")
logmsg("DR4 CONE QUERY DONE")
