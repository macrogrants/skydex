import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Amendment A1 fallback: rvs_two_body_orbit by source_id IN (direct-box union ids), main and shifted separately.
# Server-side rvs JOIN gaia_source box strips returned HTTP 408 (job timeout/aborted) on 3 strips x 3 attempts
# (02_tap_box.py killed there; direct tables already complete). This fetch targets only source_ids already in the
# direct orbital tables (+BH in box for main). rvs-only sources not in any direct table: NOT CHECKED (stated).
# Output files keep the cone_/shift_ names expected by 03_match.py; gaia_ra etc. are filled in 03 from the
# gaia_source by-id map (02b), so this script stores raw rvs columns only.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RAW=os.path.join(W,"raw")
LOG=os.path.join(RAW,"rvs_byid_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4bulgenss/1.0 public-data research read-only TAP"}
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
def ids_from(files):
    s=set()
    for fn in files:
        p=os.path.join(RAW,fn)
        if os.path.exists(p):
            d=pd.read_csv(p,dtype={"source_id":str})
            if len(d): s.update(str(x) for x in d.source_id.dropna().unique())
        else: log("MISSING "+fn)
    return sorted(s)
main_files=["cone_nss_two_body_orbit_main.csv","cone_nss_two_body_orbit_supp_main.csv","cone_nss_multiple_orbits_main.csv","cone_nss_multiple_orbits_supp_main.csv"]
shift_files=["shift_nss_two_body_orbit_shift.csv","shift_nss_two_body_orbit_supp_shift.csv","shift_nss_multiple_orbits_shift.csv","shift_nss_multiple_orbits_supp_shift.csv"]
bh=pd.read_csv(os.path.join(ROOT,"work/muse_gaia4nss/raw/bh_all.csv"),dtype={"source_id":str})
def inbox_ids(dec1,dec2):
    d=bh[(bh.ra>=264.20)&(bh.ra<=269.70)&(bh.dec>=dec1)&(bh.dec<=dec2)]
    return [str(x) for x in d.source_id.dropna().unique()]
summary={}
cols="source_id,solution_id,period,period_error,eccentricity,eccentricity_error,inclination,inclination_error,semi_amplitude_primary,semi_amplitude_primary_error,center_of_mass_velocity,center_of_mass_velocity_error,t_periastron,max_line_integral,rv_nb_combined_transits,rv_nb_deblended_transits"
for tag,files,dec1,dec2,outname in [("main",main_files,-31.70,-26.70,"cone_rvs_two_body_orbit_join_main.csv"),("shift",shift_files,-26.70,-21.70,"shift_rvs_two_body_orbit_join_shift.csv")]:
    ids=sorted(set(ids_from(files))|set(inbox_ids(dec1,dec2)))
    log("rvs byid %s union ids=%d"%(tag,len(ids)))
    parts=[]
    for i in range(0,len(ids),200):
        batch=ids[i:i+200]
        adql="SELECT %s FROM gaiadr4.rvs_two_body_orbit WHERE source_id IN (%s)"%(cols,",".join(batch))
        d=tap("rvs_byid_%s_%04d"%(tag,i//200),adql)
        summary["rvs_byid_%s_%04d"%(tag,i//200)]=("UNAVAILABLE" if d is None else int(len(d)))
        if d is not None and len(d): parts.append(d)
    if parts:
        mm=pd.concat(parts,ignore_index=True)
        mm.to_csv(os.path.join(RAW,outname),index=False); summary["rvs_%s_n"%tag]=int(len(mm)); summary["rvs_%s_unique"%tag]=int(mm.source_id.nunique())
    else:
        # still write an empty file with columns so downstream loaders behave
        pd.DataFrame(columns=cols.split(",")).to_csv(os.path.join(RAW,outname),index=False); summary["rvs_%s_n"%tag]=0
    log("rvs %s combined -> %s n=%s"%(tag,outname,summary.get("rvs_%s_n"%tag)))
# rebuild box_summary.json for direct tables (02 was killed during rvs strips; counts from combined files + log evidence)
box={}
for lab in ["nss_two_body_orbit","nss_two_body_orbit_supp","nss_multiple_orbits","nss_multiple_orbits_supp"]:
    for bname in ["main","shift"]:
        fn="%s_%s_%s.csv"%(("cone" if bname=="main" else "shift"),lab,bname)
        p=os.path.join(RAW,fn); n=-1
        if os.path.exists(p): n=int(sum(1 for _ in open(p))-1)
        # strip files present?
        import glob as _g
        ok=sorted(_g.glob(os.path.join(RAW,"%s_%s_dec*.csv"%(lab,bname))))
        box["%s_%s"%(lab,bname)]={"n":n,"strip_files":len(ok),"bad_strips":[]}
box["rvs_two_body_orbit_main"]={"n":summary.get("rvs_main_n"),"method":"by-source_id fallback (Amendment A1); server JOIN strips UNAVAILABLE HTTP408 on dec -31.70,-31.20,-30.70 x3 attempts, remaining strips not attempted (02 killed)","bad_strips":["-31.70","-31.20","-30.70"]}
box["rvs_two_body_orbit_shift"]={"n":summary.get("rvs_shift_n"),"method":"by-source_id fallback (Amendment A1)","bad_strips":[]}
json.dump(box,open(os.path.join(RAW,"box_summary.json"),"w"),indent=1,default=str)
json.dump(summary,open(os.path.join(RAW,"rvs_byid_summary.json"),"w"),indent=1,default=str)
print("DONE02c")
