import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, datetime, subprocess, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
# Provenance: adapted from code/muse_dualagn/04_known.py (read-only reuse) + RULES §6 dedupe flags (this search).
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagncosm/results"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
V=pd.read_csv(f"{OUT}/pixel_verdicts.csv",dtype={"prog":str})
mem=[]
for _,r in V.iterrows():
    for role in ["a","b"]:
        mem.append(dict(system_id=r.system_id,prog=r.prog,tier=r.tier,role=role,ra=r[f"{role}_ra"],dec=r[f"{role}_dec"],pixel_verdict=r.pixel_verdict,m158=r[f"{role}_m158"]))
M=pd.DataFrame(mem)
def nn_match(df,ra_col="ra",dec_col="dec"):
    if len(df)==0: return np.full(len(M),np.nan),np.array([],dtype=int)
    tr=cKDTree(unit(df[ra_col].values,df[dec_col].values)); d,idx=tr.query(unit(M.ra.values,M.dec.values),k=1)
    return np.rad2deg(d)*3600,idx
# qsopair parents
par=pd.read_csv(f"{BASE}/work/qsopair/parents.csv")
sep,idx=nn_match(par); M["parent_sep"]=sep; M["parent_pid"]=par.pid.values[idx]; M["parent_cats"]=par.cats.values[idx]; M["parent_z"]=par.z.values[idx]; M["parent_zsrc"]=par.z_src.values[idx]; M["parent_field"]=par.field.values[idx]
# skydex match.py only (no rebuild)
sky_in=f"{OUT}/skydex_members_input.csv"; M[["ra","dec","system_id"]].to_csv(sky_in,index=False)
subprocess.run([f"{BASE}/.venv/bin/python",f"{BASE}/code/skydex/match.py","--csv",sky_in,"--ra-col","ra","--dec-col","dec","--id-col","system_id","--radius","10","--out",f"{OUT}/skydex_members.csv"],cwd=BASE,capture_output=True,text=True)
print("skydex done",flush=True)
# known dual list
known=pd.read_csv(f"{BASE}/work/qsopair/known/known_in_footprint.csv")
print("known_in_footprint rows",len(known),"fields",known.field.value_counts().to_dict(),flush=True)
sep,idx=nn_match(known); M["known_dual_sep"]=sep; M["known_dual_src"]=known.src.values[idx]; M["known_dual_name"]=known.name.values[idx]; M["known_dual_kid"]=known.kid.values[idx]; M["known_dual_field"]=known.field.values[idx]
# dedupe (i) dualagn PFAC/EDFS pixel+pair members
dp=pd.read_csv(f"{BASE}/work/muse_dualagn/results/pairs_primary_rawlist.csv",dtype={"prog":str})
dpos=pd.concat([dp[["ra_a","dec_a"]].rename(columns={"ra_a":"ra","dec_a":"dec"}),dp[["ra_b","dec_b"]].rename(columns={"ra_b":"ra","dec_b":"dec"})],ignore_index=True)
sep,_=nn_match(dpos); M["dedupe_dualagn_sep"]=sep
# dedupe (ii-a) galaxypairs systems via wave-3 sample_photoz sid positions (1084)
try:
    pz=pd.read_parquet(f"{BASE}/work/muse_photoz/sample_photoz.parquet",columns=["sid","ra","dec"])
    sid2={int(s):(float(r),float(d)) for s,r,d in zip(pz.sid,pz.ra,pz.dec)}
    gs=pd.read_csv(f"{BASE}/work/muse_galaxypairs/systems_deduped.csv",dtype=str)
    grows=[]
    for ms in gs.members.astype(str):
        for tok in ms.split(";"):
            tok=tok.strip()
            if tok.isdigit() and int(tok) in sid2: grows.append(sid2[int(tok)])
    gpos=pd.DataFrame(grows,columns=["ra","dec"]) if grows else pd.DataFrame(columns=["ra","dec"])
    sep,_=nn_match(gpos); M["dedupe_galaxypairs_sep"]=sep
    print("galaxypairs member positions",len(gpos),flush=True)
