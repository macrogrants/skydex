"""BCD catalogue check (RULES frozen 2026-12-12): SIMBAD TAP type path + VizieR TAP discovery.
Canary = I Zw 18 cone must return it before empty answers are trusted. Read-only, generic UA, sequential.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, datetime, requests, pandas as pd, numpy as np
S=requests.Session(); S.headers["User-Agent"]="python-requests"; S.headers["Accept"]="text/csv"
LOG=[]; Q=chr(39)
def log(s):
    LOG.append(str(s)); print(s,flush=True)
def tap(ep,adql,lower=True,timeout=90):
    if lower: data=dict(request="doQuery",lang="adql",format="csv",query=adql)
    else: data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql)
    try:
        r=S.post(ep,data=data,timeout=timeout)
        if r.status_code==200 and not r.text.lstrip().startswith("<") and "ERROR" not in r.text[:500].upper():
            return pd.read_csv(io.StringIO(r.text)),("ok "+r.text[:150].replace(chr(10)," "))
        return None,("HTTP"+str(r.status_code)+" "+r.text[:250].replace(chr(10)," "))
    except Exception as e: return None,str(e)[:250]
def gettap(ep,adql,timeout=90):
    try:
        r=S.get(ep,params=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),timeout=timeout)
        if r.status_code==200 and not r.text.lstrip().startswith("<") and "ERROR" not in r.text[:500].upper():
            return pd.read_csv(io.StringIO(r.text)),("ok "+r.text[:150].replace(chr(10)," "))
        return None,("HTTP"+str(r.status_code)+" "+r.text[:250].replace(chr(10)," "))
    except Exception as e: return None,str(e)[:250]
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log("BCD check queries start "+now+" UTC")
SIM="https://simbad.harvard.edu/simbad/sim-tap/sync"
VIZ="https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
CRA,CDEC=143.543,55.862
can=None
for cols in ["main_id, ra, dec, otype, rvz_redshift","main_id, ra, dec, otype, otype_txt, rvz_redshift"]:
    qq="SELECT "+cols+" FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+str(CRA)+", "+str(CDEC)+", 0.1)) = 1"
    can,msg=tap(SIM,qq,True)
    log("SIMBAD canary cols="+cols+" -> "+(str(len(can)) if can is not None else "FAIL")+" rows; "+msg)
    if can is not None and len(can): break
sim_ok=False; bcd_types=[]
if can is not None and len(can):
    sep=np.hypot((can.ra-CRA)*np.cos(np.deg2rad(CDEC)),can.dec-CDEC)*3600
    j=int(np.argmin(sep)); row=can.iloc[j]
    log("SIMBAD canary nearest: "+str(row.to_dict())+" sep="+str(float(sep.iloc[j])))
    namehit=any(("zw" in str(x).lower() and "18" in str(x)) for x in can.main_id.astype(str))
    log("SIMBAD canary I Zw 18 name in cone: "+str(namehit))
    sim_ok=bool(namehit or sep.iloc[j]<360)
    if "otype" in can.columns: bcd_types.append(str(row.otype))
    if "otype_txt" in can.columns and str(row.otype_txt) not in bcd_types: bcd_types.append(str(row.otype_txt))
    log("SIMBAD canary BCD type strings: "+str(bcd_types)+" sim_ok="+str(sim_ok))
else: log("SIMBAD canary FAILED: Path S NOT ACCESSIBLE")
matches=[]
def add(src,tid,ra,dec,detail,sepv):
    matches.append(dict(source=src,target=tid,ra=ra,dec=dec,detail=str(detail)[:300],sep_arcsec=sepv,query_date=now))
if sim_ok:
    for tval in bcd_types:
        qq="SELECT count(*) AS n FROM basic WHERE otype = "+Q+tval+Q
        d,msg=tap(SIM,qq,True); log("SIMBAD census otype="+tval+": "+(str(d.to_dict("records")) if d is not None else "FAIL")+" "+msg)
    qq="SELECT otype_txt, count(*) AS n FROM basic WHERE otype_txt LIKE "+Q+"%compact%"+Q+" GROUP BY otype_txt"
    d,msg=tap(SIM,qq,True); log("SIMBAD otype_txt LIKE compact census: "+(str(d.head(20).to_dict("records")) if d is not None else "FAIL")+" "+msg)
pt=pd.read_csv("work/muse_bluecompact/candidates.csv",dtype={"prog":str})
pt["rk1"]=(pt.ra*3600).round().astype(int).astype(str)+"_"+(pt.dec*3600).round().astype(int).astype(str)
uniq=pt.drop_duplicates(["prog","rk1"],keep="first")
targets=[]
for _,r in uniq.iterrows(): targets.append(("primary_"+str(r.prog)+"_"+format(float(r.ra),".6f")+"_"+format(float(r.dec),"+.6f"),float(r.ra),float(r.dec)))
anoms=[]
for pf in ["1062","1084","1049","all"]:
    f="work/muse_blueforced/point_pixel_verdicts_"+pf+".csv"
    if os.path.exists(f):
        d=pd.read_csv(f); anoms.append(d[d["class"]=="EXTENDED_ANOMALY"] if "class" in d else d.iloc[0:0])
if anoms:
    A=pd.concat(anoms,ignore_index=True).drop_duplicates(["ra","dec"])
    for _,r in A.iterrows(): targets.append(("point_anomaly_"+str(r.prog)+"_"+format(float(r.ra),".6f")+"_"+format(float(r.dec),"+.6f"),float(r.ra),float(r.dec)))
log("targets for BCD cones: "+str(len(targets)))
spec=[t for t in bcd_types if any(k in t.lower() for k in ("compact","bcd","blue"))]
log("specific BCD type strings: "+str(spec))
if sim_ok and spec:
    for tid,ra,dec in targets:
        done=False
        for tval in spec:
            qs=["SELECT main_id, ra, dec, otype FROM basic WHERE otype = "+Q+tval+Q+" AND CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+str(ra)+", "+str(dec)+", "+str(10/3600)+")) = 1"]
            if (" " in tval) or ("compact" in tval.lower()):
                qs.append("SELECT main_id, ra, dec, otype, otype_txt FROM basic WHERE otype_txt LIKE "+Q+"%"+tval+"%"+Q+" AND CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+str(ra)+", "+str(dec)+", "+str(10/3600)+")) = 1")
            for qq in qs:
                d,msg=tap(SIM,qq,True)
                if d is not None:
                    done=True
                    if len(d):
                        s2=np.hypot((d.ra-ra)*np.cos(np.deg2rad(dec)),d.dec-dec)*3600; jj=int(np.argmin(s2))
                        add("SIMBAD-BCDtype",tid,ra,dec,d.iloc[jj].to_dict(),float(s2.iloc[jj])); log("SIMBAD BCD "+tid+" type="+tval+" MATCH "+str(d.iloc[jj].to_dict()))
                    else: log("SIMBAD BCD "+tid+" type="+tval+": no match 10arcsec")
                    break
            if done: break
        if not done: log("SIMBAD BCD "+tid+": QUERY FAILED")
else: log("SIMBAD BCD-type cone path: no specific BCD type string from canary; dedicated-type path NOT ACCESSIBLE (canary rows logged)")
disc=[
 "SELECT TOP 50 table_name, description FROM TAP_SCHEMA.tables WHERE table_name LIKE "+Q+"%BCD%"+Q,
 "SELECT TOP 50 table_name, description FROM TAP_SCHEMA.tables WHERE description LIKE "+Q+"%blue compact%"+Q,
 "SELECT TOP 50 table_name, description FROM TAP_SCHEMA.tables WHERE description LIKE "+Q+"%compact dwarf%"+Q,
 "SELECT TOP 50 table_name, description FROM TAP_SCHEMA.tables WHERE table_name LIKE "+Q+"%compact%"+Q,
 "SELECT TOP 50 table_name, description FROM TAP_SCHEMA.tables WHERE description LIKE "+Q+"%Thuan%"+Q+" OR description LIKE "+Q+"%Izotov%"+Q,
]
cand_tables=[]
for qq in disc:
    d,msg=gettap(VIZ,qq)
    log("VizieR discovery ["+qq[:80]+"] -> "+(str(len(d)) if d is not None else "FAIL")+" "+msg)
    if d is not None and len(d):
        log(d.head(15).to_string())
        for t in d.table_name.astype(str):
            if t not in cand_tables: cand_tables.append(t)
log("VizieR candidate tables: "+str(cand_tables[:30]))
viz_ok=False; viz_table=None; viz_ra=None; viz_dec=None; fieldrows=[]
for tab in cand_tables[:12]:
    qq="SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name = "+Q+tab+Q
    d,msg=gettap(VIZ,qq)
    if d is None or not len(d): log("VizieR "+tab+" columns FAIL "+msg); continue
    cols=[str(c) for c in d.column_name]
    racol=next((c for c in cols if c.lower() in ("ra","raj2000","ra_j2000","_ra","ra2000")),None) or next((c for c in cols if c.lower().startswith("ra")),None)
    deccol=next((c for c in cols if c.lower() in ("dec","dej2000","dec_j2000","_dec","dec2000")),None) or next((c for c in cols if c.lower().startswith("dec") or c.lower().startswith("de")),None)
    log("VizieR "+tab+" cols="+str(cols[:25])+" racol="+str(racol)+" deccol="+str(deccol))
    if not racol or not deccol: continue
    qq="SELECT TOP 10 * FROM "+chr(34)+tab+chr(34)+" WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", "+racol+", "+deccol+"), CIRCLE("+Q+"ICRS"+Q+", "+str(CRA)+", "+str(CDEC)+", "+str(10/3600)+")) = 1"
    d2,msg2=gettap(VIZ,qq)
    if d2 is None: log("VizieR "+tab+" canary FAIL "+msg2); continue
    log("VizieR "+tab+" canary cone rows="+str(len(d2)))
    if len(d2):
        log(d2.head(5).to_string())
        txt=" ".join(d2.astype(str).values.flatten()).lower()
        log("VizieR "+tab+" canary contains Zw18 string: "+str(("zw 18" in txt) or ("zw18" in txt)))
        viz_ok=True; viz_table=tab; viz_ra=racol; viz_dec=deccol; break
if viz_ok:
    boxes={"1062":(57,61,-51,-47),"1084":(262,268,71,75),"1049":(148,153,0,4)}
    for prog,(a,b,c2,d2v) in boxes.items():
        qq="SELECT * FROM "+chr(34)+viz_table+chr(34)+" WHERE "+viz_ra+" BETWEEN "+str(a)+" AND "+str(b)+" AND "+viz_dec+" BETWEEN "+str(c2)+" AND "+str(d2v)
        d,msg=gettap(VIZ,qq,120); log("VizieR box "+prog+": "+(str(len(d)) if d is not None else "FAIL")+" "+msg)
        if d is not None and len(d): d=d.copy(); d["field_prog"]=prog; fieldrows.append(d.head(5000))
    if fieldrows:
        F=pd.concat(fieldrows,ignore_index=True); F.to_csv("work/muse_blueforced/bcd_field_rows.csv",index=False); log("VizieR field rows "+str(len(F)))
        allpts=list(targets)
        pp=pd.read_csv("work/muse_bluecompact/point_tier.csv",dtype={"prog":str})
        pp["rk1"]=(pp.ra*3600).round().astype(int).astype(str)+"_"+(pp.dec*3600).round().astype(int).astype(str)
        pp=pp.drop_duplicates(["prog","rk1"],keep="first")
        for _,r in pp.iterrows(): allpts.append(("pointtier_"+str(r.prog)+"_"+format(float(r.ra),".6f")+"_"+format(float(r.dec),"+.6f"),float(r.ra),float(r.dec)))
        ras=F[viz_ra].astype(float).to_numpy(); decs=F[viz_dec].astype(float).to_numpy()
        for tid,ra,dec in allpts:
            s2=np.hypot((ras-ra)*np.cos(np.deg2rad(dec)),decs-dec)*3600; jj=int(np.argmin(s2))
            if s2[jj]<=10: add("VizieR-"+str(viz_table),tid,ra,dec,F.iloc[jj].to_dict(),float(s2[jj])); log("VizieR MATCH "+tid+" sep="+str(float(s2[jj]))+" "+str(F.iloc[jj].to_dict()))
else: log("VizieR BCD path NOT ACCESSIBLE: no candidate table passed I Zw 18 canary cone; attempts logged above")
for tid,ra,dec in [t for t in targets if t[0].startswith("primary_1062_58.988") or t[0].startswith("point_anomaly")]:
    try:
        import subprocess
        out=subprocess.run([".venv/bin/python","code/skydex/match.py",str(ra),str(dec),"10"],capture_output=True,text=True,timeout=120)
        log("Skydex match "+tid+" rc="+str(out.returncode)+" out="+repr(out.stdout[:400])+" err="+repr(out.stderr[:200]))
    except Exception as e: log("Skydex match "+tid+" FAILED "+str(e))
pd.DataFrame(matches,columns=["source","target","ra","dec","detail","sep_arcsec","query_date"]).to_csv("work/muse_blueforced/bcd_matches.csv",index=False)
log("SUMMARY sim_ok="+str(sim_ok)+" viz_ok="+str(viz_ok)+" viz_table="+str(viz_table)+" matches="+str(len(matches)))
open("work/muse_blueforced/bcd_log.txt","w").write(chr(10).join(LOG)+chr(10))
