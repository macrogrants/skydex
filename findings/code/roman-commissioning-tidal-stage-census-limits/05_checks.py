"""Highlighted late-stage (final S2/S3, nvis158>=2, deduped vs PR741) SIMBAD + Skydex checks.
Antennae control first (corrected coords). Sequential, generic UA. usage: 05_checks.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, subprocess, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def cone(ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600)
    try:
        r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None,str(r.status_code)
        return pd.read_csv(io.StringIO(r.text)),"200"
    except Exception as e: return None,type(e).__name__
PR741=[("MM-1062-08",58.549290,-49.542638),("MM-1062-13",58.113466,-49.358079),("MM-1084-19",263.624168,73.132090)]
def sep(ra,dec,ra2,dec2): return float(np.hypot((ra-ra2)*np.cos(np.radians(dec)),dec-dec2)*3600)
D=pd.read_csv("work/muse_tidalstage/stages.csv",dtype={"prog":str})
# dedupe flags
dmin=[]
for r in D.itertuples():
    dmin.append(min(sep(r.ra,r.dec,a,b) for _,a,b in PR741))
D["dist_to_PR741_arcsec"]=dmin
D["in_PR741"]=D.dist_to_PR741_arcsec<5.0
H=D[(D.final.isin(["S2","S3"]))&(D.nvis158>=2)&(~D.in_PR741)].copy()
H.to_csv("work/muse_tidalstage/highlighted.csv",index=False)
log=[]
df,st=cone(180.47,-18.88,120)
ctrl_ok = df is not None and len(df)>0 and df.main_id.astype(str).str.contains("Arp ?244|ARP 244",case=False,regex=True).any()
log.append(f"ANTENNAE CONTROL {(chr(79)+chr(75) if ctrl_ok else chr(70)+chr(65)+chr(73)+chr(76)+chr(69)+chr(68))} status={st} rows={0 if df is None else len(df)} first={None if df is None or len(df)==0 else df.main_id.iloc[0]} (SIMBAD NOT CHECKED if failed)")
print(log[-1],flush=True)
rows=[]
for r in H.itertuples():
    if not ctrl_ok:
        rows.append(dict(ts_code=r.ts_code,ra=r.ra,dec=r.dec,n_simbad=-1,names="NOT CHECKED",status="NOT CHECKED")); continue
    d,st2=cone(float(r.ra),float(r.dec),10); time.sleep(0.3)
    if d is None: rows.append(dict(ts_code=r.ts_code,ra=r.ra,dec=r.dec,n_simbad=-1,names="NOT CHECKED",status=str(st2))); continue
    names=" | ".join("%s(%s)"%(a,b) for a,b in zip(d.main_id,d.otype))[:600] if len(d) else ""
    rows.append(dict(ts_code=r.ts_code,ra=r.ra,dec=r.dec,n_simbad=len(d),names=names,status="ok"))
    print(r.ts_code,"SIMBAD n",len(d),names[:160],flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_tidalstage/simbad_highlighted.csv",index=False)
H[["ts_code","ra","dec"]].to_csv("work/muse_tidalstage/skydex_input.csv",index=False)
if len(H):
    cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_tidalstage/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","ts_code","--radius","10","--out","work/muse_tidalstage/skydex_highlighted.csv"],capture_output=True,text=True)
    log.append("SKYDEX:\n"+cp.stdout+cp.stderr)
else:
    log.append("SKYDEX: no highlighted systems")
open("work/muse_tidalstage/checks_log.txt","w").write("\n".join(log)+"\n")
# merge pass flag
try: sx=pd.read_csv("work/muse_tidalstage/skydex_highlighted.csv")
except Exception: sx=pd.DataFrame()
log.append(f"highlighted n={len(H)}; skydex rows={len(sx)}")
open("work/muse_tidalstage/checks_log.txt","w").write("\n".join(log)+"\n")
print("\n".join(log)); print("PR741 dedupe in_PR741 count in sample:", int(D.in_PR741.sum()), D[D.in_PR741][["ts_code","legacy_code","final","dist_to_PR741_arcsec"]].to_string() if D.in_PR741.any() else "")
