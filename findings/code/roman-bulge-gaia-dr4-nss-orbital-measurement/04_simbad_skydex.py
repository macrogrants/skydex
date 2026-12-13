import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD cones (2as) for finalists (frozen rank, cap 60 unique sources) + Skydex local index check for ALL in-footprint unique sources.
# Canary: SIMBAD Abell 3128 cone 600as (house pattern). NED: NOT queried (frozen) -> NOT CHECKED.
import io, time, datetime, json, subprocess, sys
import pandas as pd, requests
import numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
LOG=os.path.join(RAW,"simbad_skydex_log.txt")
SIMS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
HDR={"User-Agent":"sky-gaiadr4bulgenss/1.0 public-data research read-only TAP"}
Q=chr(39); CAP=60
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def tap(url,name,adql,tries=2,timeout=120):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:250]); log(name+" att%d "%(a+1)+last); time.sleep(3); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(3)
    log(name+" UNAVAILABLE :: %s"%last); return None
def sim_cone(name,ra,dec,rad_as,url):
    adql="SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad_as/3600)
    return tap(url,name,adql)
m=pd.read_csv(os.path.join(RES,"master_unknowns_pre_simbad.csv"),dtype={"source_id":str})
inh=m[m.in_footprint==True].copy()
log("in-footprint rows=%d unique=%d"%(len(inh),inh.source_id.nunique()))
# frozen finalist ranking (unique sources)
def rank_key(sid):
    g=inh[inh.source_id==str(sid)]
    v=set(g.verdict_pre_simbad)
    if "BH_IN_FOOTPRINT" in v: tier=0
    elif "ANOMALY_CANDIDATE" in v: tier=1
    elif "ANOMALY_CANDIDATE_CROWDED" in v: tier=2
    elif any(x in v for x in ("UNMATCHED_IN_FOOTPRINT","NEARMISS_1AS")) and bool(g.A_companionflux.any()): tier=3
    else: tier=4
    anom=int(g.anomaly_n.max()) if len(g) else 0
    bright=float(g.phot_g.min()) if len(g) and np.isfinite(g.phot_g.values).any() else 99.0
    import numpy as _np
    return (tier,-anom,bright if _np.isfinite(bright) else 99.0)
uniq_sorted=sorted(inh.source_id.unique().tolist(),key=rank_key)
finalists=uniq_sorted[:CAP]
log("finalists n=%d (cap %d); ranked head=%s"%(len(finalists),CAP,finalists[:5]))
pd.DataFrame({"source_id":finalists,"rank":[rank_key(s) for s in finalists]}).to_csv(os.path.join(RES,"finalists.csv"),index=False)
sim_url=None; sim_ok=False
for u in SIMS:
    d=sim_cone("simbad_canary_"+u.split("/")[2].replace(".","_"),52.725,-52.39,600,u)
    if d is not None and len(d)>0: sim_url=u; sim_ok=True; break
log("SIMBAD CANARY pass=%s url=%s"%(sim_ok,sim_url))
import numpy as np
rows=[]
firstpos=inh.drop_duplicates("source_id").set_index("source_id")
for sid in finalists:
    ra=float(firstpos.loc[sid,"ra_prop"]); dec=float(firstpos.loc[sid,"dec_prop"])
    sdf=sim_cone("simbad_"+str(sid),ra,dec,2.0,sim_url) if sim_ok else None
    if not sim_ok: sverd="NOT_CHECKED (SIMBAD canary failed)"
    elif sdf is None: sverd="NOT_CHECKED (SIMBAD query failed)"
    elif len(sdf)==0: sverd="pass (no SIMBAD<2as)"
    else: sverd="HIT: "+" ".join(sdf.main_id.astype(str).tolist())+" ("+" ".join(sdf.otype.astype(str).tolist())+")"
    rows.append(dict(source_id_str=str(sid),simbad_n=(None if sdf is None else len(sdf)),simbad_verdict=sverd,ned_verdict="NOT_CHECKED (NED not queried in this task by frozen rules)"))
    log("sid=%s simbad=%s"%(sid,sverd)); time.sleep(0.5)
sr=pd.DataFrame(rows); sr.to_csv(os.path.join(RES,"simbad_disposition.csv"),index=False)
# Skydex local check for ALL in-footprint unique sources
qdf=inh.drop_duplicates("source_id")[["source_id","ra_prop","dec_prop"]].copy()
qpath=os.path.join(RES,"skydex_query.csv"); qdf.to_csv(qpath,index=False)
outpath=os.path.join(RES,"skydex_matches.csv")
try:
    r=subprocess.run([sys.executable,os.path.join(ROOT,"code/skydex/match.py"),"--csv",qpath,"--ra-col","ra_prop","--dec-col","dec_prop","--id-col","source_id","--radius","2","--out",outpath],cwd=ROOT,capture_output=True,text=True,timeout=600)
    open(os.path.join(RES,"skydex_match_stdout.txt"),"w").write((r.stdout or "")+"\nSTDERR:\n"+(r.stderr or ""))
    log("skydex match rc=%d head=%s"%(r.returncode,(r.stdout or "")[:400].replace(chr(10)," | ")))
    sky_hit_ids=set()
    if os.path.exists(outpath):
        sm=pd.read_csv(outpath,dtype=str)
        if len(sm) and "query" in sm.columns: sky_hit_ids=set(sm["query"].astype(str).tolist())
    log("skydex hits(2as) query ids=%d"%len(sky_hit_ids))
except Exception as e:
    log("skydex match FAILED %s: %s"%(type(e).__name__,e)); sky_hit_ids=set()
# merge final verdicts
m["source_id_str"]=m.source_id.astype(str)
mm=m.merge(sr,on="source_id_str",how="left",suffixes=("","_sn"))
mm["simbad_checked"]=mm["simbad_verdict"].notna()
mm["skydex_hit_2as"]=mm["source_id_str"].isin(sky_hit_ids)
def final(r):
    v=str(r.verdict_pre_simbad); sv=str(getattr(r,"simbad_verdict","")) if pd.notna(getattr(r,"simbad_verdict","")) else ""
    if v=="OUTSIDE_FOOTPRINT": return "OUTSIDE_FOOTPRINT"
    if v=="BH_IN_FOOTPRINT":
        return "BH_IN_FOOTPRINT (SIMBAD: %s)"%(sv if sv else "not fresh-checked")
    if sv.startswith("HIT"): return "KNOWN-SIMBAD"
    if v.startswith("ANOMALY"):
        if sv.startswith("pass"): return "ANOMALY_CANDIDATE (passes SIMBAD)" if v=="ANOMALY_CANDIDATE" else "ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)"
        if sv.startswith("NOT_CHECKED"): return v+" (SIMBAD not-checked, query failed)"
        return v+" (ANOMALY_UNCHECKED: not in capped finalist set)"
    return v
mm["final_verdict"]=[final(r) for r in mm.itertuples()]
mm.to_csv(os.path.join(RES,"master_unknowns_final.csv"),index=False)
log("final verdicts: "+json.dumps(mm.final_verdict.value_counts().to_dict(),default=str))
log("SIMBAD canary pass=%s skydex_hit_sources=%d NED NOT_CHECKED"%(sim_ok,len(sky_hit_ids)))
print("DONE04")
