import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapsm13/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
T=T[~T.excluded.astype(bool)].reset_index(drop=True); T["rid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["rids"]]=z["stamps"]; valid[z["rids"]]=z["valid"]
maps={}
def medmap(lag,level,label,idx):
    smp=str(T["sample"].iloc[idx[0]])
    c=stamps[idx,0][valid[idx,0]]; ctrl=np.concatenate([stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]],axis=0)
    if len(c)<15: return
    with np.errstate(all="ignore"):
        maps["lag%d|%s|%s|%s|signal_median"%(lag,level,label,smp)]=(np.nanmedian(c,axis=0)-np.nanmedian(ctrl,axis=0)).astype(np.float32)
for lag in (2,3):
    Tl=T[T.lag==lag]
    for smp,g in Tl.groupby("sample"): medmap(lag,"overall","all",g.index.to_numpy())
    for (block,smp),g in Tl.groupby(["block","sample"]): medmap(lag,"block",str(block),g.index.to_numpy())
    for (det,smp),g in Tl.groupby(["det","sample"]): medmap(lag,"det_pooled","wfi%02d"%int(det),g.index.to_numpy())
    for (block,det,smp),g in Tl.groupby(["block","det","sample"]): medmap(lag,"det_block","%s_wfi%02d"%(block,int(det)),g.index.to_numpy())
np.savez(W+"median_maps.npz",**maps); print("saved",len(maps))
