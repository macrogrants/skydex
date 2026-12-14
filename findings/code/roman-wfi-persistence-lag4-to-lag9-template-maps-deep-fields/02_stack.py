import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, SZ
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapsdeep/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
T=T[~T.excluded.astype(bool)].reset_index(drop=True)
T["rid"]=np.arange(len(T))
os.makedirs(W+"stamps_img",exist_ok=True)
jobs={}
for r in T.itertuples():
    key=(int(r.lag),str(r.prog),str(r.succ_exp),str(r.filt),int(r.det))
    jobs.setdefault(key,[]).append(int(r.rid))
keys=sorted(jobs)
print("images",len(keys),"targets(kept rows)",len(T),flush=True)
for ik,key in enumerate(keys):
    lag,prog,exp,filt,det=key
    fn="%slag%d_%s_%s_wfi%02d.npz"%(W+"stamps_img/",lag,exp,prog,det)
    if os.path.exists(fn): continue
    load=float(open("/proc/loadavg").read().split()[0])
    if load>=40:
        print("GATE WAIT load",load,flush=True); sys.exit(3)
    lkey="roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(prog,exp,det,filt)
    t0=time.time()
    try:
        arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    except Exception as e:
        print("FAILED",key,repr(e)[:160],flush=True); continue
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    rids=np.array(jobs[key],dtype=int)
    stamps=np.full((len(rids),3,SZ,SZ),np.nan,dtype=np.float32)
    valid=np.zeros((len(rids),3),dtype=bool)
    for ii,rid in enumerate(rids):
        r=T.iloc[rid]
        cx=int(np.floor(float(r.x)+0.5)); cy=int(np.floor(float(r.y)+0.5))
        for si,(dx,dy) in enumerate(((0,0),(37,-29),(-29,41))):
            st,ok=extract(data,dq,cx+dx,cy+dy,njy)
            stamps[ii,si]=st.astype(np.float32); valid[ii,si]=ok
    np.savez(fn,rids=rids,stamps=stamps,valid=valid,njy=njy,tids=T["tid"].to_numpy()[rids])
    print("%d/%d lag%d %s wfi%02d n=%d validC=%d %.1fs load=%s"%(ik+1,len(keys),lag,exp,det,len(rids),int(valid[:,0].sum()),time.time()-t0,open("/proc/loadavg").read().split()[0]),flush=True)
    del data,dq,arr,stamps
print("DONE")
