import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, io, time, subprocess, warnings
warnings.simplefilter("ignore")
import pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
SIM_URLS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
NED_URLS=["https://ned.ipac.caltech.edu/tap/sync"]
def tap(url,q):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None,r.status_code
        return pd.read_csv(io.StringIO(r.text)),200
    except Exception as e: return None,type(e).__name__
def cone_sim(url,ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600)
    return tap(url,q)
def cone_ned(url,ra,dec,rad):
    # NED objects table column names via TAP; try standard CosmicAssociations-free 'objects'
    q="SELECT TOP 20 prefname, ra, dec, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600)
    return tap(url,q)
cand=pd.read_csv(sys.argv[1]); rad=float(sys.argv[2]) if len(sys.argv)>2 else 10.0
log=[]
# SIMBAD control: NGC 4314 known ring galaxy
sim_ok=None
for u in SIM_URLS:
    df,st=cone_sim(u,185.632,29.919,60)
    if df is not None and len(df)>0: sim_ok=u; break
log.append(("SIMBAD CONTROL OK via %s: NGC 4314 cone 60arcsec %d rows; first %s (%s)"%(sim_ok,len(df),df.main_id.iloc[0],df.otype.iloc[0])) if sim_ok else "SIMBAD CONTROL FAILED: NOT CHECKED (last status %s)"%st)
print(log[-1],flush=True)
ned_ok=None
for u in NED_URLS:
    dfn,stn=cone_ned(u,185.632,29.919,60)
    if dfn is not None and len(dfn)>0: ned_ok=u; ned_ctrl=dfn; break
log.append(("NED CONTROL OK via %s: NGC 4314 cone 60arcsec %d rows; first %s"%(ned_ok,len(ned_ctrl),ned_ctrl.iloc[0,0])) if ned_ok else "NED CONTROL FAILED: NOT CHECKED (last status %s)"%stn)
print(log[-1],flush=True)
rows=[]
cand.to_csv("work/muse_ringgal/skydex_input.csv",index=False)
for r in cand.itertuples():
    row=dict(code=r.code,ra=r.ra,dec=r.dec)
    if sim_ok is None: row.update(simbad_n=-1,simbad="NOT CHECKED")
    else:
        d,st2=cone_sim(sim_ok,float(r.ra),float(r.dec),rad); time.sleep(0.3)
        row.update(simbad_n=(len(d) if d is not None else -1), simbad=(" | ".join("%s(%s)"%(a,b) for a,b in zip(d.main_id,d.otype))[:600] if d is not None else "NOT CHECKED status=%s"%st2))
    if ned_ok is None: row.update(ned_n=-1,ned="NOT CHECKED")
    else:
        d,st2=cone_ned(ned_ok,float(r.ra),float(r.dec),rad); time.sleep(0.3)
        if d is None: row.update(ned_n=-1,ned="NOT CHECKED status=%s"%st2)
        else:
            nm=" | ".join(str(x) for x in d.iloc[:,0].tolist())[:600]; row.update(ned_n=len(d),ned=nm)
            print(r.code,"NED n",len(d),nm[:200],flush=True)
    rows.append(row); print(r.code,row.get("simbad","")[:160],flush=True)
pd.DataFrame(rows).to_csv("work/muse_ringgal/catalogue_matches.csv",index=False)
cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_ringgal/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","code","--radius",str(rad),"--out","work/muse_ringgal/skydex_matches.csv"],capture_output=True,text=True)
log.append("SKYDEX match.py stdout:\n"+cp.stdout+cp.stderr)
open("work/muse_ringgal/checks_log.txt","w").write("\n".join(log))
print("done",flush=True)
