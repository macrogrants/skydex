import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, SZ
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapsecliptic/"; EW=ROOT+"/work/muse_eclipticpersistence/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"succ_exp":str,"succ_filt":str})
T=T[~T["excluded"].astype(bool)].copy().reset_index(drop=True)
T["tid"]=np.arange(len(T))
T.to_csv(W+"targets_kept.csv",index=False)
os.makedirs(W+"stamps_img",exist_ok=True)
jobs={}
for r in T.itertuples():
    key=(int(r.lag),int(r.prog),str(r.succ_exp),str(r.succ_filt),int(r.det))
    jobs.setdefault(key,[]).append(int(r.tid))
keys=sorted(jobs)
print("images",len(keys),"targets kept",len(T),flush=True)
for ik,key in enumerate(keys):
    lag,prog,exp,filt,det=key
    fn="%slag%d_%s_%s_wfi%02d.npz"%(W+"stamps_img/",lag,exp,filt,det)
    if os.path.exists(fn):
        print("skip done",key,flush=True); continue
    load=float(open("/proc/loadavg").read().split()[0])
    if load>=40:
        print("GATE WAIT load",load,flush=True); sys.exit(3)
    cxy=np.empty((0,2))
    for base in (W+"catxy/", EW+"catxy/"):
        cf="%s%d_%s_%s_wfi%02d.npy"%(base,prog,exp,filt,det)
        if os.path.exists(cf): cxy=np.load(cf).astype(float); break
    tr=cKDTree(cxy) if len(cxy) else None
    lkey="roman/public/%d/L2/%s_wfi%02d_%s_cal.asdf"%(prog,exp,det,filt)
    t0=time.time()
    try:
        arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    except Exception as e:
        print("FAILED",key,repr(e)[:200],flush=True); continue
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    tids=np.array(jobs[key],dtype=int)
    stamps=np.full((len(tids),3,SZ,SZ),np.nan,dtype=np.float32)
    valid=np.zeros((len(tids),3),dtype=bool)
    for ii,tid in enumerate(tids):
        r=T.iloc[tid]
        cx=int(np.floor(float(r.x)+0.5)); cy=int(np.floor(float(r.y)+0.5))
        for si,(dx,dy) in enumerate(((0,0),(37,-29),(-29,41))):
            st,ok=extract(data,dq,cx+dx,cy+dy,njy,tr)
            stamps[ii,si]=st.astype(np.float32); valid[ii,si]=ok
    np.savez(fn,tids=tids,stamps=stamps,valid=valid,njy=njy)
    print("%d/%d lag%d %s %s wfi%02d n=%d validC=%d %.1fs load=%s"%(ik+1,len(keys),lag,exp,filt,det,len(tids),int(valid[:,0].sum()),time.time()-t0,open("/proc/loadavg").read().split()[0]),flush=True)
    del data,dq,arr,stamps
print("DONE")
