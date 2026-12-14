import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, glob
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaiadr41007xp")
U=pd.read_parquet(OUT/"classified_unique.parquet").copy()
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def overlap_mask(df, ra, dec, label):
    m=np.zeros(len(df),dtype=bool)
    ok=np.isfinite(ra)&np.isfinite(dec); ra=np.asarray(ra,float)[ok]; dec=np.asarray(dec,float)[ok]
    if len(ra)==0: return m
    tree=cKDTree(sph(ra,dec)); dist,_=tree.query(sph(df.ra.values,df.dec.values),k=1)
    m=(dist*206265.0<2.0)
    print(f"{label}: prior rows {len(ra)} overlaps<2as {int(m.sum())}",flush=True)
    return m
def get_xy(df):
    rac=[c for c in df.columns if c.lower() in ("ra","ra_prop","ra_j2000","alpha_j2000","ra_psf","ra_med")]
    decc=[c for c in df.columns if c.lower() in ("dec","dec_prop","dec_j2000","delta_j2000","dec_psf","dec_med")]
    if not rac or not decc: return None,None
    return df[rac[0]].values.astype(float), df[decc[0]].values.astype(float)
sources=[]
cand_files=[
 "work/muse_1007orphan/unknown_objects.csv","work/muse_1007orphan/orphans_bright.csv","work/muse_1007orphan/orphans_faint.csv",
 "work/muse_1007nss/disposition.csv","work/muse_bulgegaia4xp/skydex/muse_bulgegaia4xp/roman-bulge-gaia-dr4-xp-classification/tables.txt",
 "work/muse_bulgegaia4xp/classified_unique_dedupe.parquet","work/muse_gaia4xp/classified_unique_dedupe.parquet",
]
for pat in ["work/muse_gaiadr4lmcxp/results/*.csv","work/muse_kepxp4/*.csv","work/muse_kepxp4/results/*.csv","work/muse_1007pmroman/*pass*.csv","work/muse_1007pmroman/results/*.csv"]:
    cand_files+=sorted(glob.glob(pat))[:8]
for f in cand_files:
    p=pathlib.Path(f)
    if not p.exists(): print("absent",f,flush=True); continue
    if f.endswith(".txt"): print("skip txt",f,flush=True); continue
    try: sources.append((f,pd.read_parquet(f) if f.endswith("parquet") else pd.read_csv(f)))
    except Exception as e: print("skip",f,e,flush=True)
anyov=np.zeros(len(U),dtype=bool); inv=[]
for label,d in sources:
    ra,dec=get_xy(d)
    if ra is None or len(d)==0:
        inv.append((label,"NOT_CHECKED_no_ra_dec_cols",str(list(d.columns)[:8]))); print(label,"no ra/dec -> NOT_CHECKED",flush=True); continue
    nm=overlap_mask(U,ra,dec,label); anyov|=nm
U["overlap_any_prior"]=anyov
print("overlap_any_prior unique:",int(anyov.sum()),"claimed&nonoverlap:",int((U.claimed_unusual&(~U.overlap_any_prior)).sum()),flush=True)
print("strong HR nonoverlap:",int((U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)).sum()),flush=True)
U.to_parquet(OUT/"classified_unique_dedupe.parquet",index=False)
pd.DataFrame(inv,columns=["source","status","cols"]).to_csv(OUT/"dedupe_inventory.csv",index=False)
print("done")
