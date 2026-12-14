import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, datetime, pathlib, subprocess, json
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import pandas as pd, numpy as np
from taplib import tapdf
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/"work/muse_gaiadr41061spec"
LOG=OUT/"known_log.txt"; open(LOG,"w").close()
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
canary=(OUT/"canary_verdict.txt").read_text().strip() if (OUT/"canary_verdict.txt").exists() else "MISSING"
if canary!="PASS":
    log("canary NOT_CHECKED -> known checks NOT CHECKED (no queries)")
    pd.DataFrame(columns=["source_id","rank","skydex_status","simbad_status","ned_status","label"]).to_csv(OUT/"known_verdicts.csv",index=False)
    (OUT/"known_summary.json").write_text(json.dumps({"status":"NOT_CHECKED","skydex":"NOT_CHECKED","simbad":"NOT_CHECKED","ned":"NOT_CHECKED"},indent=1))
    raise SystemExit(0)
cand=pd.read_csv(OUT/"headline_candidates_ranked.csv",dtype={"source_id":str}) if (OUT/"headline_candidates_ranked.csv").exists() else pd.DataFrame()
top=cand.head(100).copy()
log(f"headline candidates={len(cand)} top100 for known checks={len(top)} query_date={datetime.datetime.now(datetime.timezone.utc).date().isoformat()}")
# Skydex 5as batch
sky_status={}
if len(top):
    q=pd.DataFrame({"ra":top.ra_prop.values,"dec":top.dec_prop.values,"sid":top.source_id.astype(str).values})
    q.to_csv(OUT/"skydex_query_top100.csv",index=False)
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",str(OUT/"skydex_query_top100.csv"),"--ra-col","ra","--dec-col","dec","--id-col","sid","--radius","5","--out",str(OUT/"skydex_matches_top100.csv")],capture_output=True,text=True,cwd=str(ROOT))
    log(f"skydex rc={r.returncode} out={r.stdout[-500:]!r} err={r.stderr[-300:]!r}")
    if (OUT/"skydex_matches_top100.csv").exists():
        sm=pd.read_csv(OUT/"skydex_matches_top100.csv",dtype={"sid":str})
        log(f"skydex matches file rows={len(sm)} cols={list(sm.columns)}")
        idcol=sm.columns[0]
        matched=set(sm[idcol].astype(str)) if len(sm) else set()
        for sid in top.source_id.astype(str):
            sky_status[sid]="MATCH_5as" if sid in matched else "NO_MATCH_5as"
    else:
        for sid in top.source_id.astype(str): sky_status[sid]="NOT_CHECKED"
else:
    sky_status={}
# SIMBAD Harvard canary-first
SIM="https://simbad.harvard.edu/simbad/sim-tap/sync"
sim_date=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
can=tapdf("SELECT TOP 5 main_id,otype,ra,dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',187.277,2.052,0.005))",url=SIM,tries=3)
sim_ok=can is not None and len(can)>=1
log(f"SIMBAD canary ({sim_date}) rows={0 if can is None else len(can)} ok={sim_ok}")
sim_rows=[]
for _,r in top.iterrows():
    sid=str(r.source_id)
    if not sim_ok:
        sim_rows.append({"source_id":sid,"status":"NOT_CHECKED","main_id":"","otype":"","nrows":0}); continue
    q=f"SELECT main_id,otype,ra,dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(r.ra_prop):.6f},{float(r.dec_prop):.6f},{5/3600:.6f}))"
    d=tapdf(q,url=SIM,tries=3)
    if d is None: sim_rows.append({"source_id":sid,"status":"NOT_CHECKED_QUERY_FAILED","main_id":"","otype":"","nrows":0})
    elif len(d)==0: sim_rows.append({"source_id":sid,"status":"NO_MATCH_5as","main_id":"","otype":"","nrows":0})
    else: sim_rows.append({"source_id":sid,"status":"MATCH_5as","main_id":str(d.iloc[0].main_id),"otype":str(d.iloc[0].otype),"nrows":int(len(d))})
simdf=pd.DataFrame(sim_rows); simdf.to_csv(OUT/"simbad_results.csv",index=False)
log(f"SIMBAD done {simdf.status.value_counts().to_dict() if len(simdf) else {}}")
sim_map=dict(zip(simdf.source_id.astype(str),simdf.status)) if len(simdf) else {}
sim_name=dict(zip(simdf.source_id.astype(str),simdf.main_id)) if len(simdf) else {}
# NED discovery + canary (adapted from muse_gaiadr41061xp 06 pattern, read-only)
NED="https://ned.ipac.caltech.edu/tap/sync"
ned_status="NOT_CHECKED"; ned_rows=[]
def pick(cols,names):
    low=[str(c).lower() for c in cols]
    for n in names:
        if n==("ra" if n=="ra" else n) and n in low: return str(cols[low.index(n)])
    for i,c in enumerate(low):
        if c in names: return str(cols[i])
    for i,c in enumerate(low):
        if any(n in c for n in names): return str(cols[i])
    return None
