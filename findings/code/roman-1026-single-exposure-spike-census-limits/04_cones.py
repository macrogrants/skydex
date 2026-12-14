import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Gaia DR3/DR4 + SIMBAD dispositions for pixel PASS_PSF spike-tier sources only (RULES sec.5).
import io, time, datetime, json
import numpy as np, pandas as pd, requests
OUT="work/muse_1026flare"; os.makedirs(f"{OUT}/cones",exist_ok=True)
HDR={"User-Agent":"muse1026flare/1.0 public-data read-only TAP"}
Q=chr(39); LOG=open(f"{OUT}/cones_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); LOG.write(s+"\n"); LOG.flush()
def tap(name,adql,url,tries=3,timeout=180):
    open(f"{OUT}/cones/{name}.adql.txt","w").write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(url,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"HTTP {r.status_code} head={r.text[:120]!r}"; lm(f"{name} att{a+1} {last}"); time.sleep(4); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(f"{OUT}/cones/{name}.csv",index=False); lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last=f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(4)
    lm(f"{name} UNAVAILABLE :: {last}"); return None
def sep_as(ra1,dec1,ra2,dec2):
    ra1,dec1,ra2,dec2=[float(np.radians(x)) for x in (ra1,dec1,ra2,dec2)]
    c=np.sin(dec1)*np.sin(dec2)+np.cos(dec1)*np.cos(dec2)*np.cos(ra1-ra2)
    return float(np.degrees(np.arccos(np.clip(c,-1,1)))*3600)
ROMAN_YEAR=2000.0+(61336.17006-51544.0)/365.25
def propagate(ra,dec,pmra,pmdec,ref):
    if not np.isfinite(pmra) or not np.isfinite(pmdec): return ra,dec
    ref=2016.0 if not np.isfinite(ref) else ref
    dt=ROMAN_YEAR-ref
    return ra+(pmra*dt/3.6e6)/np.cos(np.radians(dec)), dec+(pmdec*dt/3.6e6)/1.0
GAIA="https://gea.esac.esa.int/tap-server/tap/sync"
GCOLS="source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ref_epoch"
gok={}
for rel in ("gaiadr3","gaiadr4"):
    d=tap(f"{rel}_canary",f"SELECT TOP 5 {GCOLS} FROM {rel}.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',282.25,38.333,0.1))",GAIA)
    gok[rel]=bool(d is not None and len(d)>0); lm(f"{rel.upper()} CANARY pass={gok[rel]}")
SIMS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
sim_url=None
for u in SIMS:
    d=tap("simbad_canary_"+u.split("/")[2].replace(".","_"),
          "SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1"%(Q,Q,Q,Q,52.725,-52.39,600/3600),u)
    if d is not None and len(d)>0: sim_url=u; break
lm(f"SIMBAD CANARY pass={sim_url is not None} url={sim_url}")
def sim_cone(name,ra,dec,rad_as,url):
    return tap(name,"SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1"%(Q,Q,Q,Q,ra,dec,rad_as/3600),url)
P=pd.read_csv(f"{OUT}/results/pixel_verdicts.csv")
V=pd.read_csv(f"{OUT}/results/visual_verdicts.csv")
vpass=set(V.loc[V.visual=="PASS","rid"].astype(int))
F=P[(P.tier=="SPIKE")&(P.verdict=="PASS_PSF")&(P.rid.isin(vpass))].copy()
lm(f"visual passers merged: {len(F)} (RULES A2)")
lm(f"passers to disposition: n={len(F)}")
rows=[]
for _,r in F.iterrows():
    rid=int(r.rid); ra=float(r.ra); dec=float(r.dec); rec=dict(rid=rid,ra=ra,dec=dec)
    known=False
    for rel in ("gaiadr3","gaiadr4"):
        key=f"{rel}_dprop"; rec[key]=np.nan; rec[f"{rel}_id"]=""; rec[f"{rel}_verdict"]="NOT_CHECKED"
        if not gok[rel]: lm(f"rid{rid} {rel} NOT QUERIED (canary failed)"); continue
        d=tap(f"{rel}_rid{rid}",f"SELECT TOP 10 {GCOLS} FROM {rel}.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},0.001389))",GAIA)
        if d is None: rec[f"{rel}_verdict"]="NOT_CHECKED (query failed)"; continue
        if len(d)==0: rec[f"{rel}_verdict"]="pass (no Gaia<5as)"; rec[key]=np.inf; continue
        seps=[]
        for _,g in d.iterrows():
            pra,pdec=propagate(float(g.ra),float(g.dec),float(g.pmra) if pd.notna(g.pmra) else np.nan,
                                float(g.pmdec) if pd.notna(g.pmdec) else np.nan,float(g.ref_epoch) if pd.notna(g.ref_epoch) else np.nan)
            seps.append((sep_as(ra,dec,pra,pdec),str(g.source_id),float(g.phot_g_mean_mag) if pd.notna(g.phot_g_mean_mag) else np.nan))
        seps.sort(); rec[key]=seps[0][0]; rec[f"{rel}_id"]=seps[0][1]; rec[f"{rel}_g"]=seps[0][2]
        rec[f"{rel}_verdict"]=f"HIT<2as id={seps[0][1]} G={seps[0][2]:.2f} sep={seps[0][0]:.2f}as" if seps[0][0]<2 else f"neighbour>=2as sep={seps[0][0]:.2f}as"
        if seps[0][0]<2: known=True
        lm(f"rid{rid} {rel} {rec[f'{rel}_verdict']}")
    rec["simbad_minsep"]=np.nan; rec["simbad_verdict"]="NOT_CHECKED"
    if sim_url:
        sdf=sim_cone(f"simbad_rid{rid}",ra,dec,30.0,sim_url)
        if sdf is None: rec["simbad_verdict"]="NOT_CHECKED (SIMBAD query failed)"
        elif len(sdf)==0: rec["simbad_verdict"]="pass (no SIMBAD<30as)"; rec["simbad_minsep"]=np.inf
        else:
            sdf=sdf.assign(sep=[sep_as(ra,dec,x,y) for x,y in zip(sdf.ra,sdf.dec)]).sort_values("sep")
            rec["simbad_minsep"]=float(sdf.sep.iloc[0])
            sid="; ".join(f"{m}({o},{s:.1f}as)" for m,o,s in zip(sdf.main_id,sdf.otype,sdf.sep))
            rec["simbad_verdict"]=("HIT<2as: "+sid) if rec["simbad_minsep"]<2 else ("neighbour>=2as: "+sid)
            if rec["simbad_minsep"]<2: known=True
    lm(f"rid{rid} SIMBAD {rec['simbad_verdict']}")
    rec["disposition"]="KNOWN" if known else "UNKNOWN"
    rows.append(rec); time.sleep(0.4)
pd.DataFrame(rows).to_csv(f"{OUT}/results/cone_disposition.csv",index=False)
json.dump(dict(gaia_ok=gok,simbad_url=sim_url,n=len(rows)),open(f"{OUT}/results/cones_summary.json","w"),indent=1)
lm(f"CONES DONE n={len(rows)} gaia={gok} simbad={sim_url is not None}")
