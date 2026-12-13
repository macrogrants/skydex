import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def nearest(df,ra,dec):
    if df is None or not len(df): return np.full(len(ra),np.inf)
    tree=cKDTree(sph(df.ra.values,df.dec.values)); dist,_=tree.query(sph(ra,dec),k=1); return dist*206265
P=pd.read_csv("work/muse_halogiants/gaia_passers.csv",dtype={"prog":str})
lists={}
try: lists["metalpoor"]=pd.read_csv("work/muse_metalpoorstars/final_claims.csv",dtype={"prog":str})
except Exception as e: print("metalpoor claims unreadable",e)
try: lists["bc_point"]=pd.read_csv("work/muse_bluecompact/point_tier.csv",dtype={"prog":str})
except Exception as e: print("bc_point unreadable",e)
try: lists["bc_prim"]=pd.read_csv("work/muse_bluecompact/candidates.csv",dtype={"prog":str})
except Exception as e: print("bc_prim unreadable",e)
try: lists["carbon"]=pd.read_csv("work/muse_carbonstars/candidates_carbon.csv",dtype={"prog":str})
except Exception as e: print("carbon unreadable",e)
wd=[]
for prog in ("1062","1084","1049"):
    try:
        w=pd.read_parquet(f"work/muse_wdseq/results/passers_{prog}.parquet"); wd.append(w[["ra","dec"]].assign(prog=prog))
    except Exception as e: print("wdseq",prog,"unreadable",e)
if wd: lists["wdseq"]=pd.concat(wd,ignore_index=True)
for name,df in lists.items():
    # per-prog nearest where prog column exists and matches passers prog; else global (positions are field-unique anyway)
    if "prog" in df.columns and set(df.prog.astype(str))<= {"1062","1084","1049"}:
        sep=np.full(len(P),np.inf)
        for prog,g in P.groupby("prog"):
            sub=df[df.prog.astype(str)==prog]
            if len(sub): sep[g.index.values]=nearest(sub,g.ra.values,g.dec.values)
        P[f"{name}_sep"]=sep
    else:
        P[f"{name}_sep"]=nearest(df,P.ra.values,P.dec.values)
    P[f"{name}_overlap"]=P[f"{name}_sep"]<2.0
    print(name,"rows",len(df),"passer overlaps<2as",int(P[f"{name}_overlap"].sum()),"by prog",P.groupby("prog")[f"{name}_overlap"].sum().to_dict())
overlap_cols=[c for c in P.columns if c.endswith("_overlap")]
P["any_dedupe_overlap"]=P[overlap_cols].any(axis=1) if overlap_cols else False
P.to_csv("work/muse_halogiants/gaia_passers_dedupe.csv",index=False)
rows=[]
g_all=P[P.gaia_tier=="TIER_G"].sort_values("sn_f158",ascending=False)
print("TIER_G total",len(g_all))
take=g_all.head(40).copy(); take["pixel_group"]="tierG_top40"; rows.append(take)
for prog,g in P.groupby("prog"):
    q=g[(g.tierP_eligible==True)&(g.any_dedupe_overlap==False)].sort_values("sn_f158",ascending=False).head(15).copy()
    q["pixel_group"]="tierP_top15"; rows.append(q)
    print(prog,"tierP pixel n (excl dedupe overlaps)",len(q))
X=pd.concat([r for r in rows if len(r)],ignore_index=True) if rows else pd.DataFrame()
print("pixel set",len(X), X.groupby(["prog","pixel_group"]).size().to_dict() if len(X) else "empty")
X.to_csv("work/muse_halogiants/pixel_set.csv",index=False)
for prog,g in P.groupby("prog"):
    tree=cKDTree(sph(g.ra.values,g.dec.values)); dist,_=tree.query(sph(g.ra.values,g.dec.values),k=2)
    print(prog,"self NN<1as rows",int((dist[:,1]*206265<1).sum()),"of",len(g))
print("DONE04")
