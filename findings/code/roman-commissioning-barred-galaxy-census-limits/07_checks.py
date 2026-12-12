"""SIMBAD (Harvard TAP, NGC1300 barred-spiral control first) + Skydex match.py cones for bar_clear cases. Query date recorded.
usage: 07_checks.py <clear.csv> [radius_arcsec]"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, io, time, subprocess, warnings, datetime; warnings.simplefilter("ignore")
import pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
URLS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def tap(url,q):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None,r.status_code
        return pd.read_csv(io.StringIO(r.text)),200
    except Exception as e: return None,type(e).__name__
def cone(url,ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1" % (chr(39),chr(39),chr(39),chr(39),ra,dec,rad/3600)
    return tap(url,q)
cand=pd.read_csv(sys.argv[1]); rad=float(sys.argv[2]) if len(sys.argv)>2 else 10.0
today=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
log=[f"query_date={today} radius_arcsec={rad} n_candidates={len(cand)}"]
url_ok=None; df=None; st=None
for u in URLS:
    df,st=cone(u,49.924, -19.429, 60)
    if df is not None and len(df)>0 and len(df)>0: url_ok=u; break
if url_ok: log.append("CONTROL OK via %s: NGC 1300 cone 60arcsec returned %d rows (TAP path OK; NGC 1300 field)" % (url_ok,len(df)))
else: log.append("CONTROL FAILED (SIMBAD NOT CHECKED): last status %s" % st)
print(log[-1],flush=True)
rows=[]
for r in cand.itertuples():
    if url_ok is None: rows.append(dict(code=r.code,ra=r.ra,dec=r.dec,n_obj=-1,names="NOT CHECKED",status="NOT CHECKED")); continue
    d,st2=cone(url_ok,float(r.ra),float(r.dec),rad); time.sleep(0.3)
    if d is None: rows.append(dict(code=r.code,ra=r.ra,dec=r.dec,n_obj=-1,names="NOT CHECKED",status=str(st2))); continue
    names=" | ".join("%s(%s)"%(a,b) for a,b in zip(d.main_id,d.otype))[:600]
    rows.append(dict(code=r.code,ra=r.ra,dec=r.dec,n_obj=len(d),names=names,status="ok")); print(r.code,"n",len(d),names[:200],flush=True)
pd.DataFrame(rows).to_csv("work/muse_barfrac/simbad_matches.csv",index=False)
inp="work/muse_barfrac/skydex_input.csv"; cand[["code","ra","dec"]].to_csv(inp,index=False)
cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",inp,"--ra-col","ra","--dec-col","dec","--id-col","code","--radius",str(rad),"--out","work/muse_barfrac/skydex_matches.csv"],capture_output=True,text=True)
log.append("SKYDEX match.py stdout:\n"+cp.stdout+cp.stderr)
open("work/muse_barfrac/checks_log.txt","w").write(chr(10).join(log)); print("done",flush=True)
