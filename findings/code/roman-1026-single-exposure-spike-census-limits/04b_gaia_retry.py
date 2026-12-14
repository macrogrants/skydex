import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Redo ALL Gaia DR3/DR4 cones via GET TAP with source_id as string (04_cones.py POST run:
# ESA connection resets left 5 passers unchecked in both releases, and source_id was parsed as
# float64, losing digits). SIMBAD verdicts from 04_cones.py are kept (all checked there).
# Disposition recomputed: KNOWN / UNKNOWN (checked, no identity hit) / NOT_CHECKED.
import io, time, datetime
import numpy as np, pandas as pd, requests
OUT="work/muse_1026flare"
HDR={"User-Agent":"muse1026flare/1.0 public-data read-only TAP"}
LOG=open(f"{OUT}/cones_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); LOG.write(s+"\n"); LOG.flush()
def sep_as(ra1,dec1,ra2,dec2):
    ra1,dec1,ra2,dec2=[float(np.radians(x)) for x in (ra1,dec1,ra2,dec2)]
    c=np.sin(dec1)*np.sin(dec2)+np.cos(dec1)*np.cos(dec2)*np.cos(ra1-ra2)
    return float(np.degrees(np.arccos(np.clip(c,-1,1)))*3600)
ROMAN_YEAR=2000.0+(61336.17006-51544.0)/365.25
def propagate(ra,dec,pmra,pmdec,ref):
    if not np.isfinite(pmra) or not np.isfinite(pmdec): return ra,dec
    ref=2016.0 if not np.isfinite(ref) else ref
    dt=ROMAN_YEAR-ref
    return ra+(pmra*dt/3.6e6)/np.cos(np.radians(dec)), dec+(pmdec*dt/3.6e6)
GAIA="https://gea.esac.esa.int/tap-server/tap/sync"
GCOLS="source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ref_epoch"
def gaia_get(rel,ra,dec,radius_deg=0.001389,tries=5):
    adql=f"SELECT TOP 10 {GCOLS} FROM {rel}.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{radius_deg}))"
    for a in range(tries):
        try:
            r=requests.get(GAIA,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=HDR,timeout=180)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                lm(f"{rel} att{a+1} HTTP {r.status_code}"); time.sleep(10); continue
            return pd.read_csv(io.StringIO(r.text),dtype={"source_id":str}) if r.text.strip() else pd.DataFrame()
        except Exception as e:
            lm(f"{rel} att{a+1} FAIL {type(e).__name__}: {str(e)[:100]}"); time.sleep(10)
    return None
can={rel:gaia_get(rel,282.25,38.333,radius_deg=0.1) for rel in ("gaiadr3","gaiadr4")}
for rel,d in can.items(): lm(f"RETRY CANARY {rel} n={0 if d is None else len(d)}")
D=pd.read_csv(f"{OUT}/results/cone_disposition.csv",dtype=str)
for c in ("gaiadr3_id","gaiadr4_id","gaiadr3_verdict","gaiadr4_verdict","simbad_verdict","disposition"):
    if c in D: D[c]=D[c].astype(object)
for c in D.columns:
    if c not in ("gaiadr3_id","gaiadr4_id","gaiadr3_verdict","gaiadr4_verdict","simbad_verdict","disposition"):
        D[c]=pd.to_numeric(D[c],errors="coerce")
for i,r in D.iterrows():
    rid=int(float(r.rid)); ra=float(r.ra); dec=float(r.dec); known=False; checked=False
    for rel in ("gaiadr3","gaiadr4"):
        vcol=f"{rel}_verdict"
        if can[rel] is None or len(can[rel])==0:
            D.loc[i,vcol]="NOT_CHECKED (canary failed)"; continue
        d=gaia_get(rel,ra,dec)
        if d is None:
            D.loc[i,vcol]="NOT_CHECKED (query failed)"; continue
        checked=True
        if len(d)==0:
            D.loc[i,vcol]="pass (no Gaia<5as)"; D.loc[i,f"{rel}_dprop"]=np.inf; D.loc[i,f"{rel}_id"]=""; continue
        seps=[]
        for _,g in d.iterrows():
            pra,pdec=propagate(float(g.ra),float(g.dec),float(g.pmra) if pd.notna(g.pmra) else np.nan,
                                float(g.pmdec) if pd.notna(g.pmdec) else np.nan,float(g.ref_epoch) if pd.notna(g.ref_epoch) else np.nan)
            seps.append((sep_as(ra,dec,pra,pdec),str(g.source_id),float(g.phot_g_mean_mag) if pd.notna(g.phot_g_mean_mag) else np.nan))
        seps.sort()
        D.loc[i,f"{rel}_dprop"]=seps[0][0]; D.loc[i,f"{rel}_id"]=seps[0][1]; D.loc[i,f"{rel}_g"]=seps[0][2]
        D.loc[i,vcol]=(f"HIT<2as id={seps[0][1]} G={seps[0][2]:.2f} sep={seps[0][0]:.2f}as" if seps[0][0]<2
                       else f"neighbour>=2as sep={seps[0][0]:.2f}as")
        if seps[0][0]<2: known=True
        lm(f"rid{rid} {rel} {D.loc[i,vcol]}")
    sim_ok = pd.notna(r.get("simbad_verdict")) and "NOT_CHECKED" not in str(r.get("simbad_verdict"))
    sim_hit = sim_ok and str(r.get("simbad_verdict","")).startswith("HIT<2as")
    disp="KNOWN" if (known or sim_hit) else ("UNKNOWN" if (checked and sim_ok) else "NOT_CHECKED")
    D.loc[i,"disposition"]=disp
    lm(f"rid{rid} disposition={disp}")
    time.sleep(1)
D.to_csv(f"{OUT}/results/cone_disposition.csv",index=False)
print(D[["rid","gaiadr3_verdict","gaiadr4_verdict","simbad_verdict","disposition"]].to_string(index=False),flush=True)
print("04b DONE", pd.Series(D.disposition).value_counts().to_dict(),flush=True)
