import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamps_lib import AP02, AP04
ROOT="the project root"; W=ROOT+"/work/muse_lag5maps1043/"
T=pd.read_csv(W+"targets_all.csv",dtype={"succ_exp":str}); T["tid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["tids"]]=z["stamps"]; valid[z["tids"]]=z["valid"]
norm=T["normflux"].to_numpy(float)
rows=[]; maps={}
def proc(level,label,smp,tsamp,lag,idx):
    idx=np.asarray(idx,dtype=int)
    c=stamps[idx,0][valid[idx,0]]
    ctrl_list=[stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]]
    ctrl=np.concatenate(ctrl_list,axis=0) if any(len(x) for x in ctrl_list) else np.empty((0,41,41),np.float32)
    if len(c)<15 or len(ctrl)==0: return
    with np.errstate(all="ignore"):
        medsig=np.nanmedian(c,axis=0)-np.nanmedian(ctrl,axis=0)
        cn=c/norm[idx][valid[idx,0],None,None]
        ctrln=np.concatenate([(stamps[idx,1][valid[idx,1]]/norm[idx][valid[idx,1],None,None]) if valid[idx,1].any() else np.empty((0,41,41),np.float32),
                              (stamps[idx,2][valid[idx,2]]/norm[idx][valid[idx,2],None,None]) if valid[idx,2].any() else np.empty((0,41,41),np.float32)],axis=0)
        medsign=np.nanmedian(cn,axis=0)-np.nanmedian(ctrln,axis=0)
    maps["%s|%s|%s|%s|lag%d|signal_median"%(level,label,smp,tsamp,int(lag))]=medsig.astype(np.float32)
    paired=[]
    for ii in idx[valid[idx,0]]:
        cc=[float(np.nansum(stamps[ii,s][AP02])) for s in (1,2) if valid[ii,s]]
        if cc: paired.append(float(np.nansum(stamps[ii,0][AP02]))-np.mean(cc))
    paired=np.array(paired)
    rows.append(dict(level=level,group=label,sample=smp,tilesamp=tsamp,lag=int(lag),n_centre=int(len(c)),
        median_stack_A02_raw=float(np.nansum(medsig[AP02])),median_stack_A04_raw=float(np.nansum(medsig[AP04])),
        median_stack_A02_norm=float(np.nansum(medsign[AP02])),
        paired_median_A02_raw=float(np.median(paired)) if len(paired) else np.nan,
        paired_p16=float(np.percentile(paired,16)) if len(paired) else np.nan,
        paired_p84=float(np.percentile(paired,84)) if len(paired) else np.nan,
        paired_n=int(len(paired))))
for (lag,ts,smp),g in T.groupby(["lag","tilesamp","mapsample"]): proc("overall","all",str(smp),str(ts),int(lag),g.index.to_numpy())
for (lag,ts,pair,smp),g in T.groupby(["lag","tilesamp","pair_id","mapsample"]): proc("pair",str(pair),str(smp),str(ts),int(lag),g.index.to_numpy())
for (lag,ts,det,smp),g in T.groupby(["lag","tilesamp","det","mapsample"]): proc("det_pooled","wfi%02d"%int(det),str(smp),str(ts),int(lag),g.index.to_numpy())
R=pd.DataFrame(rows); R.to_csv(W+"median_table.csv",index=False)
np.savez(W+"median_maps.npz",**maps)
print(R[R.level=="overall"].to_string())
print("saved maps",len(maps))
