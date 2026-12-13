import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
cent=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
print("CENTRES from muse_clusterLF clusters_final.csv (ra_used/dec_used):", len(cent))
print(cent.groupby("prog").size().to_dict())
print(cent[["cluster_id","prog","name","ra_used","dec_used","parent_ra","parent_dec","z","C1c"]].to_string())
# parent Abell centre differs (ACT-CL projected entry); audit both geometrically
annuli=[(0,30),(30,90),(90,180),(180,360),(360,600)]
rows=[]
for prog in [1049,1061,1062,1084]:
    df=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    print(f"\nPROG {prog} n={len(df)} cols={list(df.columns)}")
    print(df.dtypes.to_string())
    ra=df.ra.values.astype(float); dec=df.dec.values.astype(float)
    print("ra range", float(np.nanmin(ra)), float(np.nanmax(ra)), "dec range", float(np.nanmin(dec)), float(np.nanmax(dec)))
    g=cent[cent.prog==prog]
    for _,c in g.iterrows():
        # both centres for Abell row
        variants=[("used", float(c.ra_used), float(c.dec_used))]
        if prog==1061:
            variants.append(("parent_ACT", float(c.parent_ra), float(c.parent_dec)))
        for lab,ra0,dec0 in variants:
            cd=np.cos(np.radians(dec0))
            x=(ra-ra0)*cd*3600.0; y=(dec-dec0)*3600.0; r=np.hypot(x,y)
            near=r<800
            tree=cKDTree(np.c_[x[near],y[near]]) if near.sum()>10 else None
            out=dict(prog=prog,cid=c.cluster_id,variant=lab,ra=ra0,dec=dec0)
            for (r0,r1) in annuli:
                m=(r>=r0)&(r<r1); out[f"n_{r0}_{r1}"]=int(m.sum())
                # coverage: test points 6 radial x 36 phi in annulus, nearest sample source <45 arcsec
                if tree is not None and r1>r0:
                    rr=r0+(np.arange(6)+0.5)*(r1-r0)/6.0; ph=np.arange(36)*2*np.pi/36
                    tx=(rr[:,None]*np.cos(ph)[None,:]).ravel(); ty=(rr[:,None]*np.sin(ph)[None,:]).ravel()
                    d,_=tree.query(np.c_[tx,ty])
                    out[f"cov_{r0}_{r1}"]=float(np.mean(d<45))
                else:
                    out[f"cov_{r0}_{r1}"]=np.nan
            # nearest other verified centre (used centres, same prog)
            others=g[g.cluster_id!=c.cluster_id]
            if len(others):
                dother=np.hypot((others.ra_used.values-ra0)*cd*3600,(others.dec_used.values-dec0)*3600)
                j=int(np.argmin(dother)); out["nn_other_arcsec"]=float(dother[j]); out["nn_other"]=str(others.cluster_id.values[j])
            else:
                out["nn_other_arcsec"]=np.nan; out["nn_other"]=""
            rows.append(out)
            print(out)
pd.DataFrame(rows).to_csv("work/muse_clusteraz/results/audit_geometry.csv",index=False)
print("audit done (no azimuthal/harmonic quantities computed)")
