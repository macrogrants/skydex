import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, datetime, subprocess, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def sep_as(ra1,dec1,ra2,dec2):
    u1=unit([ra1],[dec1])[0]; u2=unit([ra2],[dec2])[0]
    return float(np.rad2deg(np.arccos(np.clip(u1@u2,-1,1)))*3600)
V=pd.read_csv(f"{OUT}/pixel_verdicts.csv",dtype={"prog":str})
P=pd.read_csv(f"{OUT}/pixel_sample_members.csv",dtype={"prog":str})
# long members from verdicts (a/b)
mem=[]
for _,r in V.iterrows():
    for role in ["a","b"]:
        mem.append(dict(system_id=r.system_id,prog=r.prog,tier=r.tier,role=role,ra=r[f"{role}_ra"],dec=r[f"{role}_dec"],pixel_verdict=r.pixel_verdict,m158=r[f"{role}_m158"]))
M=pd.DataFrame(mem)
# local qsopair parents <2/<10 for all pixel members
par=pd.read_csv(f"{BASE}/work/qsopair/parents.csv")
tree=cKDTree(unit(par.ra.values,par.dec.values)); dist,idx=tree.query(unit(M.ra.values,M.dec.values),k=1)
M["parent_sep"]=np.rad2deg(dist)*3600; M["parent_pid"]=par.pid.values[idx]; M["parent_cats"]=par.cats.values[idx]; M["parent_z"]=par.z.values[idx]; M["parent_zsrc"]=par.z_src.values[idx]
# skydex match (no rebuild) on pixel members
sky_in=f"{OUT}/skydex_members_input.csv"; M[["ra","dec","system_id"]].to_csv(sky_in,index=False)
subprocess.run([f"{BASE}/.venv/bin/python",f"{BASE}/code/skydex/match.py","--csv",sky_in,"--ra-col","ra","--dec-col","dec","--id-col","system_id","--radius","10","--out",f"{OUT}/skydex_members.csv"],cwd=BASE,capture_output=True,text=True)
print("skydex done",flush=True)
# known dual lists: match all primary systems members (from systems file + member store via pairs file: use pixel members + all systems via box deduped positions is heavy; do pixel systems + any system whose members match known rows)
known=pd.read_csv(f"{BASE}/work/qsopair/known/known_in_footprint.csv")
print("known_in_footprint rows",len(known),"fields",known.field.value_counts().to_dict(),flush=True)
ktree=cKDTree(unit(known.ra.values,known.dec.values)); kd,kidx=ktree.query(unit(M.ra.values,M.dec.values),k=1)
M["known_dual_sep"]=np.rad2deg(kd)*3600; M["known_dual_src"]=known.src.values[kidx]; M["known_dual_name"]=known.name.values[kidx]; M["known_dual_kid"]=known.kid.values[kidx]; M["known_dual_info"]=known["info"].values[kidx]; M["known_dual_field"]=known.field.values[kidx]
# positive control: known QSO members (parents z1-2.5 F09/F34) in our deduped box member lists, pairs among them
pos_rows=[]
for prog,tier,field in [("1062","1062P","F09"),("1084","1084A","F34")]:
    B=pd.read_parquet(f"{OUT}/box_{prog}_{tier}.parquet"); B=B[B.magtier.isin(["A","B"])].reset_index(drop=True)
    pp=par[(par.field==field)&(par.z>=1)&(par.z<=2.5)].copy()
    t2=cKDTree(unit(B.ra.values,B.dec.values)); d2,i2=t2.query(unit(pp.ra.values,pp.dec.values),k=1)
    pp["sep_to_box"]=np.rad2deg(d2)*3600; pp["box_idx"]=i2
    hit=pp[pp.sep_to_box<2]
    pos_rows.append(dict(prog=prog,tier=tier,known_z1_2p5_parents=len(pp),matched_box_lt2as=len(hit),
                         pairs_among_hit_1_10=int(0)))
    if len(hit)>=2:
        U=unit(B.ra.values[hit.box_idx.values],B.dec.values[hit.box_idx.values]); pr=cKDTree(U).query_pairs(2*np.sin(np.deg2rad(10/3600)/2),output_type="ndarray")
        cnt=0
        if len(pr):
            th=np.rad2deg(np.arccos(np.clip(np.einsum("ij,ij->i",U[pr[:,0]],U[pr[:,1]]),-1,1)))*3600; cnt=int((th>=1).sum())
        pos_rows[-1]["pairs_among_hit_1_10"]=cnt
    print(pos_rows[-1],flush=True)