except Exception as e:
    M["dedupe_galaxypairs_sep"]=np.nan; print("galaxypairs dedupe FAILED",repr(e),flush=True)
# dedupe (ii-b) muse_mergers 1049 targets
mg=pd.read_csv(f"{BASE}/work/muse_mergers/classifications.csv",dtype={"prog":str})
mg=mg[mg.prog=="1049"].copy()
sep,idx=nn_match(mg); M["dedupe_mergers_sep"]=sep; M["dedupe_mergers_code"]=mg.code.values[idx] if len(mg) else ""; M["dedupe_mergers_class"]=mg["class"].values[idx] if len(mg) else ""
print("mergers 1049 rows",len(mg),flush=True)
# dedupe (iii) subarcsec dual-nucleus named 1049 cores (entry roman-subarcsec-dual-nucleus-agn-candidates)
sub=pd.DataFrame([dict(name="J100047 core1",ra=150.198624,dec=2.068528),dict(name="J100047 core2",ra=150.198338,dec=2.068440),dict(name="CID42",ra=150.17980,dec=2.11038)])
sep,idx=nn_match(sub); M["dedupe_subarcsec_sep"]=sep; M["dedupe_subarcsec_name"]=sub.name.values[idx]
# positive control: F19 parents z1-2.5 matched <2as to raw AB box members; pairs among matched positions
B=pd.read_parquet(f"{OUT}/box_1049_1049S.parquet"); B=B[B.magtier.isin(["A","B"])].reset_index(drop=True)
pp=par[(par.field=="F19")&(par.z>=1)&(par.z<=2.5)].copy()
tr=cKDTree(unit(B.ra.values,B.dec.values)); d2,i2=tr.query(unit(pp.ra.values,pp.dec.values),k=1)
pp["sep_to_box"]=np.rad2deg(d2)*3600; pp["box_idx"]=i2
hit=pp[pp.sep_to_box<2].copy()
cnt=0
if len(hit)>=2:
    # distinct box positions
    pos=B.iloc[sorted(set(hit.box_idx.values))].reset_index(drop=True)
    U=unit(pos.ra.values,pos.dec.values); pr=cKDTree(U).query_pairs(2*np.sin(np.deg2rad(10/3600)/2),output_type="ndarray")
    if len(pr):
        th=np.rad2deg(np.arccos(np.clip(np.einsum("ij,ij->i",U[pr[:,0]],U[pr[:,1]]),-1,1)))*3600; cnt=int((th>=1).sum())
posrow=[dict(prog="1049",tier="1049S",known_z1_2p5_parents_F19=int(len(pp)),matched_box_lt2as=int(len(hit)),distinct_box_positions=int(len(set(hit.box_idx.values))) if len(hit) else 0,pairs_among_hit_1_10=int(cnt))]
pd.DataFrame(posrow).to_csv(f"{OUT}/positive_control_pairs.csv",index=False); print(posrow,flush=True)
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
print("\n".join(log),flush=True)
print("parent <2as:",int((M.parent_sep<2).sum()),"<10:",int((M.parent_sep<10).sum()),"known_dual <2:",int((M.known_dual_sep<2).sum()),flush=True)
print("dedupe dualagn min sep",float(M.dedupe_dualagn_sep.min()),"galaxypairs min",float(M.dedupe_galaxypairs_sep.min()) if M.dedupe_galaxypairs_sep.notna().any() else "NA","mergers <2:",int((M.dedupe_mergers_sep<2).sum()),"<10:",int((M.dedupe_mergers_sep<10).sum()),"subarcsec <2:",int((M.dedupe_subarcsec_sep<2).sum()),"min",float(M.dedupe_subarcsec_sep.min()),flush=True)
print("DONE04")
