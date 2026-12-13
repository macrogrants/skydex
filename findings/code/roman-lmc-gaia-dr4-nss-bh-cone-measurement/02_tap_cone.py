import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Cone queries per FROZEN RULES.md (2026-12-13). Minimal cols, cache ADQL+CSV+log.
# Stage A direct cones (main + shifted dec+1), rvs join cone; Stage B all-rows small tables;
# Stage C gaia_source by-id for cone source_ids + RV-small ids; Stage D nss_masses by solution_id.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4nsslmc"); RAW=os.path.join(W,"raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4nsslmc/1.0 public-data research read-only TAP"}
Q=chr(39)
RA0,DEC0,RAD=80.282573,-69.482153,0.65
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
    log(name+" UNAVAILABLE tries=%d timeout=%ds :: %s"%(tries,timeout,last)); return None
def cone(ra,dec,rad=RAD):
    return "1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",%.6f,%.6f,%r))"%(ra,dec,rad)
summary={}
# Stage A
cols2="source_id,solution_id,solution_type,subtype,ra,dec,parallax,pmra,pmdec,period,eccentricity,inclination,semi_major_axis,semi_amplitude_primary,semi_amplitude_secondary,mass_function,mass_ratio,g_luminosity_ratio,center_of_mass_velocity,significance,rv_used,temperature_primary"
colsm="source_id,solution_id,solution_type,subtype,ra,dec,parallax,pmra,pmdec,period,period2,eccentricity,eccentricity2,semi_major_axis,semi_major_axis2,semi_amplitude_primary,semi_amplitude_primary2,mass_function,significance"
jobs=[
 ("cone_nss_two_body_orbit","SELECT "+cols2+" FROM gaiadr4.nss_two_body_orbit WHERE "+cone(RA0,DEC0)),
 ("cone_nss_two_body_orbit_supp","SELECT "+cols2+" FROM gaiadr4.nss_two_body_orbit_supp WHERE "+cone(RA0,DEC0)),
 ("cone_nss_multiple_orbits","SELECT "+colsm+" FROM gaiadr4.nss_multiple_orbits WHERE "+cone(RA0,DEC0)),
 ("cone_nss_multiple_orbits_supp","SELECT "+colsm+" FROM gaiadr4.nss_multiple_orbits_supp WHERE "+cone(RA0,DEC0)),
 ("shift_nss_two_body_orbit","SELECT "+cols2+" FROM gaiadr4.nss_two_body_orbit WHERE "+cone(RA0,DEC0+1.0)),
 ("shift_nss_two_body_orbit_supp","SELECT "+cols2+" FROM gaiadr4.nss_two_body_orbit_supp WHERE "+cone(RA0,DEC0+1.0)),
 ("shift_nss_multiple_orbits","SELECT "+colsm+" FROM gaiadr4.nss_multiple_orbits WHERE "+cone(RA0,DEC0+1.0)),
 ("shift_nss_multiple_orbits_supp","SELECT "+colsm+" FROM gaiadr4.nss_multiple_orbits_supp WHERE "+cone(RA0,DEC0+1.0)),
]
rvjoin=("SELECT r.source_id,r.solution_id,r.period,r.eccentricity,r.inclination,r.semi_amplitude_primary,r.center_of_mass_velocity,"
 "g.ra AS gaia_ra,g.dec AS gaia_dec,g.pmra AS gaia_pmra,g.pmdec AS gaia_pmdec,g.ref_epoch,g.phot_g_mean_mag,g.bp_rp,g.parallax AS gaia_parallax "
 "FROM gaiadr4.rvs_two_body_orbit r JOIN gaiadr4.gaia_source g ON r.source_id=g.source_id "
 "WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",%.6f,%.6f,%r))"%(RA0,DEC0,RAD))
rvjoin_sh=("SELECT r.source_id,r.solution_id,r.period,r.eccentricity,r.inclination,r.semi_amplitude_primary,r.center_of_mass_velocity,"
 "g.ra AS gaia_ra,g.dec AS gaia_dec,g.pmra AS gaia_pmra,g.pmdec AS gaia_pmdec,g.ref_epoch,g.phot_g_mean_mag,g.bp_rp,g.parallax AS gaia_parallax "
 "FROM gaiadr4.rvs_two_body_orbit r JOIN gaiadr4.gaia_source g ON r.source_id=g.source_id "
 "WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",g.ra,g.dec),CIRCLE("+Q+"ICRS"+Q+",%.6f,%.6f,%r))"%(RA0,DEC0+1.0,RAD))
jobs+=[("cone_rvs_two_body_orbit_join",rvjoin),("shift_rvs_two_body_orbit_join",rvjoin_sh)]
frames={}
for name,adql in jobs:
    d=tap(name,adql); summary[name]=("UNAVAILABLE" if d is None else len(d)); frames[name]=d
