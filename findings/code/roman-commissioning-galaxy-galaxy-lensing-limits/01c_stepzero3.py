import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
rows=[]
for prog in ["1062","1084"]:
    d=pd.read_parquet(f"work/muse_shear2pt/results/sources_{prog}.parquet")
    cand=d[(d.m158>=18)&(d.m158<22)&(d.frac_ext>=0.5)&(d.semi_med>=0.20)&(d.nn_med>=1.0)&(d.eabs_c<0.9)&(d.n_det>=1)].copy().reset_index(drop=True)
    S=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    dec0=np.radians(np.median(S.dec.values))
    def xy(ra,dec): return np.column_stack([np.asarray(ra)*np.cos(dec0),np.asarray(dec)])
    tree=cKDTree(xy(S.ra.values,S.dec.values)); ctree=cKDTree(xy(cand.ra.values,cand.dec.values))
    idxs=tree.query_ball_point(xy(cand.ra.values,cand.dec.values),r=30/3600.0)
    cidx=ctree.query_ball_point(xy(cand.ra.values,cand.dec.values),r=20/3600.0)
    F=np.ones(len(cand),bool); D=np.ones(len(cand),bool)
    for i,nb in enumerate(idxs):
        if nb:
            nb=np.asarray(nb); r=np.hypot((S.ra.values[nb]-cand.ra.values[i])*np.cos(dec0)*3600,(S.dec.values[nb]-cand.dec.values[i])*3600)
            if ((r>1.0)&(S.m158.values[nb]<=20.0)).any(): F[i]=False
        cn=cidx[i]
        if cn:
            cn=np.asarray(cn); r=np.hypot((cand.ra.values[cn]-cand.ra.values[i])*np.cos(dec0)*3600,(cand.dec.values[cn]-cand.dec.values[i])*3600)
            if ((r>1.0)&(r<=20)).any(): D[i]=False
    for name,v in [("F_only",F),("D_only",D),("F_and_D",F&D)]:
        for lo,hi in [(18,20),(20,21),(21,22)]:
            m=(cand.m158.values>=lo)&(cand.m158.values<hi)
            rows.append(dict(prog=prog,variant=name,lo=lo,hi=hi,n=int(m.sum()),n_iso=int((m&v).sum())))
    print(prog,flush=True)
pd.DataFrame(rows).to_csv("work/muse_gglens/results/stepzero3_counts.csv",index=False)
print(pd.DataFrame(rows).to_string())
