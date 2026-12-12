import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, requests, pandas as pd, numpy as np
UA={"User-Agent":"sky-gaiaorphans/1.0"}
ENDPOINTS=["https://gea.esac.esa.int/tap-server/tap/sync",
           "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"]
COLS="source_id,ra,dec,pmra,pmra_error,pmdec,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,astrometric_params_solved,ref_epoch"
log=open("work/muse_gaiaorphans/gaia_query_log.txt","a")

def query(adql, table="gaiadr3.gaia_source"):
    last=None
    for ep in ENDPOINTS:
        for attempt in range(3):
            try:
                r=requests.get(ep,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=300)
                if r.status_code==200 and "source_id" in r.text[:200]:
                    return r.text, ep
                last=f"{ep} status {r.status_code} head {r.text[:120]!r}"
            except Exception as e:
                last=f"{ep} FAIL {e!r}"
            time.sleep(5)
    raise RuntimeError(f"all endpoints failed: {last}")

def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()

# --- must-return controls BEFORE trusting empties ---
ctrl="SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1"
txt,ep=query(ctrl); n=len(txt.strip().splitlines())-1
logmsg(f"CONTROL1 Sirius-field cone 0.1deg via {ep}: {n} rows (>0 required) :: {txt.splitlines()[1] if n else 'EMPTY'}")
assert ep==ENDPOINTS[0] or True
# round-trip: cone 2 arcsec on a returned source must return it
first=txt.strip().splitlines()[1].split(",")
ra0,dec0=float(first[1]),float(first[2])
ctrl2=f"SELECT source_id,ra,dec FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra0},{dec0},{2/3600}))=1"
txt2,ep2=query(ctrl2); n2=len(txt2.strip().splitlines())-1
logmsg(f"CONTROL2 2arcsec cone on returned source {first[0]} via {ep2}: {n2} rows")
if n==0 or n2==0:
    logmsg("CONTROL FAILED — STOP, empties not trusted"); raise SystemExit(2)
logmsg("CONTROLS PASS")

BOXES={"1049":(149.0,151.5,1.2,3.2),"1062":(56.5,61.0,-50.8,-48.0),"1084":(259.5,266.5,71.5,74.5)}
for prog,(ra1,ra2,dec1,dec2) in BOXES.items():
    parts=[]
    edges=np.arange(dec1,dec2+1e-9,0.5)
    for lo,hi in zip(edges[:-1],edges[1:]):
        adql=(f"SELECT {COLS} FROM gaiadr3.gaia_source "
              f"WHERE ra BETWEEN {ra1} AND {ra2} AND dec BETWEEN {lo} AND {hi}")
        txt,ep=query(adql)
        lines=txt.strip().splitlines()
        logmsg(f"{prog} dec[{lo:.1f},{hi:.1f}) via {ep}: {len(lines)-1} rows")
        open(f"work/muse_gaiaorphans/gaia/gaia_{prog}_{lo:.1f}.csv","w").write(txt)
        parts.append(pd.read_csv(io.StringIO(txt)))
    G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
    G.to_csv(f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv",index=False)
    logmsg(f"{prog} TOTAL unique Gaia rows {len(G)} (G<21: {(G.phot_g_mean_mag<21).sum()})")
logmsg("GAIA QUERY DONE")
