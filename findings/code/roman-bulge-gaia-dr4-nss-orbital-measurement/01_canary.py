import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Canary BEFORE any bulge box query (FROZEN RULES): BH TOP1 by-id + 1=CONTAINS cone (own queries, cached).
# Also verifies read-only caches reused (gaia4nss inventory + bh_all.csv 126 rows; LMC rvs/multiple_supp counts).
# NO bulge NSS counts in this script.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RAW=os.path.join(W,"raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"canary_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4bulgenss/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def tap(name,adql,tries=3,timeout=120):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:250]); log(name+" att%d "%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str}); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE tries=%d timeout=%ds :: %s"%(tries,timeout,last)); return None
res={}
CACHE=os.path.join(ROOT,"work/muse_gaia4nss/raw"); LMCC=os.path.join(ROOT,"work/muse_gaiadr4nsslmc/raw")
for fn in ["inventory_summary.json","schema_tables_gaiadr4_nss.csv","bh_all.csv","top5b_bh_two_body_orbit.csv","controls_log.txt"]:
    p=os.path.join(CACHE,fn); log("cached gaia4nss %s exists=%s size=%d"%(fn,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else -1))
for fn in ["count_rvs_two_body_orbit.csv","count_nss_multiple_orbits_supp.csv","count_nss_masses_supp.csv","schema_columns_rvs_two_body_orbit.csv"]:
    p=os.path.join(LMCC,fn); log("cached lmc %s exists=%s size=%d"%(fn,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else -1))
inv=json.load(open(os.path.join(CACHE,"inventory_summary.json")))
res["cached_counts"]={k:v.get("count") for k,v in inv.items() if isinstance(v,dict) and "count" in v}
log("cached global counts %s"%json.dumps(res["cached_counts"],default=str))
bh=pd.read_csv(os.path.join(CACHE,"bh_all.csv"),dtype={"source_id":str})
res["bh_all_cached_rows"]=int(len(bh)); log("bh_all cached rows=%d cols_ok=%s"%(len(bh),all(c in bh.columns for c in ["source_id","ra","dec","pmra","pmdec","phot_g_mean_mag","bp_rp","fluxratio","confidence_level","refute_reason"])))
top=pd.read_csv(os.path.join(CACHE,"top5b_bh_two_body_orbit.csv"),dtype={"source_id":str})
bh_id=str(top.source_id.iloc[0]); bh_ra=float(top.ra.iloc[0]); bh_dec=float(top.dec.iloc[0])
log("BH TOP1 cached sid=%s ra=%.6f dec=%.6f name=%s"%(bh_id,bh_ra,bh_dec,top.gaia_black_hole_candidate_id.iloc[0] if "gaia_black_hole_candidate_id" in top.columns else "?"))
d=tap("ctrl_bh_byid","SELECT source_id,gaia_black_hole_candidate_id,ra,dec FROM gaiadr4.bh_two_body_orbit WHERE source_id=%s"%bh_id)
res["canary_bh_byid_pass"]=bool(d is not None and len(d)>=1 and str(d.source_id.iloc[0])==bh_id)
cone="1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",%.6f,%.6f,0.02))"%(bh_ra,bh_dec)
d=tap("ctrl_bh_cone","SELECT source_id,ra,dec FROM gaiadr4.bh_two_body_orbit WHERE "+cone)
res["canary_bh_cone_pass"]=bool(d is not None and len(d)>=1)
# small bulge box-strip mechanics canary: tiny sub-box of main box, nss_two_body_orbit, TOP 5 (mechanics only; count is a canary not a survey count)
d=tap("canary_bulge_tinybox","SELECT TOP 5 source_id,ra,dec,pmra,pmdec,solution_type FROM gaiadr4.nss_two_body_orbit WHERE ra BETWEEN 266.9 AND 267.1 AND dec BETWEEN -29.4 AND -29.2")
res["canary_tinybox_n"]=None if d is None else int(len(d))
res["canary_tinybox_pass"]=bool(d is not None and len(d)>0)
json.dump(res,open(os.path.join(RAW,"canary_summary.json"),"w"),indent=1,default=str)
log("CANARY DONE "+json.dumps(res,default=str)[:2000])
print("DONE01")
