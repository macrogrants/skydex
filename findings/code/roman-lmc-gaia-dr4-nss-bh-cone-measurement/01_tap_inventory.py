import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# STEP-ZERO inventory extension ONLY. Reuse muse_gaia4nss cached inventory read-only for
# bh/nss_two_body/supp/masses/multiple/exoplanet (schema+counts+TOP5, refuted/ctrl logs).
# New small TAP queries here: columns+global counts for remaining NSS/RV/resolved tables
# present in cached schema_tables list, gaia_source columns, BH all-rows (n=126 global, filtered later),
# and must-return canaries (BH TOP1 by-id + 1=CONTAINS cone roundtrip, coords from gaia4nss cache).
# NO LMC cone counts on NSS tables in this script.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4nsslmc/raw"); os.makedirs(RAW,exist_ok=True)
CACHE=os.path.join(ROOT,"work/muse_gaia4nss/raw")
LOG=os.path.join(RAW,"inventory_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4nsslmc/1.0 public-data research read-only TAP"}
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
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns))[:300])); return df,"OK"
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE tries=%d timeout=%ds :: %s"%(tries,timeout,last)); return None,"UNAVAILABLE: "+last
results={}
# --- cached reuse (read-only, no re-query) ---
for fn in ["schema_tables_gaiadr4_nss.csv","inventory_summary.json"]:
    p=os.path.join(CACHE,fn); log("cached reuse %s exists=%s size=%d"%(fn,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else -1))
inv=json.load(open(os.path.join(CACHE,"inventory_summary.json")))
results["cached_gaia4nss"]={k:{"count":v.get("count"),"present":v.get("present_in_schema")} for k,v in inv.items() if isinstance(v,dict)}
schema=pd.read_csv(os.path.join(CACHE,"schema_tables_gaiadr4_nss.csv"))
names=[str(x) for x in schema.table_name.values]
extra=["rvs_two_body_orbit","rv_combined_orbital_solutions","rv_constrained_single_systems","rv_constrained_multiple_systems","nss_resolved_pair","nss_resolved_pair_supp","resolved_pair_orbit","nss_multiple_orbits_supp","nss_masses_supp","nss_acceleration_astro","nss_acceleration_astro_supp","nss_non_linear_spectro","nss_vim_fl","nss_multiplicity","lmc_smc_members","binary_systems_dummy"]
for short in extra:
    t="gaiadr4."+short; present=t in names
    results[short]={"present_in_cached_schema":present}
    if not present: continue
    d,st=tap("schema_columns_"+short,"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name="+Q+t+Q+" ORDER BY column_name")
    results[short]["columns_status"]=st
    if d is not None: results[short]["columns"]=list(d.column_name.values)
    d,st=tap("count_"+short,"SELECT COUNT(*) AS n FROM "+t)
    results[short]["count_status"]=st
    if d is not None and len(d): results[short]["count"]=int(d.iloc[0,0])
# gaia_source columns (small)
d,st=tap("schema_columns_gaia_source","SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name="+Q+"gaiadr4.gaia_source"+Q+" ORDER BY column_name")
results["gaia_source_columns_status"]=st
if d is not None: results["gaia_source_columns"]=list(d.column_name.values)
# BH all rows minimal cols (global n=126 per cache; LMC filter deferred until after RULES freeze)
bhcols="source_id,gaia_black_hole_candidate_id,confidence_level,refute_reason,solution_type,subtype,ra,dec,parallax,pmra,pmdec,period,eccentricity,inclination,semi_major_axis,mass_function_astro,mass_function_spectro,m1,m1_lower,m1_upper,m2,m2_lower,m2_upper,fluxratio,phot_g_mean_mag,bp_rp"
d,st=tap("bh_all_minimal","SELECT "+bhcols+" FROM gaiadr4.bh_two_body_orbit")
results["bh_all_status"]=st; results["bh_all_n"]=(0 if d is None else len(d))
# canaries from cached TOP1
top=pd.read_csv(os.path.join(CACHE,"top5b_bh_two_body_orbit.csv"))
bh_id=int(top.source_id.iloc[0]); bh_ra=float(top.ra.iloc[0]); bh_dec=float(top.dec.iloc[0])
d,st=tap("ctrl_bh_byid_lmc","SELECT source_id,gaia_black_hole_candidate_id,ra,dec FROM gaiadr4.bh_two_body_orbit WHERE source_id=%d"%bh_id)
results["canary_bh_byid_pass"]=bool(d is not None and len(d)>=1 and int(d.source_id.iloc[0])==bh_id)
cone="1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",%.6f,%.6f,0.02))"%(bh_ra,bh_dec)
d,st=tap("ctrl_bh_cone_lmc","SELECT source_id,ra,dec FROM gaiadr4.bh_two_body_orbit WHERE "+cone)
results["canary_bh_cone_pass"]=bool(d is not None and len(d)>=1)
results["canary_status"]=st
with open(os.path.join(RAW,"inventory_summary.json"),"w") as f: json.dump(results,f,indent=1,default=str)
log("INVENTORY DONE "+json.dumps({k:results[k].get("count") if isinstance(results.get(k),dict) else results.get(k) for k in results},default=str)[:2000])
print("DONE01 inventory (no LMC cone counts)")
