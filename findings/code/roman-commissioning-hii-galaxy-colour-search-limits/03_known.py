import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, datetime, subprocess, requests, pandas as pd, numpy as np
Q=chr(39)
try:
    V=pd.read_csv("work/muse_hiigal/pixel_verdicts.csv",dtype={"prog":str})
    D=V[V.pixel_pass==True].copy()
    SRC="pixel_passers" if len(D) else "pixel_input_cap40_fallback"
except Exception:
    D=pd.DataFrame(); SRC="pixel_input_cap40_fallback"
if len(D)==0:
    D=pd.read_csv("work/muse_hiigal/pixel_input.csv",dtype={"prog":str}); SRC="pixel_input_cap40_fallback_no_pixel_passers"
print("known input",SRC,len(D),flush=True)
S=requests.Session(); S.headers["User-Agent"]="python-requests"
EP=["https://simbad.harvard.edu/simbad/sim-tap/sync"]; NED=["https://ned.ipac.caltech.edu/tap/sync"]; R=10/3600.0
def q(adql,eps,fmt):
    for ep in eps:
        try:
            if fmt=="both": data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql)
            else: data=dict(request="doQuery",lang="adql",format="csv",query=adql)
            r=S.post(ep,data=data,timeout=60)
            if r.status_code==200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)),ep
        except Exception:
            pass
    return None,None
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log=["queries "+now+" UTC; input "+SRC+" rows="+str(len(D))]
def cone(ra,dec,rad,extra=""):
    return "SELECT main_id, ra, dec, otype, rvz_redshift FROM basic "+extra+" WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+str(ra)+", "+str(dec)+", "+str(rad)+")) = 1"
c,ep=q("SELECT main_id, ra, dec, rvz_redshift FROM basic WHERE rvz_redshift > 6.3 AND CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", 170.0062, 6.6901, 0.2)) = 1",EP,"lower")
log.append("SIMBAD control ULAS rows="+str(-1 if c is None else len(c))+" via "+str(ep)); sim_ok=c is not None
c2,ep2=q("SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT("+Q+"J2000"+Q+", ra, dec), CIRCLE("+Q+"J2000"+Q+", 170.0062, 6.6901, 0.2)) = 1",NED,"both")
log.append("NED control ULAS rows="+str(-1 if c2 is None else len(c2))+" via "+str(ep2)); ned_ok=c2 is not None
for prog,ra0,dec0 in [("1062",58.66,-49.38),("1084",264.20,73.25)]:
    qq="SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE otype IN ("+Q+"HII"+Q+","+Q+"EmG"+Q+") AND CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", "+str(ra0)+", "+str(dec0)+", 0.5)) = 1"
    d,_=q(qq,EP,"lower")
    log.append("SIMBAD HII/EmG 0.5deg "+prog+" rows="+str(-1 if d is None else len(d)))
    if d is not None:
        d.to_csv("work/muse_hiigal/simbad_hiigal_"+prog+".csv",index=False)
        for r in d.head(20).itertuples(): log.append(" HIIctrl "+str(r.main_id)+" "+str(r.otype)+" z="+str(r.rvz_redshift)+" ra="+str(r.ra)+" dec="+str(r.dec))
try:
    G=pd.read_csv("work/muse_grism/final_passers_table.csv")
except Exception as e:
    G=pd.DataFrame(); log.append("PR726 table unreadable "+repr(e))
rows=[]
for _,r in D.iterrows():
    ra=float(r.ra); dec=float(r.dec); rec=dict(cid=str(getattr(r,"cid","")),prog=str(r.prog),ra=ra,dec=dec,input_src=SRC)
    if sim_ok:
        d,_=q(cone(ra,dec,R),EP,"lower")
        if d is None: rec["simbad"]="NOT CHECKED query failed"; rec["simbad_sep"]=""
        elif len(d)==0: rec["simbad"]="no match within 10 arcsec"; rec["simbad_sep"]=""
        else:
            sep=np.hypot((d.ra-ra)*np.cos(np.deg2rad(dec)),d.dec-dec)*3600; j=int(np.argmin(sep))
            rec["simbad"]=str(d.main_id.iloc[j])+" type="+str(d.otype.iloc[j])+" z="+str(d.rvz_redshift.iloc[j]); rec["simbad_sep"]=float(sep.iloc[j])
    else: rec["simbad"]="NOT CHECKED control failed"; rec["simbad_sep"]=""
    if ned_ok:
        qq="SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT("+Q+"J2000"+Q+", ra, dec), CIRCLE("+Q+"J2000"+Q+", "+str(ra)+", "+str(dec)+", "+str(R)+")) = 1"
        d,_=q(qq,NED,"both")
        if d is None: rec["ned"]="NOT CHECKED query failed"; rec["ned_sep"]=""
        elif len(d)==0: rec["ned"]="no match within 10 arcsec"; rec["ned_sep"]=""
        else:
            sep=np.hypot((d.ra-ra)*np.cos(np.deg2rad(dec)),d.dec-dec)*3600; j=int(np.argmin(sep))
            rec["ned"]=str(d.prefname.iloc[j])+" type="+str(d.prefphytype.iloc[j])+" z="+str(d.z.iloc[j]); rec["ned_sep"]=float(sep.iloc[j])
    else: rec["ned"]="NOT CHECKED control failed"; rec["ned_sep"]=""
    if len(G):
        sep=np.hypot((G.ra-ra)*np.cos(np.deg2rad(dec)),G.dec-dec)*3600; j=int(np.argmin(sep))
        if sep.iloc[j]<=5: rec["grism_pr726"]=str(G.cid.iloc[j])+" verdict="+str(G.verdict.iloc[j])+" sep="+str(round(float(sep.iloc[j]),1))
        else: rec["grism_pr726"]="no PR726 within 5 arcsec nearest="+str(round(float(sep.iloc[j]),1))
    else: rec["grism_pr726"]="NOT CHECKED table unreadable"
    rows.append(rec); log.append(str(rec))
pd.DataFrame(rows).to_csv("work/muse_hiigal/known_matches.csv",index=False)
open("work/muse_hiigal/known_log.txt","w").write("\n".join(log)+"\n"); print("\n".join(log))
try:
    pd.DataFrame(rows)[["ra","dec","cid"]].to_csv("work/muse_hiigal/known_skydex_in.csv",index=False)
    out=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_hiigal/known_skydex_in.csv","--ra-col","ra","--dec-col","dec","--id-col","cid","--radius","10"],capture_output=True,text=True,timeout=300)
    open("work/muse_hiigal/skydex_matches.txt","w").write(out.stdout+"\n"+out.stderr); print(out.stdout[-3000:])
except Exception as e:
    open("work/muse_hiigal/skydex_matches.txt","w").write("NOT CHECKED "+repr(e)+"\n")
