import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, sys, numpy as np, pandas as pd
LAG=sys.argv[1]
assert LAG in ("9",), LAG
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapskep/"
T=pd.read_csv(W+"targets_lag%s.csv"%LAG,dtype={"prog":str}); T["tid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img_lag%s/*.npz"%LAG)):
    z=np.load(fn); stamps[z["tids"]]=z["stamps"]; valid[z["tids"]]=z["valid"]
maps={}
def medmap(level,label,idx,smp_override=None):
    smp=smp_override or str(T["sample"].iloc[idx[0]])
    c=stamps[idx,0][valid[idx,0]]; ctrl=np.concatenate([stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]],axis=0)
    if len(c)<15: return
    with np.errstate(all="ignore"):
        maps["%s|%s|%s|signal_median"%(level,label,smp)]=(np.nanmedian(c,axis=0)-np.nanmedian(ctrl,axis=0)).astype(np.float32)
for smp,g in T.groupby("sample"):
    medmap("overall","all_%s"%smp,g.index.to_numpy())
for (det,smp),g in T.groupby(["det","sample"]):
    medmap("det_pooled","wfi%02d"%det,g.index.to_numpy())
P=T[T["sample"]=="primary"]; Pcl=P[(~P["contam_mid1"].astype(bool))&(~P["contam_mid2"].astype(bool))&(~P["contam_mid3"].astype(bool))&(~P["contam_mid4"].astype(bool))&(~P["contam_mid5"].astype(bool))&(~P["contam_mid6"].astype(bool))&(~P["contam_mid7"].astype(bool))&(~P["contam_mid8"].astype(bool))&(~P["contam9_direct"].astype(bool))]
medmap("clean_pooled","primary_clean",Pcl.index.to_numpy(),smp_override="primary_clean")
np.savez(W+"median_maps_lag%s.npz"%LAG,**maps); print("saved",len(maps))
