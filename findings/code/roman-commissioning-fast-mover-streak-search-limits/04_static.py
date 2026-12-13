import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
# usage: 04_static.py <prog>; adds n_other_exp (0.6 arcsec, S/N>=8 rows in other exposures) to passers
import sys, glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
prog=sys.argv[1]; W="work/muse_streaks"; slimdir="work/movers/cat/1020" if prog=="1020" else f"{W}/cat{prog}_slim"
expfile=f"{W}/exposures_{prog}_all.csv" if prog=="1020" else f"{W}/exposures_1084_subset.csv"
EX=pd.read_csv(expfile); exps=list(EX.exp); expmap={e:i for i,e in enumerate(exps)}
P=pd.read_parquet(f"{W}/{prog}_passers.parquet")
print(prog,"passers",len(P),flush=True)
if len(P)==0:
    P["n_other_exp"]=0; P["is_static"]=False; P.to_parquet(f"{W}/{prog}_candidates.parquet",index=False); sys.exit(0)
vecs=[]; eids=[]
for f in sorted(glob.glob(slimdir+"/*.parquet")):
    b=os.path.basename(f)[:-8]; exp=b.rsplit("_",1)[0]
    if exp not in expmap: continue
    d=pd.read_parquet(f,columns=["ra_psf","dec_psf","psf_flux","psf_flux_err"])
    snv=d["psf_flux"].values.astype(float)/np.where(d["psf_flux_err"].values.astype(float)>0,d["psf_flux_err"].values.astype(float),np.nan)
    m=np.isfinite(snv)&(snv>=8)
    fin=m&np.isfinite(d["ra_psf"].values)&np.isfinite(d["dec_psf"].values)
    ra=np.radians(d["ra_psf"].values[fin]); dec=np.radians(d["dec_psf"].values[fin]); m=fin
    vecs.append(np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]); eids.append(np.full(m.sum(),expmap[exp],dtype=np.int32))
V=np.vstack(vecs); E=np.concatenate(eids); del vecs,eids
print("static reference rows",len(V),flush=True)
tree=cKDTree(V)
ra=np.radians(P["ra_psf"].values); dec=np.radians(P["dec_psf"].values)
Q=np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
theta=np.radians(0.6/3600.0); chord=2*np.sin(theta/2)
# kNN (k=48) distinct-other-exposure count within 0.6 arcsec: repeat detections of a
# static source sit at ~0 distance, so they are always among the nearest neighbours;
# this bounds memory for large passer counts (ball queries return ~100 hits/static row).
K=48
dd,ii=tree.query(Q,k=K,workers=1)
own=P["eidx"].values.astype(int); en=E[ii]; within=dd<=chord
noth=np.zeros(len(P),dtype=int)
for i in range(len(P)):
    ee=set(en[i][within[i]].tolist()); ee.discard(int(own[i])); noth[i]=len(ee)
    if i%200000==0: print("static",i,flush=True)
P["n_other_exp"]=noth; P["is_static"]=P["n_other_exp"]>=2
P.to_parquet(f"{W}/{prog}_candidates.parquet",index=False)
print(prog,"candidates nonstatic",int((~P.is_static).sum()),"static",int(P.is_static.sum()))
