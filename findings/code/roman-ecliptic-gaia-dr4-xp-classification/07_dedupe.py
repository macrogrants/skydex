import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, glob
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp")
U=pd.read_parquet(OUT/"classified_unique.parquet").copy()
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def overlap_pos(ra,dec):
    m=np.zeros(len(U),dtype=bool)
    if ra is None: return m
    ok=np.isfinite(ra)&np.isfinite(dec); ra=np.asarray(ra,float)[ok]; dec=np.asarray(dec,float)[ok]
    if len(ra)==0: return m
    tree=cKDTree(sph(ra,dec)); dist,_=tree.query(sph(U.ra.values,U.dec.values),k=1,workers=1)
    return (dist*206265.0<2.0)
def findcol(df,names):
    low={c.lower():c for c in df.columns}
    for n in names:
        if n in low: return low[n]
    return None
sources=[]
fixed=["work/muse_gaiadr4ecliptic/headline_shortlist.csv","work/muse_gaiadr4ecliptic/dispositioned_shortlist.csv",
 "work/muse_gaia4xp/classified_unique_dedupe.parquet","work/muse_bulgegaia4xp/classified_unique_dedupe.parquet",
 "work/muse_metalpoorstars/final_claims.csv","work/muse_metalpoorstars/gaia_passers.csv","work/muse_bluecompact/candidates.csv",
 "work/muse_bluecompact/passed_candidates.csv","work/muse_eclipticpm/gaia_verdicts.csv","work/muse_eclipticpm/disposition_absent.csv",
 "work/muse_eclipticvar/dispositioned.csv","work/muse_eclipticorphan/finalists.csv","work/muse_eclipticorphan/disposition.csv"]
for f in fixed:
    p=pathlib.Path(f)
    if p.exists(): sources.append(f)
    else: print("absent",f,flush=True)
for pat in ["work/muse_wdseq/results/passers_*.parquet","work/muse_gaiadr4lmcxp/results/*.csv","work/muse_eclipticnss/*.csv","work/muse_eclipticnss/results/*.csv"]:
    sources+=sorted(glob.glob(pat))
anyov=np.zeros(len(U),dtype=bool); inv=[]
uids=set(U.gaia_source_id.astype(str))
for f in sources:
    try: d=pd.read_parquet(f) if f.endswith("parquet") else pd.read_csv(f,dtype={"gaia_source_id":str,"source_id":str})
    except Exception as e: inv.append((f,"READ_FAIL",repr(e)[:120])); print("skip",f,e,flush=True); continue
    rac=findcol(d,["ra","roman_ra","ra_j2000","alpha_j2000","ra_prop"]); decc=findcol(d,["dec","roman_dec","dec_j2000","delta_j2000","dec_prop"])
    idc=findcol(d,["gaia_source_id","source_id","gaia_id"])
    posov=np.zeros(len(U),bool); idov=np.zeros(len(U),bool)
    if rac and decc:
        posov=overlap_pos(d[rac].values.astype(float),d[decc].values.astype(float))
    if idc:
        idov=U.gaia_source_id.astype(str).isin(set(d[idc].astype(str))).values
    if rac is None and idc is None:
        inv.append((f,"NOT_CHECKED_no_ra_dec_or_id_cols",",".join(list(d.columns)[:8]))); print(f,"NOT_CHECKED no cols",flush=True); continue
    st=f"pos{int(posov.sum())}_id{int(idov.sum())} (prior rows {len(d)})"
    inv.append((f,st,f"ra={rac} dec={decc} id={idc}"))
    print(f,st,flush=True); anyov|=(posov|idov)
U["overlap_any_prior"]=anyov
print("overlap_any_prior unique:",int(anyov.sum()),"claimed&nonoverlap:",int((U.claimed_unusual&(~U.overlap_any_prior)).sum()),flush=True)
print("strong HR nonoverlap:",int((U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)).sum()),flush=True)
U.to_parquet(OUT/"classified_unique_dedupe.parquet",index=False)
pd.DataFrame(inv,columns=["source","status","cols"]).to_csv(OUT/"dedupe_inventory.csv",index=False)
print("done")
