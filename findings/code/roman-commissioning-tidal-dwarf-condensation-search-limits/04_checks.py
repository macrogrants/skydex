import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, subprocess, datetime, warnings
warnings.simplefilter("ignore")
import requests, pandas as pd, numpy as np
S=requests.Session()
S.headers["User-Agent"]="sky-research-client/1.0 (public-data research; read-only)"
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
NED="https://ned.ipac.caltech.edu/tap/sync"
R=10/3600.0
def q(adql,ep):
    try:
        r=S.post(ep,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql),timeout=90)
        if r.status_code==200 and not r.text.lstrip().startswith("<"):
            return pd.read_csv(io.StringIO(r.text))
    except Exception:
        return None
    return None
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log=["queries "+now+" UTC"]
qc="SELECT main_id, ra, dec, rvz_redshift FROM basic WHERE rvz_redshift > 6.3 AND CONTAINS(POINT(\x27ICRS\x27, ra, dec), CIRCLE(\x27ICRS\x27, 170.0062, 6.6901, 0.2)) = 1"
c=q(qc,EP); sim_ok=c is not None and len(c)>0
log.append("SIMBAD control ULAS z>6.3 rows=%s ok=%s"%((len(c) if c is not None else -1),sim_ok))
qc2="SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT(\x27J2000\x27, ra, dec), CIRCLE(\x27J2000\x27, 170.0062, 6.6901, 0.2)) = 1"
c2=q(qc2,NED); ned_ok=c2 is not None and len(c2)>0
log.append("NED control ULAS z>6.3 rows=%s ok=%s"%((len(c2) if c2 is not None else -1),ned_ok))
IN=pd.read_csv("work/muse_tidaldwarfs/inspected.csv")
rows=[]
for r in IN.itertuples():
    rec=dict(cand_id=r.cand_id,parent_id=r.parent_id,ra=float(r.ra),dec=float(r.dec))
    if sim_ok:
        qq="SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT(\x27ICRS\x27, ra, dec), CIRCLE(\x27ICRS\x27, %.6f, %.6f, %.6f)) = 1"%(r.ra,r.dec,R)
        d=q(qq,EP); time.sleep(0.3)
        if d is None: rec.update(simbad_status="NOT_CHECKED",simbad_n=-1,simbad_nearest="",simbad_sep=np.nan)
        elif len(d)==0: rec.update(simbad_status="ok",simbad_n=0,simbad_nearest="",simbad_sep=np.nan)
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.radians(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(simbad_status="ok",simbad_n=int(len(d)),simbad_nearest="%s(%s,z=%s)"%(d.main_id.iloc[j],d.otype.iloc[j],d.rvz_redshift.iloc[j]),simbad_sep=float(sep.iloc[j]))
    else: rec.update(simbad_status="NOT_CHECKED_CONTROL_FAILED",simbad_n=-1,simbad_nearest="",simbad_sep=np.nan)
    if ned_ok:
        qq2="SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT(\x27J2000\x27, ra, dec), CIRCLE(\x27J2000\x27, %.6f, %.6f, %.6f)) = 1"%(r.ra,r.dec,R)
        d=q(qq2,NED); time.sleep(0.3)
        if d is None: rec.update(ned_status="NOT_CHECKED",ned_n=-1,ned_nearest="",ned_sep=np.nan)
        elif len(d)==0: rec.update(ned_status="ok",ned_n=0,ned_nearest="",ned_sep=np.nan)
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.radians(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(ned_status="ok",ned_n=int(len(d)),ned_nearest="%s(%s,z=%s)"%(d.prefname.iloc[j],d.prefphytype.iloc[j],d.z.iloc[j]),ned_sep=float(sep.iloc[j]))
    else: rec.update(ned_status="NOT_CHECKED_CONTROL_FAILED",ned_n=-1,ned_nearest="",ned_sep=np.nan)
    rows.append(rec)
    log.append("%s SIMBAD %s n=%s near=%s sep=%s | NED %s n=%s near=%s sep=%s"%(r.cand_id,rec["simbad_status"],rec["simbad_n"],rec["simbad_nearest"],rec["simbad_sep"],rec["ned_status"],rec["ned_n"],rec["ned_nearest"],rec["ned_sep"]))
    print(log[-1],flush=True)
D=pd.DataFrame(rows); D.to_csv("work/muse_tidaldwarfs/catalogue_matches.csv",index=False)
IN[["cand_id","ra","dec"]].to_csv("work/muse_tidaldwarfs/skydex_input.csv",index=False)
cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_tidaldwarfs/skydex_input.csv","--id-col","cand_id","--radius","10","--out","work/muse_tidaldwarfs/skydex_matches.csv"],capture_output=True,text=True)
log.append("SKYDEX stdout:\n"+cp.stdout+cp.stderr)
open("work/muse_tidaldwarfs/checks_log.txt","w").write("\n".join(log)+"\n")
print("\n".join(log))
