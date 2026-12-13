import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh Gaia DR3+DR4 TAP cone queries for the LMC (1006/1018) footprint.
# Canary-checked on each table (Sirius-field cone + 2arcsec round-trip is in
# gaia4new controls; here: Sirius cone on DR3 and DR4 again so this run is
# self-contained, sequential, generic UA, <=1 concurrent).
import io, time, datetime
import numpy as np, pandas as pd, requests
EP="https://gea.esac.esa.int/tap-server/tap/sync"
UA={"User-Agent":"sky-romanredorphan/1.0"}
COLS="source_id,ra,dec,pmra,pmra_error,pmdec,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ref_epoch"
os.makedirs("work/muse_romanredorphan/gaia",exist_ok=True)
log=open("work/muse_romanredorphan/gaia_lmc_query_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); log.write(s+"\n"); log.flush()
def query(adql,timeout=300):
    last=""
    for a in range(3):
        try:
            r=requests.post(EP,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","MAXREC":"500000","QUERY":adql},headers=UA,timeout=timeout)
            if r.status_code==200 and "source_id" in r.text[:300]:
                return r.text
            last=f"HTTP {r.status_code} head={r.text[:200]!r}"
        except Exception as e:
            last=f"{type(e).__name__}: {e}"
        lm(f" retry{a+1} fail {last}"); time.sleep(5)
    raise RuntimeError(last)
def cone(table,ra,dec,rad_deg,cols=COLS):
    return (f"SELECT {cols} FROM {table} WHERE CONTAINS(POINT('ICRS',ra,dec), "
            f"CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_deg:.6f}))=1")

for table,tag in [("gaiadr3.gaia_source","DR3"),("gaiadr4.gaia_source","DR4")]:
    txt=query(cone(table,101.287,-16.716,0.1,"TOP 5 source_id,ra,dec,phot_g_mean_mag"))
    n=len(txt.strip().splitlines())-1
    lm(f"{tag} CONTROL Sirius cone 0.1deg rows={n} (must be >0)")
    assert n>0, f"{tag} control failed"
    first=txt.strip().splitlines()[1].split(",")
    txt2=query(cone(table,float(first[1]),float(first[2]),2/3600,"source_id,ra,dec"))
    n2=len(txt2.strip().splitlines())-1
    lm(f"{tag} CONTROL2 2arcsec round-trip source={first[0]} rows={n2}")
    assert n2>=1
lm("CONTROLS PASS DR3+DR4")

S=pd.read_parquet("work/muse_romanredorphan/parent_LMC.parquet",columns=["ra","dec"])
ra1,ra2=float(S.ra.min())-0.12,float(S.ra.max())+0.12
dec1,dec2=float(S.dec.min())-0.12,float(S.dec.max())+0.12
lm(f"LMC footprint expanded ra[{ra1:.3f},{ra2:.3f}] dec[{dec1:.3f},{dec2:.3f}] parent_n={len(S)}")
dec_med=float(S.dec.median())
ras=np.arange(ra1,ra2+1e-9,0.20/np.cos(np.radians(dec_med)))
decs=np.arange(dec1,dec2+1e-9,0.20)
for table,tag in [("gaiadr3.gaia_source","DR3"),("gaiadr4.gaia_source","DR4")]:
    parts=[]
    for i,r0 in enumerate(ras):
        for j,d0 in enumerate(decs):
            txt=query(cone(table,float(r0),float(d0),0.15))
            df=pd.read_csv(io.StringIO(txt))
            lm(f"{tag} tile ra={r0:.3f} dec={d0:.3f} r=0.15 rows={len(df)}")
            assert len(df)<490000, f"TAP row cap suspected at tile {r0:.3f},{d0:.3f}: {len(df)} rows"
            parts.append(df); time.sleep(0.5)
    G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
    # keep only rows inside expanded box (tiles overlap outside)
    G=G[(G.ra>=ra1)&(G.ra<=ra2)&(G.dec>=dec1)&(G.dec<=dec2)]
    G.to_csv(f"work/muse_romanredorphan/gaia/gaia_{tag}_LMC.csv",index=False)
    lm(f"{tag} LMC TOTAL unique in-box rows={len(G)} G<21={int((G.phot_g_mean_mag<21).sum())}")
lm("LMC GAIA QUERY DONE")