probe=tapdf("SELECT TOP 20 table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%object%'",url=NED,tries=2)
log(f"NED schema probe rows={0 if probe is None else len(probe)}")
if probe is not None and len(probe):
    for tname in probe.table_name.astype(str):
        cols=tapdf(f"SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='{tname}'",url=NED,tries=2)
        if cols is None or not len(cols): continue
        cn=list(cols.column_name)
        rac=pick(cn,["ra"]); decc=pick(cn,["dec"])
        if rac is None or decc is None: continue
        namec=pick(cn,["objname","name"]) or rac; typec=pick(cn,["type","objtype"]) or namec
        can2=tapdf(f"SELECT TOP 5 {namec},{typec},{rac},{decc} FROM {tname} WHERE 1=CONTAINS(POINT('ICRS',{rac},{decc}),CIRCLE('ICRS',52.67917,-52.53056,0.1))",url=NED,tries=2)
        log(f"NED control table={tname} ra={rac} dec={decc} rows={0 if can2 is None else len(can2)}")
        if can2 is None or len(can2)<1: continue
        ned_status=f"CHECKED table={tname} ra={rac} dec={decc} name={namec} type={typec} control_rows={len(can2)} date={sim_date}"
        for _,r in top.iterrows():
            sid=str(r.source_id)
            q=f"SELECT TOP 5 {namec},{typec},{rac},{decc} FROM {tname} WHERE 1=CONTAINS(POINT('ICRS',{rac},{decc}),CIRCLE('ICRS',{float(r.ra_prop):.6f},{float(r.dec_prop):.6f},{5/3600:.6f}))"
            d=tapdf(q,url=NED,tries=2)
            if d is None: ned_rows.append({"source_id":sid,"status":"NOT_CHECKED_QUERY_FAILED","ned_name":"","ned_type":"","nrows":0})
            elif len(d)==0: ned_rows.append({"source_id":sid,"status":"NO_MATCH_5as","ned_name":"","ned_type":"","nrows":0})
            else: ned_rows.append({"source_id":sid,"status":"MATCH_5as","ned_name":str(d.iloc[0][namec]),"ned_type":str(d.iloc[0][typec]),"nrows":int(len(d))})
        break
    if ned_status=="NOT_CHECKED":
        ned_status="NOT_CHECKED (no NED table passed must-return control cone)"
neddf=pd.DataFrame(ned_rows); neddf.to_csv(OUT/"ned_results.csv",index=False)
(OUT/"ned_status.txt").write_text(ned_status+"\n")
log(f"NED done {neddf.status.value_counts().to_dict() if len(neddf) else {}} status={ned_status}")
ned_map=dict(zip(neddf.source_id.astype(str),neddf.status)) if len(neddf) else {}
ned_name=dict(zip(neddf.source_id.astype(str),neddf.ned_name)) if len(neddf) else {}
# labels frozen
vrows=[]
for _,r in top.iterrows():
    sid=str(r.source_id)
    sk=sky_status.get(sid,"NOT_CHECKED"); si=sim_map.get(sid,"NOT_CHECKED"); ne=ned_map.get(sid,"NOT_CHECKED")
    if sk=="MATCH_5as" or si=="MATCH_5as" or ne=="MATCH_5as": label="KNOWN"
    elif sk=="NO_MATCH_5as" and si=="NO_MATCH_5as" and ne=="NO_MATCH_5as": label="HEADLINE-UNKNOWN"
    else: label="NOT-CHECKED-KNOWN"
    vrows.append({"source_id":sid,"rank":int(r["rank"]) if "rank" in r else None,"ra":float(r.ra_prop),"dec":float(r.dec_prop),
                  "assigned_class":r.assigned_class,"z_assigned":r.z_assigned,"roman_m158":r.roman_m158,"roman_snr158":r.roman_snr158,
                  "roman_sep_as":r.roman_sep_as,"skydex_status":sk,"simbad_status":si,"simbad_name":sim_name.get(sid,""),
                  "ned_status":ne,"ned_name":ned_name.get(sid,""),"label":label})
v=pd.DataFrame(vrows); v.to_csv(OUT/"known_verdicts.csv",index=False)
ks={"status":"EXECUTED","query_date_utc":sim_date,"headline_H_total":int(len(cand)),"checked_top100":int(len(v)),
    "label_counts":{str(k):int(x) for k,x in v.label.value_counts().items()} if len(v) else {},
    "skydex_counts":{str(k):int(x) for k,x in v.skydex_status.value_counts().items()} if len(v) else {},
    "simbad_counts":{str(k):int(x) for k,x in v.simbad_status.value_counts().items()} if len(v) else {},
    "ned_counts":{str(k):int(x) for k,x in v.ned_status.value_counts().items()} if len(v) else {},
    "ned_status":ned_status,"simbad_canary_ok":bool(sim_ok)}
(OUT/"known_summary.json").write_text(json.dumps(ks,indent=1))
log(f"KNOWN SUMMARY {ks}")
