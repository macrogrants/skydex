import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, glob
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("07_dedupe")
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaiadr41043xp")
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
    rac=[c for c in df.columns if c.lower() in ("ra","ra_prop","ra_j2000","alpha_j2000","ra_med")]
    decc=[c for c in df.columns if c.lower() in ("dec","dec_prop","dec_j2000","delta_j2000","dec_med")]
    if not rac or not decc: return None,None
    return df[rac[0]].values.astype(float), df[decc[0]].values.astype(float)
sources=[]
candidates=[
 "work/muse_1043deepvar/verdicts.csv","work/muse_1043deepvar/unknown_objects.csv",
 "work/muse_1043brightflux/outlier_table.csv","work/muse_1043brightflux/bright_measurements.csv",
 "work/muse_1043pmroman/passers.csv",
 "work/muse_gaia4xp/classified_unique_dedupe.parquet",
 "work/muse_bulgegaia4xp/classified_unique_dedupe.parquet",
 "work/muse_metalpoorstars/final_claims.csv","work/muse_bluecompact/candidates.csv",
 "work/muse_bluecompact/passed_candidates.csv","work/muse_bluecompact/point_tier.csv",
 "work/bulge2/known_variables.csv",
 "work/muse_1043nss/master_unknowns_pre_simbad.csv","work/muse_1043nss/finalists.csv",
 "work/muse_1043colvar213/finalists.csv","work/muse_1043colvar213/unknowns.csv",
]
for f in candidates:
    p=pathlib.Path(f)
    if not p.exists():
        print("absent",f,flush=True); sources.append((f,None)); continue
    try: sources.append((f,pd.read_parquet(f) if f.endswith("parquet") else pd.read_csv(f)))
    except Exception as e: print("skip",f,e,flush=True); sources.append((f,None))
for pat in ["work/muse_wdseq/results/passers_*.parquet"]:
    for f in sorted(glob.glob(pat))[:8]:
        if f in candidates: continue
        try: sources.append((f,pd.read_parquet(f) if f.endswith("parquet") else pd.read_csv(f)))
        except Exception as e: print("skip",f,e,flush=True)
anyov=np.zeros(len(U),dtype=bool); inv=[]
seen_src=set()
for label,d in sources:
    if label in seen_src: continue
    seen_src.add(label)
    if d is None:
        inv.append((label,"NOT_CHECKED_absent_or_unreadable","")); continue
    ra,dec=get_xy(d)
    if ra is None:
        # source_id fallback (frozen: else by source_id where present)
        idc=[c for c in d.columns if c.lower() in ("gaia_source_id","source_id")]
        done=False
        if idc:
            ids=set(str(x) for x in d[idc[0]].dropna().astype(str))
            # only accept Gaia-id-like values (long digit strings)
            ids={x for x in ids if x.isdigit() and len(x)>=15}
            if ids:
                nm=U.gaia_source_id.astype(str).isin(ids).values
                print(f"{label}: source_id overlaps {int(nm.sum())} (ids {len(ids)})",flush=True)
                anyov|=nm; inv.append((label,"checked_by_source_id",str(len(ids)))); done=True
        if not done:
            inv.append((label,"NOT_CHECKED_no_ra_dec_cols",",".join(list(d.columns)[:10]))); print(label,"no ra/dec -> NOT_CHECKED",flush=True)
        continue
    nm=overlap_mask(U,ra,dec,label); anyov|=nm
    inv.append((label,"checked",str(len(d))))
U["overlap_any_prior"]=anyov
print("overlap_any_prior unique:",int(anyov.sum()),"claimed&nonoverlap:",int((U.claimed_unusual&(~U.overlap_any_prior)).sum()),flush=True)
print("strong HR nonoverlap:",int((U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)).sum()),flush=True)
U.to_parquet(OUT/"classified_unique_dedupe.parquet",index=False)
pd.DataFrame(inv,columns=["source","status","detail"]).to_csv(OUT/"dedupe_inventory.csv",index=False)
print("done")
