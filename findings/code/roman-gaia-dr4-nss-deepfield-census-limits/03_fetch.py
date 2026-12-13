import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fetch frozen lists (RULES.md 2026-12-13T05:30Z): BH all, EXO joined all,
# NSS2/NSS2S/NSSM per-field boxes in 0.5-deg Dec strips (chunking only).
# Sequential, generic UA, BH/EXO timeout=120s/attempt x3; NSS box timeout=180s/attempt x3.
# UNAVAILABLE cells recorded, never silently reformulated.
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4nss/raw"); LOG=os.path.join(RAW,"fetch_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4nss/1.0 public-data research read-only TAP"}
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def tap(name,adql,tries=3,timeout=120):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="2000000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:200]); log(name+" att%d "%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            log("%s OK n=%d cols=%d"%(name,len(df),len(df.columns))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE timeout=%ds tries=%d :: %s"%(timeout,tries,last)); return None

summary={}
# BH all 126
d=tap("bh_all","SELECT * FROM gaiadr4.bh_two_body_orbit",timeout=120)
if d is not None: d.to_csv(os.path.join(RAW,"bh_all.csv"),index=False)
summary["bh_all"]= None if d is None else len(d)
# EXO joined all
cols_e="e.source_id,e.gaia_candidate_id,e.gaia_confirmed_id,e.known_system,e.origin,e.solution_type,e.comments"
cols_g="g.ra,g.dec,g.pmra,g.pmdec,g.ref_epoch,g.parallax,g.parallax_error,g.phot_g_mean_mag,g.bp_rp,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.ruwe"
d=tap("exo_joined_all","SELECT %s,%s FROM gaiadr4.gaia_exoplanet_candidates e JOIN gaiadr4.gaia_source g ON e.source_id=g.source_id"%(cols_e,cols_g),timeout=120)
if d is not None: d.to_csv(os.path.join(RAW,"exo_joined_all.csv"),index=False)
summary["exo_joined_all"]= None if d is None else len(d)

BOXES={"1049":(149.58,150.91,1.61,2.94),"1062":(57.98,59.81,-49.93,-48.71),"1084":(261.07,267.35,72.27,73.91)}
BASE="source_id,solution_id,solution_type,subtype,ra,dec,pmra,pmdec,parallax,period,eccentricity,mass_function,significance,gof"
TABLES={"nss2":("gaiadr4.nss_two_body_orbit",BASE),
        "nss2s":("gaiadr4.nss_two_body_orbit_supp",BASE),
        "nssm":("gaiadr4.nss_multiple_orbits",BASE+",period2")}
for key,(table,cols) in TABLES.items():
    for prog,(ra1,ra2,dec1,dec2) in BOXES.items():
        parts=[]; ok=True
        edges=[]; x=dec1
        while x<dec2-1e-9: edges.append((x,min(x+0.5,dec2))); x+=0.5
        for lo,hi in edges:
            name="%s_%s_dec%.2f"%(key,prog,lo)
            q=("SELECT %s FROM %s WHERE ra BETWEEN %r AND %r AND dec BETWEEN %r AND %r"%(cols,table,ra1,ra2,lo,hi))
            d=tap(name,q,timeout=180)
            if d is None: ok=False; continue
            parts.append(d)
        if parts:
            allp=pd.concat(parts,ignore_index=True)
            allp.to_csv(os.path.join(RAW,"%s_%s.csv"%(key,prog)),index=False)
            log("%s %s TOTAL n=%d ok_strips=%s"%(key,prog,len(allp),ok))
            summary["%s_%s"%(key,prog)]={"n":len(allp),"all_strips_ok":ok}
        else:
            summary["%s_%s"%(key,prog)]={"n":None,"all_strips_ok":False}; log("%s %s NO STRIPS OK"%(key,prog))
with open(os.path.join(RAW,"fetch_summary.json"),"w") as f: json.dump(summary,f,indent=1,default=str)
log("FETCH DONE "+json.dumps(summary,default=str))
print(json.dumps(summary,indent=1,default=str))
