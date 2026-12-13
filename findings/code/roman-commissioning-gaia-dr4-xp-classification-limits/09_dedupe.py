import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, pathlib, glob
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaia4xp")
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def load_ra_dec(f):
    if f.endswith(".parquet"): df=pq.read_table(f).to_pandas()
    else: df=pd.read_csv(f, low_memory=False)
    if "ra" in df and "dec" in df: return df[["ra","dec"]].copy()
    if "ra_deg" in df: return pd.DataFrame({"ra":df.ra_deg,"dec":df.dec_deg})
    return None
LISTS={
 "wdseq":"work/muse_wdseq/results/passers_{p}.parquet",
 "wdseq_gaia":"work/muse_wdseq/results/passers_gaia_{p}.parquet",
 "metalpoor_final":"work/muse_metalpoorstars/final_claims.csv",
 "metalpoor_gaia":"work/muse_metalpoorstars/gaia_passers.csv",
 "metalpoor_box":"work/muse_metalpoorstars/box_passers.csv",
 "bluecompact_cand":"work/muse_bluecompact/candidates.csv",
 "bluecompact_passed":"work/muse_bluecompact/passed_candidates.csv",
 "bluecompact_point":"work/muse_bluecompact/point_tier.csv",
}
# pm lists per prog where available
PM={1049:"work/pm/cosmos/pm_all.parquet",1062:"work/pm/edfs1062/pm_all.parquet"}
C=pd.read_parquet(OUT/"classified_real.parquet")
# unique-source view: dedupe roman rows within 1 arcsec per prog keeping highest sn_f158: use rounding + gaia id grouping simple: sort by sn desc, greedy via KDTree kept set
def dedupe_unique(df):
    out=[]
    for prog,g in df.groupby("prog"):
        g=g.sort_values("sn_f158",ascending=False).reset_index(drop=True)
        kept=[]; keptpos=[]
        for i,row in g.iterrows():
            if keptpos:
                kp=np.array(keptpos); d=np.hypot((row.ra-kp[:,0])*np.cos(np.radians(row.dec)), row.dec-kp[:,1])*3600
                if (d<1.0).any(): continue
            kept.append(i); keptpos.append((row.ra,row.dec))
        out.append(g.loc[kept])
    return pd.concat(out,ignore_index=True)
U=dedupe_unique(C)
print("unique roman matched sources",len(U),"of rows",len(C))
U.to_parquet(OUT/"classified_unique.parquet",index=False)
# dedupe flags on unique set
for name in LISTS: U[f"overlap_{name}"]=False
U["overlap_pm"]=False
for prog in [1049,1062,1084]:
    sel=U.prog.astype(str)==str(prog); sub=U[sel]
    if len(sub)==0: continue
    tree_q=sph(sub.ra.values,sub.dec.values)
    def flag(name, tab):
        if tab is None or len(tab)==0: return
        tab=tab.dropna(subset=["ra","dec"])
        if len(tab)==0: return
        tr=cKDTree(sph(tab.ra.values,tab.dec.values)); dist,_=tr.query(tree_q,k=1); sep=dist*206265
        U.loc[sel,name]=(sep<2.0)
        print(prog,name,"tabrows",len(tab),"overlap<2as",int((sep<2.0).sum()),flush=True)
    for name,pat in LISTS.items():
        f=pat.format(p=prog) if "{p}" in pat else pat
        if name.startswith("metalpoor") or name.startswith("bluecompact"):
            tab=load_ra_dec(f)
            if tab is not None and "prog" in pd.read_csv(f,nrows=1).columns:
                full=pd.read_csv(f,low_memory=False); tab=full[full.prog.astype(str)==str(prog)][["ra","dec"]]
        else:
            tab=load_ra_dec(f)
        flag(f"overlap_{name}",tab)
    if prog in PM:
        try:
            pm=pq.read_table(PM[prog]).to_pandas(); print(prog,"pm cols",list(pm.columns)[:15],"rows",len(pm),flush=True)
            tab=load_ra_dec(PM[prog])
            # pm_all may have ra/dec under other names; print only
            if tab is None: print(" pm ra/dec not found, cols:",list(pm.columns))
            flag("overlap_pm",tab)
        except Exception as e: print(prog,"pm err",e)
U["overlap_any_prior"]=U[[c for c in U.columns if c.startswith("overlap_") and c!="overlap_any_prior"]].any(axis=1)
U.to_parquet(OUT/"classified_unique_dedupe.parquet",index=False)
U.to_csv(OUT/"classified_unique_dedupe.csv",index=False)
print("\nclass counts unique:")
print(U.groupby(["prog","xp_class"]).size().to_string())
cl=U[U.claimed_unusual]
print("\nclaimed unusual unique",len(cl), cl.xp_class.value_counts().to_dict())
print("claimed not overlap_any",int((cl.claimed_unusual&~cl.overlap_any_prior).sum()), cl.loc[~cl.overlap_any_prior,"xp_class"].value_counts().to_dict() if (~cl.overlap_any_prior).sum() else {})
print("overlap breakdown claimed:", {c:int(cl[c].sum()) for c in cl.columns if c.startswith("overlap_")})
U[U.claimed_unusual&~U.overlap_any_prior].to_csv(OUT/"claimed_prededupe_pixelset.csv",index=False)
print("done")
