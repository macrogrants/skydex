import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD + NED TAP cones (2as) for ALL in-hull master rows (dedup by exact source_id string).
# Patterns copied from house code muse_compactgal/03_known.py (read-only reference):
# SIMBAD CONTAINS(...)=1 at simbad.harvard.edu (fallback cfa), NED POINT(J2000,...).
# Canaries: SIMBAD Abell 3128 cone 600as; NED NGC 1316 cone must return NGC 1316.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4nsslmc"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
LOG=os.path.join(RAW,"simbad_ned_log.txt")
SIMS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
NEDURL="https://ned.ipac.caltech.edu/tap/sync"
HDR={"User-Agent":"sky-gaiadr4nsslmc/1.0 public-data research read-only TAP"}
Q=chr(39)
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
def sim_cone(name,ra,dec,rad_as,sim_url):
    adql="SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad_as/3600)
    return tap(sim_url,name,adql)
def ned_cone(name,ra,dec,rad_deg):
    adql="SELECT TOP 5 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT("+Q+"J2000"+Q+", ra, dec), CIRCLE("+Q+"J2000"+Q+", %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad_deg)
    return tap(NEDURL,name,adql)
m=pd.read_csv(os.path.join(RES,"master_unknowns_pre_simbad.csv"),dtype={"source_id":str})
inh=m[m.in_hull==True].copy()
uniq=inh.drop_duplicates("source_id")[["source_id","ra_prop","dec_prop"]].reset_index(drop=True)
log("in-hull rows=%d unique sources=%d"%(len(inh),len(uniq)))
sim_url=None; sim_ok=False
for u in SIMS:
    d=sim_cone("simbad_canary_"+u.split("/")[2].replace(".","_"),52.725,-52.39,600,u)
    if d is not None and len(d)>0: sim_url=u; sim_ok=True; break
log("SIMBAD CANARY pass=%s url=%s"%(sim_ok,sim_url))
nd=ned_cone("ned_canary_ngc1316",50.6738,-37.2082,0.01)
ned_ok=bool(nd is not None and len(nd)>0 and nd.prefname.astype(str).str.contains("NGC 1316").any())
log("NED CANARY pass=%s n=%s"%(ned_ok,None if nd is None else len(nd)))
rows=[]
for _,r in uniq.iterrows():
    sid=str(r.source_id); ra=float(r.ra_prop); dec=float(r.dec_prop)
    sdf=sim_cone("simbad_"+sid,ra,dec,2.0,sim_url) if sim_ok else None
    if not sim_ok: sverd="NOT_CHECKED (SIMBAD canary failed)"
    elif sdf is None: sverd="NOT_CHECKED (SIMBAD query failed)"
    elif len(sdf)==0: sverd="pass (no SIMBAD<2as)"
    else: sverd="HIT: "+" ".join(sdf.main_id.astype(str).tolist())+" ("+" ".join(sdf.otype.astype(str).tolist())+")"
    ndf=ned_cone("ned_"+sid,ra,dec,2.0/3600) if ned_ok else None
    if not ned_ok: nverd="NOT_CHECKED (NED canary failed)"
    elif ndf is None: nverd="NOT_CHECKED (NED query failed)"
    elif len(ndf)==0: nverd="pass (no NED<2as)"
    else: nverd="HIT: "+" ".join(ndf.prefname.astype(str).tolist())
    rows.append(dict(source_id_str=sid,simbad_n=(None if sdf is None else len(sdf)),simbad_verdict=sverd,ned_n=(None if ndf is None else len(ndf)),ned_verdict=nverd))
    log("sid=%s simbad=%s ned=%s"%(sid,sverd,nverd)); time.sleep(0.5)
sr=pd.DataFrame(rows); sr.to_csv(os.path.join(RES,"simbad_ned_disposition.csv"),index=False)
m["source_id_str"]=m.source_id.astype(str)
mm=m.merge(sr,on="source_id_str",how="left",suffixes=("","_sn"))
def final(r):
    if r.verdict_pre_simbad=="OUTSIDE_HULL": return "OUTSIDE_HULL"
    if r.verdict_pre_simbad=="KNOWN-EXT": return "KNOWN-EXT"
    sv=str(getattr(r,"simbad_verdict",""))
    if sv.startswith("HIT"): return "KNOWN-SIMBAD"
    if r.verdict_pre_simbad in ("ANOMALY_CANDIDATE_SAT","ANOMALY_CANDIDATE"):
        return "ANOMALY_CANDIDATE (passes ext+SIMBAD; NED: %s)"%str(getattr(r,"ned_verdict",""))
    if str(r.verdict_pre_simbad).startswith("UNMATCHED"):
        return str(r.verdict_pre_simbad)+" (not claimed)"
    if r.verdict_pre_simbad=="BH_IN_HULL": return "BH_IN_HULL (see flags)"
    return str(r.verdict_pre_simbad)
mm["final_verdict"]=[final(r) for r in mm.itertuples()]
mm.to_csv(os.path.join(RES,"master_unknowns_final.csv"),index=False)
log("final verdicts: "+json.dumps(mm.final_verdict.value_counts().to_dict(),default=str))
log("canary sim=%s ned=%s"%(sim_ok,ned_ok))
print("DONE04")
