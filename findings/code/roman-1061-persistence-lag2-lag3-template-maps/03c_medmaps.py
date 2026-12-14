import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1061/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
T=T[~T.excluded.astype(bool)].reset_index(drop=True); T["rid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["rids"]]=z["stamps"]; valid[z["rids"]]=z["valid"]
maps={}
def medmap(lag,level,label,idx,smp):
    idx=np.asarray(idx)
    if len(idx)==0: return
    c=stamps[idx,0][valid[idx,0]]
    ctrl=np.concatenate([stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]],axis=0)
    if len(c)<15: return
    with np.errstate(all="ignore"):
        maps["lag%d|%s|%s|%s|signal_median"%(lag,level,label,smp)]=(np.nanmedian(c,axis=0)-np.nanmedian(ctrl,axis=0)).astype(np.float32)
for lag in (2,3):
    Tl=T[T.lag==lag]
    for smp,g in Tl.groupby("sample"): medmap(lag,"overall","all_%s"%smp,g.index.to_numpy(),str(smp))
    for (filt,smp),g in Tl.groupby(["filt","sample"]): medmap(lag,"filt_pooled",str(filt),g.index.to_numpy(),str(smp))
    for (det,smp),g in Tl.groupby(["det","sample"]): medmap(lag,"det_pooled","wfi%02d"%det,g.index.to_numpy(),str(smp))
    for (filt,det,smp),g in Tl.groupby(["filt","det","sample"]): medmap(lag,"filt_det","%s_wfi%02d"%(filt,det),g.index.to_numpy(),str(smp))
np.savez(W+"median_maps.npz",**maps); print("saved",len(maps))
