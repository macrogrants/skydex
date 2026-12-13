import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, re
from scipy.spatial import cKDTree
# Provenance: adapted from code/muse_dualagn/06_dispositions.py (read-only reuse); COSMOS disposition adds SIMBAD-type catalogued rule (§6).
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagncosm/results"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def sepof(s):
    m=re.search(r"sep=([0-9.]+)",str(s)); return float(m.group(1)) if m else np.nan
def typeof(s):
    m=re.search(r"type=(\S+)",str(s)); return m.group(1) if m else ""
V=pd.read_csv(f"{OUT}/pixel_verdicts.csv",dtype={"prog":str})
M=pd.read_csv(f"{OUT}/pixel_members_known_local.csv",dtype={"prog":str})
K=pd.read_csv(f"{OUT}/known_pass_members.csv",dtype={"prog":str})
K["simbad_sep"]=K.simbad.map(sepof); K["ned_sep"]=K.ned.map(sepof)
L=pd.read_csv(f"{OUT}/latent_scope.csv",dtype={"prog":str})
rows=[]
for _,r in V.iterrows():
    sid=r.system_id; rec=dict(system_id=sid,prog=r.prog,tier=r.tier,theta=float(r.theta_pair),pixel_verdict=r.pixel_verdict,same_cell=bool(r.same_cell),saddle_ratio=r.saddle_ratio)
    disps=[]
    for role in ["a","b"]:
        rec[f"ra_{role}"]=r[f"{role}_ra"]; rec[f"dec_{role}"]=r[f"{role}_dec"]; rec[f"m158_{role}"]=r[f"{role}_m158"]
        mm=M[(M.system_id==sid)&(M.role==role)]
        kk=K[(K.system_id==sid)&(K.role==role)]
        d="uncatalogued (no match)"; notes=[]
        if len(mm):
            mm=mm.iloc[0]
            if mm.parent_sep<2 and pd.notna(mm.parent_z): d=f"qsopair parent {mm.parent_pid} z={mm.parent_z} ({mm.parent_cats}, {mm.parent_sep:.2f}as)"; notes.append(d)
            elif mm.parent_sep<2: notes.append(f"qsopair parent {mm.parent_pid} no z ({mm.parent_sep:.2f}as)")
            for col,lab in [("dedupe_mergers_sep","OVERLAP-MERGERS"),("dedupe_subarcsec_sep","OVERLAP-SUBARCSEC-DUAL"),("known_dual_sep","known-dual-list")]:
                if pd.notna(mm.get(col,np.nan)) and mm[col]<2: notes.append(f"{lab} <2as ({mm[col]:.2f}as)")
            rec[f"dedupe_mergers_sep_{role}"]=mm.dedupe_mergers_sep; rec[f"dedupe_subarcsec_sep_{role}"]=mm.dedupe_subarcsec_sep
            rec[f"dedupe_dualagn_sep_{role}"]=mm.dedupe_dualagn_sep; rec[f"dedupe_galaxypairs_sep_{role}"]=mm.dedupe_galaxypairs_sep
        if len(kk):
            kk=kk.iloc[0]; st=typeof(kk.simbad); nt=typeof(kk.ned)
            rec[f"simbad_{role}"]=kk.simbad; rec[f"ned_{role}"]=kk.ned; rec[f"simbad_z_{role}"]=kk.simbad
            if pd.notna(kk.simbad_sep) and kk.simbad_sep<2:
                if st=="G": notes.append(f"SIMBAD galaxy {kk.simbad}")
                elif st in ("AGN","QSO"): notes.append(f"SIMBAD AGN {kk.simbad}")
                elif st=="*": notes.append(f"SIMBAD stellar {kk.simbad}")
                else: notes.append(f"SIMBAD {kk.simbad}")
                if d.startswith("uncatalogued"):
                    if st=="G": d=f"known galaxy (SIMBAD G, {kk.simbad_sep:.2f}as)"
                    elif st in ("AGN","QSO"): d=f"known AGN catalogue (SIMBAD {st}, {kk.simbad_sep:.2f}as)"
                    elif st=="*": d=f"catalogued stellar (SIMBAD *, {kk.simbad_sep:.2f}as)"
                    else: d=f"catalogued (SIMBAD {st}, {kk.simbad_sep:.2f}as)"
            elif pd.notna(kk.ned_sep) and kk.ned_sep<2:
                notes.append(f"NED counterpart {kk.ned}")
                if d.startswith("uncatalogued"):
                    if nt=="G": d=f"known galaxy (NED G, {kk.ned_sep:.2f}as)"
                    else: d=f"catalogued (NED counterpart, {kk.ned_sep:.2f}as)"
            elif isinstance(kk.simbad,str) and "no match" not in kk.simbad:
                notes.append(f"SIMBAD {kk.simbad}")
        ll=L[(L.system_id==sid)&(L.role==role)]
        rec[f"ndates_{role}"]=int(ll.ndates_f158.iloc[0]) if len(ll) else np.nan
        rec[f"latent_{role}"]=ll.latent_scope.iloc[0] if len(ll) else "NOT CHECKED"
        rec[f"member_disp_{role}"]=d; rec[f"member_notes_{role}"]="; ".join(notes)
    if r.pixel_verdict!="PASS-TWO-POINT": disp=r.pixel_verdict
    elif any("OVERLAP-" in str(rec[f"member_notes_{x}"]) for x in "ab"): disp="overlap-flagged pair (not new)"
    elif any(str(rec[f"member_disp_{x}"]).startswith("known AGN") or str(rec[f"member_disp_{x}"]).startswith("qsopair parent") for x in "ab"): disp="known AGN/QSO-associated pair (not new)"
    elif any(not str(rec[f"member_disp_{x}"]).startswith("uncatalogued") for x in "ab"): disp="catalogued galaxy/star-associated pair (not uncatalogued)"
    else: disp="uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)"
    rec["system_disposition"]=disp; rows.append(rec)
