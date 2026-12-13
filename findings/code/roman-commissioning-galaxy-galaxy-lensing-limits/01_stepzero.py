import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
rows=[]
for prog in ["1062","1084"]:
    d=pd.read_parquet(f"work/muse_shear2pt/results/sources_{prog}.parquet")
    print(prog,"shear sources cols",list(d.columns),flush=True)
    for lo,hi in [(17,18),(18,19),(19,20),(20,21),(21,22),(22,23)]:
        m=(d.m158>=lo)&(d.m158<hi)
        ext=int((m&(d.frac_ext>=0.5)&(d.semi_med>=0.20)&(d.nn_med>=1.0)&(d.eabs_c<0.9)).sum())
        rows.append(dict(prog=prog,kind="shape_extended",lo=lo,hi=hi,n=int(m.sum()),n_ext_cuts=ext))
    # isolation counts on sample2 (positions/mags only), lens candidates = shape-extended cuts above applied per row
    cand=d[(d.m158>=18)&(d.m158<22)&(d.frac_ext>=0.5)&(d.semi_med>=0.20)&(d.nn_med>=1.0)&(d.eabs_c<0.9)].copy()
    S=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    dec0=np.radians(np.median(S.dec.values))
    def xy(ra,dec): return np.column_stack([np.asarray(ra)*np.cos(dec0),np.asarray(dec)])
    tree=cKDTree(xy(S.ra.values,S.dec.values))
    # query neighbours within 60 arcsec for candidates in chunks
    idxs=tree.query_ball_point(xy(cand.ra.values,cand.dec.values),r=60/3600.0)
    mags=S.m158.values; cra=cand.ra.values; cdec=cand.dec.values; cmag=cand.m158.values
    # candidate itself is a sample2 row but identity by position approx: exclude neighbours within 1 arcsec as self
    for rad,dmag in [(30,1.0),(60,1.0),(60,0.0)]:
        pass
    keep30=np.ones(len(cand),bool); keep60=np.ones(len(cand),bool); keep60b=np.ones(len(cand),bool)
    Smag=mags
    for i,nb in enumerate(idxs):
        if not nb: continue
        nb=np.asarray(nb)
        dra=(S.ra.values[nb]-cra[i])*np.cos(dec0)*3600; ddec=(S.dec.values[nb]-cdec[i])*3600
        r=np.hypot(dra,ddec); mm=Smag[nb]
        bad=(r>1.0)&(r<=30)&(mm<=cmag[i]+1.0)
        if bad.any(): keep30[i]=False
        bad60=(r>1.0)&(mm<=cmag[i]+1.0)
        if bad60.any(): keep60[i]=False
        bad60b=(r>1.0)&(mm<cmag[i])
        if bad60b.any(): keep60b[i]=False
    cand["iso30"]=keep30; cand["iso60"]=keep60; cand["iso60_brighter"]=keep60b
    for lo,hi in [(18,20),(20,21),(21,22)]:
        m=(cand.m158.values>=lo)&(cand.m158.values<hi)
        rows.append(dict(prog=prog,kind="lens_iso30_dm1",lo=lo,hi=hi,n=int(m.sum()),n_ext_cuts=int((m&keep30).sum())))
        rows.append(dict(prog=prog,kind="lens_iso60_dm1",lo=lo,hi=hi,n=int(m.sum()),n_ext_cuts=int((m&keep60).sum())))
        rows.append(dict(prog=prog,kind="lens_iso60_brighter",lo=lo,hi=hi,n=int(m.sum()),n_ext_cuts=int((m&keep60b).sum())))
    print(prog,"cand",len(cand),"iso60",int(keep60.sum()),flush=True)
pd.DataFrame(rows).to_csv("work/muse_gglens/results/stepzero_counts.csv",index=False)
print(pd.DataFrame(rows).to_string())
