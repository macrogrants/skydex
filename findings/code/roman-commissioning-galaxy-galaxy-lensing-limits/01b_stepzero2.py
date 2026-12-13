import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
rows=[]
for prog in ["1062","1084"]:
    d=pd.read_parquet(f"work/muse_shear2pt/results/sources_{prog}.parquet")
    cand=d[(d.m158>=18)&(d.m158<22)&(d.frac_ext>=0.5)&(d.semi_med>=0.20)&(d.nn_med>=1.0)&(d.eabs_c<0.9)].copy().reset_index(drop=True)
    S=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    dec0=np.radians(np.median(S.dec.values))
    def xy(ra,dec): return np.column_stack([np.asarray(ra)*np.cos(dec0),np.asarray(dec)])
    tree=cKDTree(xy(S.ra.values,S.dec.values))
    idxs=tree.query_ball_point(xy(cand.ra.values,cand.dec.values),r=60/3600.0)
    Sm=S.m158.values; Sra=S.ra.values; Sdec=S.dec.values
    variants={k:np.ones(len(cand),bool) for k in ["A_m20_60","C_dm2_60","E_m21_30","Dcand20","F_m20_30"]}
    # cand tree for D
    ctree=cKDTree(xy(cand.ra.values,cand.dec.values))
    cidx=ctree.query_ball_point(xy(cand.ra.values,cand.dec.values),r=20/3600.0)
    for i,nb in enumerate(idxs):
        if nb:
            nb=np.asarray(nb); r=np.hypot((Sra[nb]-cand.ra.values[i])*np.cos(dec0)*3600,(Sdec[nb]-cand.dec.values[i])*3600); mm=Sm[nb]; cm=cand.m158.values[i]; ok=r>1.0
            if (ok&(r<=60)&(mm<=20.0)).any(): variants["A_m20_60"][i]=False
            if (ok&(r<=60)&(mm<=cm-2.0)).any(): variants["C_dm2_60"][i]=False
            if (ok&(r<=30)&(mm<=21.0)).any(): variants["E_m21_30"][i]=False
            if (ok&(r<=30)&(mm<=20.0)).any(): variants["F_m20_30"][i]=False
        cn=cidx[i]
        if cn:
            cn=np.asarray(cn); r=np.hypot((cand.ra.values[cn]-cand.ra.values[i])*np.cos(dec0)*3600,(cand.dec.values[cn]-cand.dec.values[i])*3600)
            if ((r>1.0)&(r<=20)).any(): variants["Dcand20"][i]=False
    for k,v in variants.items():
        for lo,hi in [(18,20),(20,21),(21,22)]:
            m=(cand.m158.values>=lo)&(cand.m158.values<hi)
            rows.append(dict(prog=prog,variant=k,lo=lo,hi=hi,n=int(m.sum()),n_iso=int((m&v).sum())))
    print(prog, {k:int(v.sum()) for k,v in variants.items()}, flush=True)
pd.DataFrame(rows).to_csv("work/muse_gglens/results/stepzero2_counts.csv",index=False)
print(pd.DataFrame(rows).to_string())
