import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, sys, datetime, subprocess, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
BASE="the project root"; OUT=f"{BASE}/work/muse_qsolocus/results"
Samp=pd.read_csv(f"{BASE}/work/muse_qsolocus/pixel_sample.csv",dtype={"prog":str})
Samp["orig_i"]=range(len(Samp))
V=pd.read_csv(f"{OUT}/pixel_verdicts.csv",dtype={"prog":str})
# verdict cid = prog_cell_origi ; merge on ra/dec approx via orig_i parsed
V["orig_i"]=V.cid.str.rsplit("_",n=1).str[-1].astype(int)
M=Samp.merge(V[["orig_i","cid","pixel_pass"]],on="orig_i",how="left")
print("sample",len(M),"pixel_pass",int((M.pixel_pass==True).sum()),flush=True)
def unit(ra,dec):
    r=np.deg2rad(ra); d=np.deg2rad(dec)
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
# local qsopair parents match (all 120)
par=pd.read_csv(f"{BASE}/work/qsopair/parents.csv")
tree=cKDTree(unit(par.ra.values,par.dec.values))
dist,idx=tree.query(unit(M.ra.values,M.dec.values),k=1)
M["parent_sep"]=np.rad2deg(dist)*3600.0
M["parent_pid"]=par.pid.values[idx]; M["parent_cats"]=par.cats.values[idx]
M["parent_z"]=par.z.values[idx]; M["parent_zsrc"]=par.z_src.values[idx]; M["parent_field"]=par.field.values[idx]
# skydex match via csv mode
sky_out=f"{OUT}/skydex_pixel_sample.csv"
subprocess.run([f"{BASE}/.venv/bin/python",f"{BASE}/code/skydex/match.py","--csv",f"{BASE}/work/muse_qsolocus/pixel_sample.csv",
                "--ra-col","ra","--dec-col","dec","--id-col","ra","--radius","10","--out",sky_out],
               cwd=BASE,capture_output=True,text=True)
print("skydex done",os.path.exists(sky_out),flush=True)
# SIMBAD/NED for pixel passers only; canaries first (redcompact-proven queries)
P=M[M.pixel_pass==True].copy()
S=requests.Session(); S.headers["User-Agent"]="python-requests"
EP=["https://simbad.harvard.edu/simbad/sim-tap/sync"]; NED=["https://ned.ipac.caltech.edu/tap/sync"]
def q(adql,eps,fmt):
    for ep in eps:
        try:
            data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql) if fmt=="both" else dict(request="doQuery",lang="adql",format="csv",query=adql)
            r=S.post(ep,data=data,timeout=60)
            if r.status_code==200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)),ep
        except Exception as e:
            pass
    return None,None
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log=[f"queries {now} UTC; pixel passers={len(P)}"]
c,ep=q("SELECT main_id, ra, dec, rvz_redshift FROM basic WHERE rvz_redshift > 6.3 AND CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 170.0062, 6.6901, 0.2)) = 1",EP,"lower")
log.append(f"SIMBAD control ULAS region: {'FAILED' if c is None else str(len(c))+' rows '+';'.join(c.main_id.astype(str).head(3))} via {ep}"); sim_ok=c is not None
c2,ep2=q("SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 170.0062, 6.6901, 0.2)) = 1",NED,"both")
log.append(f"NED control ULAS region: {'FAILED' if c2 is None else str(len(c2))+' rows '+';'.join(c2.prefname.astype(str).head(3))} via {ep2}"); ned_ok=c2 is not None
rows=[]
Rr=10/3600.0
for _,r in P.iterrows():
    rec=dict(cid=r.cid,prog=r.prog,ra=r.ra,dec=r.dec)
    if sim_ok:
        d,_=q(f"SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {Rr})) = 1",EP,"lower")
        if d is None: rec.update(simbad="NOT CHECKED (query failed)",simbad_id="",simbad_sep="")
        elif len(d)==0: rec.update(simbad="no match within 10 arcsec",simbad_id="",simbad_sep="")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(simbad=f"{d.main_id.iloc[j]} type={d.otype.iloc[j]} z={d.rvz_redshift.iloc[j]}",simbad_id=d.main_id.iloc[j],simbad_sep=float(sep.iloc[j]))
    else: rec.update(simbad="NOT CHECKED (control failed)",simbad_id="",simbad_sep="")
    if ned_ok:
        d,_=q(f"SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {r.ra}, {r.dec}, {Rr})) = 1",NED,"both")
        if d is None: rec.update(ned="NOT CHECKED (query failed)",ned_id="",ned_sep="")
        elif len(d)==0: rec.update(ned="no match within 10 arcsec",ned_id="",ned_sep="")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(ned=f"{d.prefname.iloc[j]} type={d.prefphytype.iloc[j]} z={d.z.iloc[j]}",ned_id=d.prefname.iloc[j],ned_sep=float(sep.iloc[j]))
    else: rec.update(ned="NOT CHECKED (control failed)",ned_id="",ned_sep="")
    rows.append(rec); log.append(f"{rec['cid']}: SIMBAD {rec['simbad']} | NED {rec['ned']}")
pd.DataFrame(rows).to_csv(f"{OUT}/known_pixel_passers.csv",index=False)
open(f"{OUT}/known_log.txt","w").write("\n".join(log)+"\n")
M.to_csv(f"{OUT}/pixel_sample_known_local.csv",index=False)
print("\n".join(log))
print("local parent matches <2arcsec:",int((M.parent_sep<2).sum())," <10:",int((M.parent_sep<10).sum()))
