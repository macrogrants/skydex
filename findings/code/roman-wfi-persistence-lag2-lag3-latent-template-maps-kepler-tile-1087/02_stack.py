import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, SZ
LAG=sys.argv[1]
assert LAG in ("2","3"), LAG
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapskep/"
T=pd.read_csv(W+"targets_lag%s.csv"%LAG,dtype={"prog":str})
T["tid"]=np.arange(len(T))
SD=W+"stamps_img_lag%s/"%LAG
os.makedirs(SD,exist_ok=True)
jobs={}
for r in T.itertuples():
    key=(str(r.prog),str(r.succ_exp),str(r.filt),int(r.det))
    jobs.setdefault(key,[]).append(int(r.tid))
keys=sorted(jobs)
print("images",len(keys),"targets",len(T),flush=True)
for ik,key in enumerate(keys):
    prog,exp,filt,det=key
    fn="%s%s_%s_wfi%02d.npz"%(SD,exp,prog,det)
    if os.path.exists(fn):
        continue
    while float(open("/proc/loadavg").read().split()[0])>=40:
        print("GATE WAIT load",open("/proc/loadavg").read().split()[0],flush=True); time.sleep(15)
    lkey="roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(prog,exp,det,filt)
    t0=time.time()
    try:
        arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    except Exception as e:
        print("FAILED",key,repr(e)[:160],flush=True); continue
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    tids=np.array(jobs[key],dtype=int)
    stamps=np.full((len(tids),3,SZ,SZ),np.nan,dtype=np.float32)
    valid=np.zeros((len(tids),3),dtype=bool)
    for ii,tid in enumerate(tids):
        r=T.iloc[tid]
        cx=int(np.floor(float(r.x)+0.5)); cy=int(np.floor(float(r.y)+0.5))
        for si,(dx,dy) in enumerate(((0,0),(37,-29),(-29,41))):
            st,ok=extract(data,dq,cx+dx,cy+dy,njy)
            stamps[ii,si]=st.astype(np.float32); valid[ii,si]=ok
    np.savez(fn,tids=tids,stamps=stamps,valid=valid,njy=njy)
    print("%d/%d %s wfi%02d n=%d validC=%d %.1fs load=%s"%(ik+1,len(keys),exp,det,len(tids),int(valid[:,0].sum()),time.time()-t0,open("/proc/loadavg").read().split()[0]),flush=True)
    del data,dq,arr,stamps
print("DONE")
