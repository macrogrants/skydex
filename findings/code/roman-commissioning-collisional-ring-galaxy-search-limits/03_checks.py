import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, io, time, subprocess, warnings, glob
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
SIM_URLS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def tap(url,q):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None,r.status_code
        return pd.read_csv(io.StringIO(r.text)),200
    except Exception as e: return None,type(e).__name__
def cone_sim(url,ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600)
    return tap(url,q)
cand=pd.read_csv(sys.argv[1]); rad=float(sys.argv[2]) if len(sys.argv)>2 else 10.0
log=["date 2026-12-12"]
sim_ok=None; ctrl_df=None
# must-return controls: Cartwheel (collisional ring) and Hoag's Object (known ring)
for name,cra,cdec in [("Cartwheel",9.420,-33.716),("HoagObject",214.4750,21.578)]:
    ok=False
    for u in SIM_URLS:
        df,st=cone_sim(u,cra,cdec,60)
        if df is not None and len(df)>0:
            log.append("SIMBAD CONTROL OK %s via %s: %d rows/60arcsec; first %s (%s)"%(name,u,len(df),df.main_id.iloc[0],df.otype.iloc[0]))
            if sim_ok is None: sim_ok=u
            ok=True; break
    if not ok: log.append("SIMBAD CONTROL FAILED %s: NOT CHECKED for this path (last status %s)"%(name,st))
    time.sleep(0.3)
print("\n".join(log),flush=True)
rows=[]
cand.to_csv("work/muse_ringgalaxies/skydex_input.csv",index=False)
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(dec1)),dec1-dec2)
# dedupe reference positions (read-only): ringgal inspected, mergers clear, polarrings if present
refs={}
for label,path,radec in [("ringgal_inspected","work/muse_ringgal/targets.csv",("ra","dec")),
                         ("mergers_clear","work/muse_mergers/clear.csv",("ra","dec"))]:
    try:
        d=pd.read_csv(path); refs[label]=d[list(radec)].values; log.append("dedupe ref %s: %d positions from %s"%(label,len(d),path))
    except Exception as e: log.append("dedupe ref %s: unavailable (%s)"%(label,e))
for pat in ["work/muse_polarrings/targets.csv","work/muse_polarrings/classifications.csv"]:
    fs=glob.glob(pat)
    if fs:
        try:
            d=pd.read_csv(fs[0])
            if "ra" in d and "dec" in d: refs["polarrings"]=d[["ra","dec"]].values; log.append("dedupe ref polarrings: %d positions from %s"%(len(d),fs[0]))
        except Exception as e: log.append("dedupe ref polarrings: unreadable %s"%e)
if "polarrings" not in refs: log.append("dedupe ref polarrings: NO OUTPUTS PRESENT at check time (no targets/classifications.csv)")
for r in cand.itertuples():
    row=dict(code=r.code,ra=r.ra,dec=r.dec)
    if sim_ok is None: row.update(simbad_n=-1,simbad="NOT CHECKED (control failed)")
    else:
        d,st2=cone_sim(sim_ok,float(r.ra),float(r.dec),rad); time.sleep(0.3)
        if d is None: row.update(simbad_n=-1,simbad="NOT CHECKED status=%s"%st2)
        else:
            txt=" | ".join("%s(%s)"%(a,b) for a,b in zip(d.main_id,d.otype))[:800]
            row.update(simbad_n=len(d),simbad=txt)
    for label,arr in refs.items():
        if len(arr)==0: row["d_" + label]=np.nan; continue
        row["d_" + label]=float(np.min(sep(float(r.ra),float(r.dec),arr[:,0],arr[:,1])))
    rows.append(row); print(r.code,row.get("simbad","")[:160],flush=True)
pd.DataFrame(rows).to_csv("work/muse_ringgalaxies/catalogue_matches.csv",index=False)
cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_ringgalaxies/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","code","--radius",str(rad),"--out","work/muse_ringgalaxies/skydex_matches.csv"],capture_output=True,text=True)
log.append("SKYDEX match.py stdout:\n"+cp.stdout+cp.stderr)
open("work/muse_ringgalaxies/checks_log.txt","w").write("\n".join(log))
print("done",flush=True)
