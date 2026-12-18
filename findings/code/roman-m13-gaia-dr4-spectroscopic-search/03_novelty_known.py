import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, json, subprocess, datetime, io, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec")
C_RA,C_DEC=250.4218,36.4599
def tan(ra,dec): return np.column_stack([(np.asarray(ra,float)-C_RA)*np.cos(np.radians(C_DEC))*3600,(np.asarray(dec,float)-C_DEC)*3600])
cat=pd.read_csv(os.path.join(W,"cone_catalogue.csv"),low_memory=False)
pre=cat[cat.novelty_pre==True].copy()
print("novelty_pre",len(pre),flush=True)
summ={"novelty_pre":int(len(pre)),"date":datetime.datetime.utcnow().isoformat()+"Z"}
# Skydex 5as
sky_hits={}
if len(pre):
    inp=pre[["source_id","ra","dec"]].copy(); inp["id"]=inp.source_id; inp.to_csv(os.path.join(W,"skydex_input.csv"),index=False)
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",os.path.join(W,"skydex_input.csv"),"--ra-col","ra","--dec-col","dec","--id-col","id","--radius","5","--out",os.path.join(W,"skydex_matches.csv")],cwd=ROOT,capture_output=True,text=True)
    print("match.py rc",r.returncode,r.stdout[:400],r.stderr[:400],flush=True)
    summ["skydex_rc"]=r.returncode
    if os.path.exists(os.path.join(W,"skydex_matches.csv")):
        m=pd.read_csv(os.path.join(W,"skydex_matches.csv"),low_memory=False)
        print("skydex matches file head:\n",m.head().to_string(),flush=True)
        idcol=["query"] if "query" in m.columns else [c for c in m.columns if "source_id"==c.lower()]
        if len(m) and idcol:
            for _,row in m.iterrows(): sky_hits.setdefault(str(row[idcol[0]]),[]).append(row.to_dict())
    summ["skydex_hit_ids"]=sorted(sky_hits.keys())
pre["skydex_hit_5as"]=[str(s) in sky_hits for s in pre.source_id]
# on-disk known lists <2as
def load_pos(path):
    try:
        d=pd.read_csv(path,low_memory=False)
        rac=[c for c in d.columns if c.lower() in ("ra","ra_j2000","_ra")]
        decc=[c for c in d.columns if c.lower() in ("dec","dec_j2000","de_j2000","_dec")]
        if rac and decc: return d[[rac[0],decc[0]]].rename(columns={rac[0]:"ra",decc[0]:"dec"})
    except Exception as e: print("load_pos fail",path,e,flush=True)
    return None
known_flags={}
for lab,path in [("known_all","work/m13/ext/known_all.csv"),("simbad_field","work/m13/ext/simbad_field_0p75deg.csv"),
                 ("m13apclass_headline","work/muse_m13apclass/results/headline.csv"),
                 ("m13apclass_pool","work/muse_m13apclass/results/headline_pool_pre.csv"),
                 ("gaiadr4m13_finalists","work/muse_gaiadr4m13/results/finalists.csv")]:
    P=load_pos(os.path.join(ROOT,path))
    if P is None:
        summ[f"dedupe_{lab}"]="NOT_CHECKED (no ra/dec or missing)"; continue
    tree=cKDTree(tan(P.ra,P.dec))
    if len(pre):
        d,_=tree.query(tan(pre.ra,pre.dec),k=1)
        for sid,dd in zip(pre.source_id,d): known_flags.setdefault(str(sid),{})[lab]=float(dd)
    summ[f"dedupe_{lab}_rows"]=int(len(P))
# source_id overlap with m13apclass headline/pool if column present
sid_overlap={}
for lab,path in [("m13apclass_headline","work/muse_m13apclass/results/headline.csv"),("m13apclass_pool","work/muse_m13apclass/results/headline_pool_pre.csv")]:
    try:
        d=pd.read_csv(os.path.join(ROOT,path),low_memory=False)
        idc=[c for c in d.columns if "source_id" in c.lower()]
        if idc:
            s=set(d[idc[0]].astype(str)); sid_overlap[lab]=sorted(set(pre.source_id.astype(str))&s)
    except Exception as e: sid_overlap[lab]=f"err {e}"
summ["source_id_overlap"]=sid_overlap
pre["known_min_sep_as"]=[min(known_flags.get(str(s),{}).values()) if known_flags.get(str(s)) else np.nan for s in pre.source_id]
pre["overlap_any_prior"]=[bool(r.skydex_hit_5as) or (np.isfinite(r.known_min_sep_as) and r.known_min_sep_as<2.0) or any(str(r.source_id) in v for v in sid_overlap.values() if isinstance(v,list)) for _,r in pre.iterrows()]
claimed=pre[~pre.overlap_any_prior].copy().sort_values("roman_mag_f146")
print("claimed nonoverlap",len(claimed),flush=True)
summ["claimed_nonoverlap"]=int(len(claimed))
claimed.to_csv(os.path.join(W,"claimed_nonoverlap.csv"),index=False)
pre.to_csv(os.path.join(W,"novelty_pre.csv"),index=False)
# SIMBAD / NED canary-gated cones (cap 30 brightest claimed)
def tap_cosmart(endpoint,adql):
    r=requests.post(endpoint,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers={"User-Agent":"sky-gaiadr4m13spec/1.0"},timeout=180)
    t=r.text
    if r.status_code!=200 or t.lstrip().lower().startswith(("<!doctype","<html")): raise RuntimeError(f"status {r.status_code} {t[:80]!r}")
    return pd.read_csv(io.StringIO(t))
far=claimed.head(30)
for svc,ep,idcol in [("SIMBAD","https://simbad.cfa.harvard.edu/simbad/sim-tap/sync","main_id"),("NED","https://ned.ipac.caltech.edu/tap/sync","object_name")]:
    status="NOT_CHECKED"; rows=[]
    try:
        can=tap_cosmart(ep,f"SELECT TOP 5 {idcol} FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{C_RA},{C_DEC},0.02))=1")
        if len(can)<1: raise RuntimeError("canary empty")
        status="canary PASS"
        for _,r in far.iterrows():
            time.sleep(0.6)
            try:
                d=tap_cosmart(ep,f"SELECT TOP 5 {idcol},ra,dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{2/3600}))=1")
                rows.append({"source_id":str(r.source_id),"n_hits":int(len(d)),"hits":d.head(3).to_dict("records")})
            except Exception as e:
                rows.append({"source_id":str(r.source_id),"n_hits":"NOT_CHECKED","err":str(e)[:120]})
    except Exception as e:
        status=f"NOT_CHECKED ({str(e)[:160]})"
    summ[f"{svc}_status"]=status
    pd.DataFrame(rows).to_csv(os.path.join(W,f"{svc.lower()}_claimed.csv"),index=False)
    print(svc,status,"rows",len(rows),flush=True)
json.dump(summ,open(os.path.join(W,"novelty_summary.json"),"w"),indent=1,default=str)
print(json.dumps(summ,indent=1,default=str),flush=True)
