import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# gaia_source by-id for main-box union source_ids (+BH in main box from cache); nss_masses(+supp) by source_id for main-box ids.
# BH ids in box computed locally from cached bh_all.csv (no query for BH table itself).
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RAW=os.path.join(W,"raw")
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4bulgenss/1.0 public-data research read-only TAP"}
RA1,RA2,DEC1,DEC2=264.20,269.70,-31.70,-26.70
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
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str,"solution_id":str}); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE :: %s"%last); return None
ids=set()
for fn in ["cone_nss_two_body_orbit_main.csv","cone_nss_two_body_orbit_supp_main.csv","cone_nss_multiple_orbits_main.csv","cone_nss_multiple_orbits_supp_main.csv","cone_rvs_two_body_orbit_join_main.csv"]:
    p=os.path.join(RAW,fn)
    if os.path.exists(p):
        d=pd.read_csv(p,dtype={"source_id":str})
        if len(d): ids.update(str(x) for x in d.source_id.dropna().unique())
    else: log("MISSING "+fn)
bh=pd.read_csv(os.path.join(ROOT,"work/muse_gaia4nss/raw/bh_all.csv"),dtype={"source_id":str})
inbox=bh[(bh.ra>=RA1)&(bh.ra<=RA2)&(bh.dec>=DEC1)&(bh.dec<=DEC2)]
log("BH cached in main box n=%d"%len(inbox))
ids_main=set(ids); ids_main.update(str(x) for x in inbox.source_id.dropna().unique())
# gaia_source also for shifted-box union ids (Amendment A1: shifted rvs rows take positions from gaia_source)
ids=set(ids_main)
for fn in ["shift_nss_two_body_orbit_shift.csv","shift_nss_two_body_orbit_supp_shift.csv","shift_nss_multiple_orbits_shift.csv","shift_nss_multiple_orbits_supp_shift.csv","shift_rvs_two_body_orbit_join_shift.csv"]:
    p=os.path.join(RAW,fn)
    if os.path.exists(p):
        d=pd.read_csv(p,dtype={"source_id":str})
        if len(d): ids.update(str(x) for x in d.source_id.dropna().unique())
ids_main=sorted(ids_main)
ids=sorted(ids); log("gaia_source byid union (main+shifted) n_ids=%d; main-only (masses) n_ids=%d"%(len(ids),len(ids_main)))
summary={}
gs=[]
for i in range(0,len(ids),200):
    batch=ids[i:i+200]
    adql="SELECT source_id,ra,dec,pmra,pmdec,ref_epoch,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe FROM gaiadr4.gaia_source WHERE source_id IN ("+",".join(batch)+")"
    d=tap("gaia_source_byid_%04d"%(i//200),adql)
    summary["gaia_source_byid_%04d"%(i//200)]=("UNAVAILABLE" if d is None else int(len(d)))
    if d is not None and len(d): gs.append(d)
if gs:
    g=pd.concat(gs,ignore_index=True).drop_duplicates("source_id",keep="first")
    g.to_csv(os.path.join(RAW,"gaia_source_byid_all.csv"),index=False); summary["gaia_source_byid_all"]=int(len(g))
    if "ref_epoch" in g.columns: log("ref_epoch unique=%s"%sorted([float(x) for x in g.ref_epoch.dropna().unique()])[:10])
for tbl,tag in [("nss_masses","masses_src"),("nss_masses_supp","masses_supp_src")]:
    mf=[]
    for i in range(0,len(ids_main),200):
        batch=ids_main[i:i+200]
        adql="SELECT solution_id,source_id,m1,m1_lower,m1_upper,m2,m2_lower,m2_upper,fluxratio,fluxratio_lower,fluxratio_upper,combination_method,m1_ref,flag,exoplanet_candidate_hrd_proba,lowmass_candidate_hrd_proba FROM gaiadr4.%s WHERE source_id IN (%s)"%(tbl,",".join(batch))
        d=tap("%s_byid_%04d"%(tag,i//200),adql)
        summary["%s_byid_%04d"%(tag,i//200)]=("UNAVAILABLE" if d is None else int(len(d)))
        if d is not None and len(d): mf.append(d)
    if mf:
        mm=pd.concat(mf,ignore_index=True)
        mm.to_csv(os.path.join(RAW,tag+"_byid_all.csv"),index=False); summary[tag+"_byid_all"]=int(len(mm))
        log("%s rows=%d unique_source=%d"%(tag,len(mm),mm.source_id.nunique()))
    else:
        summary[tag+"_byid_all"]=0; log(tag+" no rows")
json.dump(summary,open(os.path.join(RAW,"byid_summary.json"),"w"),indent=1,default=str)
print("DONE02b",summary)
