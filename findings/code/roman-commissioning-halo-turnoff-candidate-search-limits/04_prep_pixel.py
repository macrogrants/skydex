import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def nearest(df, ra, dec):
    if not len(df): return np.full(len(ra),np.inf)
    tree=cKDTree(sph(df.ra.values,df.dec.values)); dist,_=tree.query(sph(ra,dec),k=1); return dist*206265
P=pd.read_csv("work/muse_metalpoorstars/gaia_passers.csv",dtype={"prog":str})
pt=pd.read_csv("work/muse_bluecompact/point_tier.csv",dtype={"prog":str})
prim=pd.read_csv("work/muse_bluecompact/candidates.csv",dtype={"prog":str})
print("bluecompact point_tier",len(pt),pt.prog.value_counts().to_dict(),"primary",len(prim),prim.prog.value_counts().to_dict() if "prog" in prim else "no prog col")
P["bc_point_sep"]=nearest(pt,P.ra.values,P.dec.values)
P["bc_prim_sep"]=nearest(prim,P.ra.values,P.dec.values)
P["bc_point_overlap"]=P.bc_point_sep<2.0; P["bc_prim_overlap"]=P.bc_prim_sep<2.0
for prog,g in P.groupby("prog"):
    print(prog,"n",len(g),"bc_point_overlap<2as",int(g.bc_point_overlap.sum()),"bc_prim_overlap",int(g.bc_prim_overlap.sum()))
P.to_csv("work/muse_metalpoorstars/gaia_passers_dedupe.csv",index=False)
# pixel set per RULES sec6
rows=[]
sup=P[(P.gaia_tier=="SUPPORTED")&(P._tier=="A")].sort_values("sn_f158",ascending=False)
print("SUPPORTED TierA total",len(sup))
take=sup.head(60).copy(); take["pixel_group"]="supported_top60"; rows.append(take)
for prog,g in P.groupby("prog"):
    q=g[(g.gaia_tier=="INCONCLUSIVE")&(g._tier.isin(["A","B"]))].sort_values("_sigsum",ascending=False).head(15).copy()
    q["pixel_group"]="inconclusive_top15"; rows.append(q)
X=pd.concat(rows,ignore_index=True)
# drop bluecompact primary overlaps from pixel set? RULES: primary overlaps excluded from claims; keep flagged but mark
print("pixel set",len(X),X.groupby(["prog","pixel_group"]).size().to_dict())
print("pixel set bc_prim overlaps",int(X.bc_prim_overlap.sum()),"bc_point",int(X.bc_point_overlap.sum()))
X.to_csv("work/muse_metalpoorstars/pixel_set.csv",index=False)
# near-duplicate check within box passers per prog (1 arcsec)
for prog,g in P.groupby("prog"):
    tree=cKDTree(sph(g.ra.values,g.dec.values)); dist,_=tree.query(sph(g.ra.values,g.dec.values),k=2)
    print(prog,"self NN<1as rows",int((dist[:,1]*206265<1).sum()),"of",len(g))
print("DONE04")