pd.DataFrame(pos_rows).to_csv(f"{OUT}/positive_control_pairs.csv",index=False)
# SIMBAD/NED for PASS-TWO-POINT members only
Pass=V[V.pixel_verdict=="PASS-TWO-POINT"]
pm=[]
for _,r in Pass.iterrows():
    for role in ["a","b"]: pm.append(dict(system_id=r.system_id,role=role,ra=r[f"{role}_ra"],dec=r[f"{role}_dec"]))
PM=pd.DataFrame(pm); print("PASS systems",len(Pass),"members",len(PM),flush=True)
S=requests.Session(); S.headers["User-Agent"]="python-requests"
EP=["https://simbad.harvard.edu/simbad/sim-tap/sync"]; NED=["https://ned.ipac.caltech.edu/tap/sync"]
def q(adql,eps,fmt):
    for ep in eps:
        try:
            data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql) if fmt=="both" else dict(request="doQuery",lang="adql",format="csv",query=adql)
            r=S.post(ep,data=data,timeout=60)
            if r.status_code==200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text)),ep
        except Exception: pass
    return None,None
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"); log=[f"queries {now} UTC; PASS members={len(PM)}"]
c,ep=q("SELECT main_id, ra, dec, rvz_redshift FROM basic WHERE rvz_redshift > 6.3 AND CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 170.0062, 6.6901, 0.2)) = 1",EP,"lower")
log.append(f"SIMBAD control ULAS: {'FAILED' if c is None else str(len(c))+' rows'} via {ep}"); sim_ok=c is not None
c2,ep2=q("SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 170.0062, 6.6901, 0.2)) = 1",NED,"both")
log.append(f"NED control ULAS: {'FAILED' if c2 is None else str(len(c2))+' rows'} via {ep2}"); ned_ok=c2 is not None
# dense-cell centre SIMBAD cone (diagnostic for 1062 x37y49 concentration)
try:
    d,_=q("SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 58.7573, -49.6189, 0.05)) = 1",EP,"lower")
    log.append(f"SIMBAD dense-cell centre 58.7573,-49.6189 r=0.05deg: {'FAILED' if d is None else str(len(d))+' rows '+';'.join(d.main_id.astype(str).head(8))}")
except Exception as e: log.append(f"SIMBAD dense-cell centre FAILED {e}")
rows=[]; Rr=10/3600.0
for _,r in PM.iterrows():
    rec=dict(system_id=r.system_id,role=r.role,ra=r.ra,dec=r.dec)
    if sim_ok:
        d,_=q(f"SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {Rr})) = 1",EP,"lower")
        if d is None: rec.update(simbad="NOT CHECKED (query failed)")
        elif len(d)==0: rec.update(simbad="no match within 10 arcsec")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(simbad=f"{d.main_id.iloc[j]} type={d.otype.iloc[j]} z={d.rvz_redshift.iloc[j]} sep={sep.iloc[j]:.2f}")
    else: rec.update(simbad="NOT CHECKED (control failed)")
    if ned_ok:
        d,_=q(f"SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {r.ra}, {r.dec}, {Rr})) = 1",NED,"both")
        if d is None: rec.update(ned="NOT CHECKED (query failed)")
        elif len(d)==0: rec.update(ned="no match within 10 arcsec")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(ned=f"{d.prefname.iloc[j]} type={d.prefphytype.iloc[j]} z={d.z.iloc[j]} sep={sep.iloc[j]:.2f}")
    else: rec.update(ned="NOT CHECKED (control failed)")
    rows.append(rec); log.append(f"{rec['system_id']}{rec['role']}: SIMBAD {rec['simbad']} | NED {rec['ned']}")
pd.DataFrame(rows).to_csv(f"{OUT}/known_pass_members.csv",index=False)
open(f"{OUT}/known_log.txt","w").write("\n".join(log)+"\n")
M.to_csv(f"{OUT}/pixel_members_known_local.csv",index=False)
print("\n".join(log)); print("parent <2as:",int((M.parent_sep<2).sum()),"<10:",int((M.parent_sep<10).sum()),"known_dual <2:",int((M.known_dual_sep<2).sum()),flush=True)
print("DONE04")
