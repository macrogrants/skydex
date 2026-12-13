import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
# Post-hoc diagnostic (2026-12-13, after frozen injections seen; NOT used in
# the frozen verdict): same protocol but tighter groups (sigma_pos=150",
# sigma_pm=1 mas/yr), to measure sensitivity to compact groups at the same
# frozen metric. Seeds offset +2000 so realisations differ from 02/05.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from collections import deque
ROOT="."; OUT=f"{ROOT}/work/muse_movinggroups"
POS_SCALE, PM_SCALE, EPS, MIN_SAMP = 300.0, 4.0, 1.0, 4
def scaled(ra,dec,a,c):
    ra0,dec0=np.median(ra),np.median(dec)
    return np.column_stack([(ra-ra0)*np.cos(np.radians(dec0))*3600/POS_SCALE,(dec-dec0)*3600/POS_SCALE,a/PM_SCALE,c/PM_SCALE])
def dbscan(z):
    tree=cKDTree(z); neigh=tree.query_ball_point(z,r=EPS); n=len(z)
    core=np.array([len(v)>=MIN_SAMP for v in neigh]); lab=np.full(n,-1)
    cid=0
    for i in range(n):
        if lab[i]!=-1 or not core[i]: continue
        lab[i]=cid; dq=deque([i])
        while dq:
            j=dq.popleft()
            for m in neigh[j]:
                if lab[m]==-1:
                    lab[m]=cid
                    if core[m]: dq.append(m)
        cid+=1
    return lab
samples=pd.read_parquet(f"{OUT}/samples.parquet"); rows=[]
for field in ["COSMOS","Kepler"]:
    df=samples[samples.field==field].reset_index(drop=True)
    ra=df.ra.to_numpy(float); dec=df.dec.to_numpy(float); pmra=df.pmra.to_numpy(float); pmdec=df.pmdec.to_numpy(float)
    for ninj in [8,12,20]:
        for t in range(10):
            rng=np.random.default_rng(20261213+3000+t); perm=rng.permutation(len(df))
            a_,c_=pmra[perm],pmdec[perm]; base=rng.integers(0,len(df)); basep=rng.integers(0,len(df))
            c0=np.cos(np.radians(dec[basep])); sx=rng.normal(0,1,ninj); sy=rng.normal(0,1,ninj)
            i_ra=ra[basep]+(sx*150.0/3600)/max(c0,1e-6); i_dec=dec[basep]+sy*150.0/3600
            i_a=a_[base]+rng.normal(0,1.0,ninj); i_c=c_[base]+rng.normal(0,1.0,ninj)
            RA=np.concatenate([ra,i_ra]); DEC=np.concatenate([dec,i_dec]); A=np.concatenate([a_,i_a]); C=np.concatenate([c_,i_c])
            lab=dbscan(scaled(RA,DEC,A,C)); il=lab[len(df):]
            vals,counts=np.unique(il[il>=0],return_counts=True) if (il>=0).any() else (np.array([]),np.array([]))
            if len(vals):
                k=int(np.argmax(counts)); cl=int(vals[k]); frac=float(counts[k])/ninj; csize=int((lab==cl).sum())
            else:
                cl=-1; frac=0.0; csize=0
            rows.append(dict(field=field,N_inj=ninj,trial=t,plurality_frac=frac,cluster_N=csize,merged_bulk=bool(csize>200)))
            print(field,ninj,t,frac,csize,flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/injections_tight_diag.csv",index=False)
print("DONE")
