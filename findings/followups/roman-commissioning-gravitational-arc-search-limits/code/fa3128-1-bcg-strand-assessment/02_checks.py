import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time
import numpy as np, pandas as pd, requests

UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
SIM="https://simbad.harvard.edu/simbad/sim-tap/sync"
NED="https://ned.ipac.caltech.edu/tap/sync"
RA0,DEC0=52.7352,-52.4706
OUT="work/muse_bcglens/results"
log=[]
def tap(url,q,timeout=180):
    r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=timeout)
    if r.status_code!=200 or r.text.lstrip().startswith("<"):
        raise IOError("HTTP %s %s"%(r.status_code,r.text[:300]))
    return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
def sim(q):
    return tap(SIM,q)
def ned(q):
    return tap(NED,q)

files={}
# --- must-return controls: name queries ---
name_queries_sim=[
 ("SPT-CL J0330-5228","SELECT TOP 50 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE main_id LIKE '%SPT-CL J0330%'"),
 ("ACT-CL J0330.9-5228","SELECT TOP 50 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE main_id LIKE '%ACT-CL J0330%'"),
 ("Abell 3128","SELECT TOP 50 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE main_id LIKE '%Abell 3128%'"),
 ("BCG SPT","SELECT TOP 50 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE main_id LIKE '%SPT-CL J0330-5228 BCG%'"),
]
sim_ok=False
for tag,q in name_queries_sim:
    try:
        d=sim(q); time.sleep(0.5)
        log.append("SIMBAD name '%s': %d rows"%(tag,len(d)))
        if len(d)>0: sim_ok=True
        print(tag,len(d),flush=True); print(d.to_string(),flush=True)
        files["simbad_name_"+tag.replace(" ","_").replace(".","p")]=d
    except Exception as e:
        log.append("SIMBAD name '%s': FAILED %s -> service order matters"%(tag,repr(e)[:200])); print(tag,"FAIL",e,flush=True)
log.append("SIMBAD control verdict: %s"%("OK (name rows returned)" if sim_ok else "FAILED -> SIMBAD NOT CHECKED"))

name_queries_ned=[
 ("SPT-CL J0330-5228","SELECT TOP 50 prefname, ra, dec, prefphytype, z, zunc, zflag FROM NEDTAP.objdir WHERE prefname LIKE '%SPT-CL J0330%'"),
 ("ACT-CL J0330.9-5228","SELECT TOP 50 prefname, ra, dec, prefphytype, z, zunc, zflag FROM NEDTAP.objdir WHERE prefname LIKE '%ACT-CL J0330%'"),
 ("Abell 3128","SELECT TOP 50 prefname, ra, dec, prefphytype, z, zunc, zflag FROM NEDTAP.objdir WHERE prefname LIKE '%Abell 3128%'"),
]
ned_ok=False
for tag,q in name_queries_ned:
    try:
        d=ned(q); time.sleep(0.5)
        log.append("NED name '%s': %d rows"%(tag,len(d)))
        if len(d)>0: ned_ok=True
        print("NED",tag,len(d),flush=True); print(d.to_string(),flush=True)
        files["ned_name_"+tag.replace(" ","_").replace(".","p")]=d
    except Exception as e:
        log.append("NED name '%s': FAILED %s"%(tag,repr(e)[:200])); print("NED",tag,"FAIL",e,flush=True)
log.append("NED control verdict: %s"%("OK (name rows returned)" if ned_ok else "FAILED -> NED NOT CHECKED"))

# --- cones (only trusted if control passed; still run and record) ---
def sim_cone(ra,dec,rad,tag):
    q=("SELECT TOP 1000 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE "
       "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600.0))
    try:
        d=sim(q); time.sleep(0.5)
        d["sep_as"]=np.hypot((d.ra.values-ra)*np.cos(np.radians(dec)),d.dec.values-dec)*3600
        d=d.sort_values("sep_as")
        files[tag]=d; log.append("SIMBAD cone %s (%s,%.1fas): %d rows"%(tag,ra,rad,len(d)))
        print(tag,len(d),flush=True); print(d.head(40).to_string(),flush=True)
        return d
    except Exception as e:
        log.append("SIMBAD cone %s FAILED %s"%(tag,repr(e)[:200])); print(tag,"FAIL",e,flush=True); return None
def ned_cone(ra,dec,rad,tag):
    q=("SELECT TOP 1000 prefname, ra, dec, prefphytype, z, zunc, zflag FROM NEDTAP.objdir WHERE "
       "CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600.0))
    try:
        d=ned(q); time.sleep(0.5)
        if len(d):
            d["sep_as"]=np.hypot((d.ra.values-ra)*np.cos(np.radians(dec)),d.dec.values-dec)*3600
            d=d.sort_values("sep_as")
        files[tag]=d; log.append("NED cone %s (%s,%.1fas): %d rows"%(tag,ra,rad,len(d)))
        print(tag,len(d),flush=True); print(d.head(40).to_string(),flush=True)
        return d
    except Exception as e:
        log.append("NED cone %s FAILED %s"%(tag,repr(e)[:200])); print(tag,"FAIL",e,flush=True); return None

sim_cone(RA0,DEC0,30,"simbad_cone_strand30")
sim_cone(RA0,DEC0,120,"simbad_cone_strand120")
ned_cone(RA0,DEC0,30,"ned_cone_strand30")
ned_cone(RA0,DEC0,120,"ned_cone_strand120")
# Abell centre cone as extra must-return (rows expected)
sim_cone(52.7347,-52.4720,600,"simbad_cone_abell600_control")
ned_cone(52.7347,-52.4720,600,"ned_cone_abell600_control")

for k,d in files.items():
    d.to_csv(f"{OUT}/{k}.csv",index=False)
open(f"{OUT}/02_checks_log.txt","w").write("2026-12-12 muse_bcglens catalogue checks\n"+"\n".join(log)+"\n")
print("\n".join(log)); print("DONE")
