"""Corrected BCD check (Amendment 2): SIMBAD canary at true I Zw 18 position,
otype census for BCD-specific types, EmG-restricted cones for anomalies+tentative,
full Skydex matches. VizieR attempts are logged from interactive probes (see bcd_attempts.txt)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, datetime, requests, pandas as pd, numpy as np, subprocess
S=requests.Session(); S.headers["User-Agent"]="python-requests"
LOG=[]; Q=chr(39)
def log(s): LOG.append(str(s)); print(s,flush=True)
def tap(ep,adql,timeout=90):
    try:
        r=S.post(ep,data=dict(request="doQuery",lang="adql",format="csv",query=adql),timeout=timeout)
        if r.status_code==200 and not r.text.lstrip().startswith("<") and "ERROR" not in r.text[:500].upper():
            return pd.read_csv(io.StringIO(r.text)),"ok"
        return None,"HTTP"+str(r.status_code)+" "+r.text[:200].replace(chr(10)," ")
    except Exception as e: return None,str(e)[:200]
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log("BCD corrected check start "+now+" UTC")
SIM="https://simbad.harvard.edu/simbad/sim-tap/sync"; CRA,CDEC=143.510,55.241
qq="SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+str(CRA)+", "+str(CDEC)+", 0.1)) = 1"
can,msg=tap(SIM,qq); log("SIMBAD canary cone rows="+(str(len(can)) if can is not None else "FAIL")+" "+msg)
sim_ok=False
if can is not None and len(can):
    names=[str(x) for x in can.main_id]
    hits=[n for n in names if "zw 18" in n.lower()]
    log("canary I Zw 18 name hits: "+str(hits))
    sep=np.hypot((can.ra-CRA)*np.cos(np.deg2rad(CDEC)),can.dec-CDEC)*3600
    j=int(np.argmin(sep)); log("canary nearest row: "+str(can.iloc[j].to_dict())+" sep_arcsec="+str(float(sep.iloc[j])))
    sim_ok=bool(hits)
log("canary pass (I Zw 18 name present): "+str(sim_ok))
for label,qq in [
 ("otype LIKE %BCD% census","SELECT otype, count(*) AS n FROM basic WHERE otype LIKE "+Q+"%BCD%"+Q+" GROUP BY otype"),
 ("otype EmG census","SELECT count(*) AS n FROM basic WHERE otype = "+Q+"EmG"+Q),
 ("otype_txt column probe","SELECT otype_txt, count(*) AS n FROM basic WHERE otype_txt LIKE "+Q+"%compact%"+Q+" GROUP BY otype_txt"),
]:
    d,msg=tap(SIM,qq); log(label+": "+(str(d.to_dict("records")) if d is not None else "FAIL "+msg))
matches=[]
targets=[("tentative_1062",58.988976,-48.994842)]
V=pd.read_csv("work/muse_blueforced/point_pixel_verdicts_all.csv")
for _,r in V[V["class"]=="EXTENDED_ANOMALY"].iterrows():
    targets.append(("point_anomaly_"+str(r.prog)+"_"+format(float(r.ra),".6f"),float(r.ra),float(r.dec)))
if sim_ok:
    for tid,ra,dec in targets:
        qq="SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE otype = "+Q+"EmG"+Q+" AND CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+str(ra)+", "+str(dec)+", "+str(10/3600)+")) = 1"
        d,msg=tap(SIM,qq)
        if d is None: log("EmG cone "+tid+": FAIL "+msg); continue
        if len(d):
            s2=np.hypot((d.ra-ra)*np.cos(np.deg2rad(dec)),d.dec-dec)*3600; jj=int(np.argmin(s2))
            matches.append(dict(source="SIMBAD-EmG",target=tid,ra=ra,dec=dec,detail=str(d.iloc[jj].to_dict()),sep_arcsec=float(s2.iloc[jj]),query_date=now))
            log("EmG cone "+tid+": MATCH "+str(d.iloc[jj].to_dict()))
        else: log("EmG cone "+tid+": no EmG match within 10 arcsec")
pd.DataFrame(matches,columns=["source","target","ra","dec","detail","sep_arcsec","query_date"]).to_csv("work/muse_blueforced/bcd_matches_corrected.csv",index=False)
sky=[]
for tid,ra,dec in targets:
    out=subprocess.run([".venv/bin/python","code/skydex/match.py",str(ra),str(dec),"10"],capture_output=True,text=True,timeout=180)
    log("Skydex "+tid+" rc="+str(out.returncode))
    log(out.stdout)
    sky.append("### "+tid+" RA="+str(ra)+" Dec="+str(dec)+chr(10)+out.stdout)
open("work/muse_blueforced/skydex_matches_followup.txt","w").write(chr(10).join(sky))
log("SUMMARY canary_ok="+str(sim_ok)+" EmG matches="+str(len(matches)))
open("work/muse_blueforced/bcd_log_corrected.txt","w").write(chr(10).join(LOG)+chr(10))
