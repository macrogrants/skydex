import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, glob
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_bulgegaia4xp")
U=pd.read_parquet(OUT/"classified_unique.parquet").copy()
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def overlap_mask(df, ra, dec, label):
    m=np.zeros(len(df),dtype=bool)
    if len(ra)==0: return m
    ok=np.isfinite(ra)&np.isfinite(dec); ra=np.asarray(ra,float)[ok]; dec=np.asarray(dec,float)[ok]
    if len(ra)==0: return m
    tree=cKDTree(sph(ra,dec)); dist,_=tree.query(sph(df.ra.values,df.dec.values),k=1)
    m=(dist*206265.0<2.0)
    print(f"{label}: prior rows {len(ra)} overlaps<2as {int(m.sum())}",flush=True)
    return m
def get_xy(df):
    rac=[c for c in df.columns if c.lower() in ("ra","ra_prop","ra_j2000","alpha_j2000")]
    decc=[c for c in df.columns if c.lower() in ("dec","dec_prop","dec_j2000","delta_j2000")]
    if not rac or not decc: return None,None
    return df[rac[0]].values.astype(float), df[decc[0]].values.astype(float)
sources=[]
# geographic-disjoint deep/LMC/M13 lists (run anyway)
for pat in ["work/muse_wdseq/results/passers_*.parquet","work/muse_metalpoorstars/final_claims.csv","work/muse_metalpoorstars/gaia_passers*.csv","work/muse_metalpoorstars/box_passers.csv","work/muse_bluecompact/candidates.csv","work/muse_bluecompact/passed_candidates.csv","work/muse_bluecompact/point_tier.csv"]:
    for f in sorted(glob.glob(pat)):
        try:
            d=pd.read_parquet(f) if f.endswith("parquet") else pd.read_csv(f)
            sources.append((f,d))
        except Exception as e: print("skip",f,e,flush=True)
for f in ["work/muse_gaia4xp/classified_unique_dedupe.parquet","work/muse_gaiadr4bulgepm/tables/candidates_tier1_simbad.csv","work/muse_gaiadr4bulgepm/tables/tier1_for_skydex.csv","work/muse_gaiadr4bulgenss/results/finalists.csv","work/bulge2/known_variables.csv"]:
    p=pathlib.Path(f)
    if p.exists():
        try: sources.append((f,pd.read_parquet(f) if f.endswith("parquet") else pd.read_csv(f)))
        except Exception as e: print("skip",f,e,flush=True)
    else: print("absent",f,flush=True)
# gaiadr4lmcxp + m13 result tables with ra/dec if present
for pat in ["work/muse_gaiadr4lmcxp/results/*.csv","work/muse_gaiadr4m13/results/*.csv"]:
    for f in sorted(glob.glob(pat))[:6]:
        try: sources.append((f,pd.read_csv(f)))
        except Exception as e: print("skip",f,e,flush=True)
anyov=np.zeros(len(U),dtype=bool)
inv=[]
for label,d in sources:
    ra,dec=get_xy(d)
    if ra is None:
        inv.append((label,"NOT_CHECKED_no_ra_dec_cols",list(d.columns)[:8])); print(label,"no ra/dec -> NOT_CHECKED",flush=True); continue
    nm=overlap_mask(U,ra,dec,label); U[f"ov_{abs(hash(label))%99999}"]=nm; anyov|=nm
# exobulge host by source_id
exoid="4057563292254490752"
m_id=U.gaia_source_id.astype(str)==exoid
print("exobulge host in unique matched:",int(m_id.sum()),flush=True)
anyov|=m_id.values
U["overlap_any_prior"]=anyov
print("overlap_any_prior unique:",int(anyov.sum()),"claimed&nonoverlap:",int((U.claimed_unusual&(~U.overlap_any_prior)).sum()),flush=True)
print("strong HR nonoverlap:",int((U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)).sum()),flush=True)
U.to_parquet(OUT/"classified_unique_dedupe.parquet",index=False)
pd.DataFrame(inv,columns=["source","status","cols"]).to_csv(OUT/"dedupe_inventory.csv",index=False)
print("done")