# Stage B all-rows small
small=[
 ("rv_combined_all","SELECT source_id,source_name,period1,period2,parallax,pmra,pmdec FROM gaiadr4.rv_combined_orbital_solutions"),
 ("rv_constrained_single_all","SELECT source_id,source_name,solution_type,period,parallax,pmra,pmdec,m1,m2_lower,m_plan_rv,m_star_rv,n_plan FROM gaiadr4.rv_constrained_single_systems"),
 ("rv_constrained_multiple_all","SELECT source_id,source_name,solution_type,period1,period2,parallax,pmra,pmdec,m_plan_rv1,m_plan_rv2,m_star_rv FROM gaiadr4.rv_constrained_multiple_systems"),
 ("resolved_pair_orbit_all","SELECT source_id,source_id_secondary,ra,dec,parallax,pmra,pmdec,period,mass_primary,mass_secondary,mass_ratio,semi_major_axis,phot_g_mag_primary,phot_g_mag_secondary,flag FROM gaiadr4.resolved_pair_orbit"),
]
for name,adql in small:
    d=tap(name,adql); summary[name]=("UNAVAILABLE" if d is None else len(d)); frames[name]=d
# Stage C gaia_source by source_id for cone union + RVsmall ids (batches of 200)
ids=set()
for k in ["cone_nss_two_body_orbit","cone_nss_two_body_orbit_supp","cone_nss_multiple_orbits","cone_nss_multiple_orbits_supp","cone_rvs_two_body_orbit_join"]:
    d=frames.get(k)
    if d is not None and len(d) and "source_id" in d.columns: ids.update(int(x) for x in d.source_id.dropna().unique())
for k in ["rv_combined_all","rv_constrained_single_all","rv_constrained_multiple_all"]:
    d=frames.get(k)
    if d is not None and len(d): ids.update(int(x) for x in d.source_id.dropna().unique())
# BH all ids too (126) for phot/ref_epoch completeness
try:
    bh=pd.read_csv(os.path.join(RAW,"bh_all_minimal.csv")); ids.update(int(x) for x in bh.source_id.dropna().unique())
except Exception as e: log("bh ids read fail %r"%e)
ids=sorted(ids); log("gaia_source byid union n_ids=%d"%len(ids))
gs_frames=[]
for i in range(0,len(ids),200):
    batch=ids[i:i+200]
    adql="SELECT source_id,ra,dec,pmra,pmdec,ref_epoch,parallax,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr4.gaia_source WHERE source_id IN ("+",".join(str(x) for x in batch)+")"
    d=tap("gaia_source_byid_%04d"%(i//200),adql)
    summary["gaia_source_byid_%04d"%(i//200)]=("UNAVAILABLE" if d is None else len(d))
    if d is not None: gs_frames.append(d)
if gs_frames:
    gs=pd.concat(gs_frames,ignore_index=True).drop_duplicates("source_id",keep="first")
    gs.to_csv(os.path.join(RAW,"gaia_source_byid_all.csv"),index=False); summary["gaia_source_byid_all"]=len(gs)
    if "ref_epoch" in gs.columns: log("ref_epoch unique sample=%s"%sorted([float(x) for x in gs.ref_epoch.dropna().unique()])[:10])
# Stage D masses by solution_id for PRIMARY cone rows (batches 200)
sol=set()
for k in ["cone_nss_two_body_orbit","cone_nss_two_body_orbit_supp","cone_nss_multiple_orbits","cone_nss_multiple_orbits_supp"]:
    d=frames.get(k)
    if d is not None and len(d) and "solution_id" in d.columns: sol.update(int(x) for x in d.solution_id.dropna().unique())
sol=sorted(sol); log("nss_masses solution_id union n=%d"%len(sol))
for tbl,tag in [("nss_masses","masses"),("nss_masses_supp","masses_supp")]:
    mf=[]
    for i in range(0,len(sol),200):
        batch=sol[i:i+200]
        adql="SELECT solution_id,source_id,m1,m1_lower,m1_upper,m2,m2_lower,m2_upper,fluxratio,fluxratio_lower,fluxratio_upper,combination_method,m1_ref,flag,exoplanet_candidate_hrd_proba,lowmass_candidate_hrd_proba FROM gaiadr4.%s WHERE solution_id IN (%s)"%(tbl,",".join(str(x) for x in batch))
        d=tap("%s_byid_%04d"%(tag,i//200),adql)
        summary["%s_byid_%04d"%(tag,i//200)]=("UNAVAILABLE" if d is None else len(d))
        if d is not None: mf.append(d)
    if mf:
        mm=pd.concat(mf,ignore_index=True).drop_duplicates("solution_id",keep="first")
        mm.to_csv(os.path.join(RAW,tag+"_byid_all.csv"),index=False); summary[tag+"_byid_all"]=len(mm)
    else:
        summary[tag+"_byid_all"]="UNAVAILABLE"
with open(os.path.join(RAW,"cone_summary.json"),"w") as f: json.dump(summary,f,indent=1,default=str)
log("CONE DONE "+json.dumps(summary,default=str)[:3000])
print("DONE02")
