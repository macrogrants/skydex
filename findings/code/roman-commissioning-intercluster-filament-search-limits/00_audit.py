import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, itertools, json
cent=pd.read_csv("work/muse_icl/results/cluster_final.csv", usecols=["prog","cid","ra","dec"])
print("CENTRES", len(cent)); print(cent.groupby("prog").size().to_dict())
def sep(a,b):
    return np.hypot((a.ra-b.ra)*np.cos(np.radians((a.dec+b.dec)/2))*3600,(a.dec-b.dec)*3600)
rows=[]
for p,g in cent.groupby("prog"):
    g=g.reset_index(drop=True)
    for i,j in itertools.combinations(range(len(g)),2):
        rows.append((int(p),g.cid[i],g.cid[j],float(sep(g.iloc[i],g.iloc[j]))))
    # directed NN
    if len(g)>1:
        for i in range(len(g)):
            d=[(float(sep(g.iloc[i],g.iloc[j])),j) for j in range(len(g)) if j!=i]
            dmin,jmin=min(d); print(f"NN {p} {g.cid[i]} -> {g.cid[jmin]} sep={dmin:.1f}")
r=pd.DataFrame(rows,columns=["prog","a","b","sep_arcsec"]).sort_values(["prog","sep_arcsec"])
r.to_csv("work/muse_filaments/results/audit_pairs_all.csv",index=False)
print(r.to_string())
for p in [1049,1061,1062,1084]:
    f=f"work/muse_clusters/cat/sample2_{p}.parquet"
    df=pd.read_parquet(f)
    print(f"\nPROG {p} n={len(df)} cols={list(df.columns)}")
    print(df.dtypes.to_string())
    for c in ["ra","dec"]:
        if c in df: print(c, float(df[c].min()), float(df[c].max()))
    # counts within 180arcsec of each verified centre (footprint presence only)
    g=cent[cent.prog==p]
    if "ra" in df and len(g):
        ra=df.ra.values; dec=df.dec.values
        for _,row in g.iterrows():
            d=np.hypot((ra-row.ra)*np.cos(np.radians(row.dec))*3600,(dec-row.dec)*3600)
            print(f" centre {row.cid} n180={int((d<180).sum())} n60={int((d<60).sum())}")
