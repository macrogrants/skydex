import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, sys
import requests, pandas as pd, numpy as np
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
            if r.status_code==200 and len(r.text.strip())>0 and "QUERY_STATUS" not in r.text[:300]:
                logmsg(f"{label} attempt{a}: HTTP 200 len {len(r.text)}")
                return r.text
            last=f"HTTP {r.status_code} head {r.text[:200]!r}"
        except Exception as e:
            last=f"FAIL {e!r}"
        logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(10 if a==1 else 30)
    logmsg(f"{label}: FAILED :: {last}"); return None
COLS="source_id,ra,dec,ref_epoch,pmra,pmra_error,pmdec,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,ra_error,dec_error,astrometric_excess_noise,visibility_periods_used"
fp=pd.read_csv("work/muse_gaiadr4ecliptic/footprint_audit.csv")
only=sys.argv[1] if len(sys.argv)>1 else None
for _,row in fp.iterrows():
    field=row.field
    if only and only not in field: continue
    ra1,ra2=row.ra_min-0.1,row.ra_max+0.1; dec1,dec2=row.dec_min-0.1,row.dec_max+0.1
    decm=0.5*(dec1+dec2); rasp=0.7/max(np.cos(np.radians(decm)),0.2)
    decs=np.arange(dec1-0.35,dec2+0.351,0.7)
    ras=np.arange(ra1-rasp/2,ra2+rasp*0.51,rasp)
    tiles=[(rc,dc) for dc in decs for rc in ras]
    logmsg(f"{field} box ra[{ra1:.3f},{ra2:.3f}] dec[{dec1:.3f},{dec2:.3f}] tiles={len(tiles)}")
    for table,short in [("gaiadr4.gaia_source","dr4"),("gaiadr3.gaia_source","dr3")]:
        parts=[]; nfail=0; ncache=0
        for i,(rc,dc) in enumerate(tiles):
            cache=f"{OUT}/{short}_{field}_tile{i:02d}.csv"
            if os.path.exists(cache):
                try:
                    d=pd.read_csv(cache); parts.append(d); ncache+=1; continue
                except Exception: pass
            adql=f"SELECT {COLS} FROM {table} WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{rc:.5f},{dc:.5f},0.5))=1"
            txt=query(adql,f"{field} {short} tile{i} ra{rc:.3f} dec{dc:.3f}")
            if txt is None: nfail+=1; continue
            open(cache,"w").write(txt)
            try: d=pd.read_csv(io.StringIO(txt))
            except Exception as e: logmsg(f"parse fail {cache} {e!r}"); nfail+=1; continue
            parts.append(d); logmsg(f"{field} {short} tile{i}: {len(d)} rows")
        if parts:
            G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
            G=G[(G.ra>=ra1)&(G.ra<=ra2)&(G.dec>=dec1)&(G.dec<=dec2)]
            out=f"{OUT}/{short}_{field}.csv"; G.to_csv(out,index=False)
            logmsg(f"{field} {short} TOTAL unique-in-box {len(G)} failed_tiles={nfail} cached={ncache} -> {out}")
        else:
            logmsg(f"{field} {short} NO TILES OK failed={nfail}")
logmsg("CONES DONE")
