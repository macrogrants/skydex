import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Amendment A1: nss_masses(+supp) by source_id for cone source_ids. Cached.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4nsslmc/raw")
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4nsslmc/1.0 public-data research read-only TAP"}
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
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE :: %s"%last); return None
ids=set()
for fn in ["cone_nss_two_body_orbit","cone_nss_two_body_orbit_supp","cone_nss_multiple_orbits","cone_nss_multiple_orbits_supp","cone_rvs_two_body_orbit_join"]:
    d=pd.read_csv(os.path.join(RAW,fn+".csv"))
    if len(d) and "source_id" in d.columns: ids.update(int(x) for x in d.source_id.dropna().unique())
ids=sorted(ids); log("masses by source_id n_ids=%d"%len(ids))
summary={}
for tbl,tag in [("nss_masses","masses_src"),("nss_masses_supp","masses_supp_src")]:
    mf=[]
    for i in range(0,len(ids),200):
        batch=ids[i:i+200]
        adql="SELECT solution_id,source_id,m1,m1_lower,m1_upper,m2,m2_lower,m2_upper,fluxratio,fluxratio_lower,fluxratio_upper,combination_method,m1_ref,flag,exoplanet_candidate_hrd_proba,lowmass_candidate_hrd_proba FROM gaiadr4.%s WHERE source_id IN (%s)"%(tbl,",".join(str(x) for x in batch))
        d=tap("%s_byid_%04d"%(tag,i//200),adql)
        summary["%s_byid_%04d"%(tag,i//200)]=("UNAVAILABLE" if d is None else len(d))
        if d is not None and len(d): mf.append(d)
    if mf:
        mm=pd.concat(mf,ignore_index=True)
        mm.to_csv(os.path.join(RAW,tag+"_byid_all.csv"),index=False); summary[tag+"_byid_all"]=len(mm)
        log("%s combined rows=%d unique_source=%d unique_solution=%d"%(tag,len(mm),mm.source_id.nunique(),mm.solution_id.nunique() if "solution_id" in mm else -1))
    else:
        summary[tag+"_byid_all"]=0; log(tag+" no rows returned")
with open(os.path.join(RAW,"masses_summary.json"),"w") as f: json.dump(summary,f,indent=1,default=str)
print("DONE02b",summary)
