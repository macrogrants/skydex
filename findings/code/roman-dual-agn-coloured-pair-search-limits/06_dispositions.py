import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
V=pd.read_csv(f"{OUT}/pixel_verdicts.csv",dtype={"prog":str})
M=pd.read_csv(f"{OUT}/pixel_members_known_local.csv",dtype={"prog":str})
K=pd.read_csv(f"{OUT}/known_pass_members.csv",dtype={"prog":str})
K["ned_sep"]=K.ned.str.extract(r"sep=([0-9.]+)").astype(float)
L=pd.read_csv(f"{OUT}/latent_scope.csv",dtype={"prog":str})
rows=[]
for _,r in V.iterrows():
    sid=r.system_id; rec=dict(system_id=sid,prog=r.prog,tier=r.tier,theta=float(r.theta_pair),pixel_verdict=r.pixel_verdict,same_cell=bool(r.same_cell),saddle_ratio=r.saddle_ratio)
    disps=[]
    for role in ["a","b"]:
        rec[f"ra_{role}"]=r[f"{role}_ra"]; rec[f"dec_{role}"]=r[f"{role}_dec"]; rec[f"m158_{role}"]=r[f"{role}_m158"]
        mm=M[(M.system_id==sid)&(M.role==role)]
        kk=K[(K.system_id==sid)&(K.role==role)]
        d="uncatalogued (no match)"
        notes=[]
        if len(mm):
            mm=mm.iloc[0]
            if mm.parent_sep<2 and pd.notna(mm.parent_z): d=f"known QSO {mm.parent_pid} z={mm.parent_z} ({mm.parent_cats}, {mm.parent_sep:.2f}as)"; notes.append(d)
            elif mm.parent_sep<2: notes.append(f"qsopair parent {mm.parent_pid} no z ({mm.parent_sep:.2f}as)")
        if len(kk):
            kk=kk.iloc[0]
            if isinstance(kk.ned,str) and "type=G" in kk.ned and pd.notna(kk.ned_sep) and kk.ned_sep<2.5:
                notes.append(f"NED galaxy {kk.ned}"); 
                if d.startswith("uncatalogued"): d=f"known galaxy (NED G, {kk.ned_sep:.2f}as)"
            elif isinstance(kk.ned,str) and "no match" not in kk.ned:
                notes.append(f"NED counterpart {kk.ned}")
            rec[f"simbad_{role}"]=kk.simbad; rec[f"ned_{role}"]=kk.ned
        ll=L[(L.system_id==sid)&(L.role==role)]
        rec[f"ndates_{role}"]=int(ll.ndates.iloc[0]) if len(ll) else np.nan
        rec[f"member_disp_{role}"]=d; rec[f"member_notes_{role}"]="; ".join(notes)
    if r.pixel_verdict!="PASS-TWO-POINT": disp=r.pixel_verdict
    elif any(str(rec[f"member_disp_{x}"]).startswith("known QSO") for x in "ab"): disp="known QSO + companion (not a new dual)"
    elif any(str(rec[f"member_disp_{x}"]).startswith("known galaxy") for x in "ab"): disp="NED-galaxy-associated pair (not uncatalogued)"
    else: disp="uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)"
    rec["system_disposition"]=disp; rows.append(rec)
D=pd.DataFrame(rows); D.to_csv(f"{OUT}/system_dispositions.csv",index=False)
print(D.system_disposition.value_counts().to_string(),flush=True)
print(D[D.pixel_verdict=="PASS-TWO-POINT"][["system_id","prog","theta","system_disposition"]].to_string(index=False),flush=True)
# known dual list F09/F34 check against all primary pairs
known=pd.read_csv(f"{BASE}/work/qsopair/known/known_in_footprint.csv")
print("\nknown_in_footprint F09 rows:"); print(known[known.field=="F09"].to_string(index=False),flush=True)
pairs=pd.read_csv(f"{OUT}/pairs_primary_rawlist.csv",dtype={"prog":str})
for _,k in known[known.field.isin(["F09","F34"])].iterrows():
    # find pair members within 2as of this known position
    U=unit(pairs.ra_a.values,pairs.dec_a.values); d=np.rad2deg(np.arccos(np.clip(U@unit([k.ra],[k.dec])[0],-1,1)))*3600
    U2=unit(pairs.ra_b.values,pairs.dec_b.values); d2=np.rad2deg(np.arccos(np.clip(U2@unit([k.ra],[k.dec])[0],-1,1)))*3600
    hit=int(((d<2)|(d2<2)).sum())
    print(f"known {k.src} {k.name} kid={k.kid} field={k.field} ra={k.ra} dec={k.dec} pairs_with_member<2as={hit} info={k['info']}",flush=True)
print("DONE06")