D=pd.DataFrame(rows); D.to_csv(f"{OUT}/system_dispositions.csv",index=False)
print(D.system_disposition.value_counts().to_string(),flush=True)
print(D[D.pixel_verdict=="PASS-TWO-POINT"][["system_id","theta","system_disposition"]].to_string(index=False),flush=True)
# known F19 list vs ALL primary pairs
known=pd.read_csv(f"{BASE}/work/qsopair/known/known_in_footprint.csv")
pairs=pd.read_csv(f"{OUT}/pairs_primary_rawlist.csv",dtype={"prog":str})
kf=known[known.field=="F19"]
print(f"\nknown_in_footprint F19 rows: {len(kf)}",flush=True)
hits=0
U=unit(pairs.ra_a.values,pairs.dec_a.values); U2=unit(pairs.ra_b.values,pairs.dec_b.values)
for _,k in kf.iterrows():
    u=unit([k.ra],[k.dec])[0]
    d=np.rad2deg(np.arccos(np.clip(U@u,-1,1)))*3600; d2=np.rad2deg(np.arccos(np.clip(U2@u,-1,1)))*3600
    h=int(((d<2)|(d2<2)).sum())
    if h: hits+=h; print(f"known {k.src} {k.name} kid={k.kid} ra={k.ra} dec={k.dec} pairs_with_member<2as={h} info={k['info']}",flush=True)
print(f"F19 known-list pair-member hits total: {hits}",flush=True)
print("dedupe summaries (pixel members): dualagn min sep %.1f as; galaxypairs min %.1f as; mergers <2as %d; subarcsec <2as %d"%(
    D.dedupe_dualagn_sep_a.min() if "dedupe_dualagn_sep_a" in D else np.nan,
    D.dedupe_galaxypairs_sep_a.min() if "dedupe_galaxypairs_sep_a" in D else np.nan,
    int((M.dedupe_mergers_sep<2).sum()), int((M.dedupe_subarcsec_sep<2).sum())),flush=True)
print("DONE06")
