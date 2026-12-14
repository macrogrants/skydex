import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, ap_sums
from scipy.spatial import cKDTree
LAG=sys.argv[1]
assert LAG in ("7",), LAG
ROOT="the project root"; W=ROOT+"/work/muse_lag7mapskep/"
T=pd.read_csv(W+"targets_lag%s.csv"%LAG,dtype={"prog":str})
keys=sorted(set(zip(T.prog.astype(str),T.succ_exp.astype(str),T.filt.astype(str),T.det.astype(int))))[:3]
print("images",keys,flush=True)
rng=np.random.default_rng(20261214); rows=[]
exp_cycle=[10.0,20.0,40.0]
def catxy(prog,exp,filt,det):
    f="%scatxy/%s_%s_%s_wfi%02d.npy"%(W,prog,exp,filt,det)
    if not os.path.exists(f): f="%swork/muse_keppersistence/catxy/%s_%s_%s_wfi%02d.npy"%(ROOT+"/",prog,exp,filt,det)
    return np.load(f).astype(float) if os.path.exists(f) else np.empty((0,2))
for prog,exp,filt,det in keys:
    while float(open("/proc/loadavg").read().split()[0])>=40:
        print("GATE WAIT",flush=True); time.sleep(15)
    lkey="roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(prog,exp,det,filt)
    arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    cxy=catxy(prog,exp,filt,det); tree=cKDTree(cxy) if len(cxy) else None
    # source: brightest isolated catalogue source IN THIS successor image (catxy cache)
    src=None; best=-1.0
    if tree is not None and len(cxy):
        cand=cxy[(cxy[:,0]>100)&(cxy[:,0]<3988)&(cxy[:,1]>100)&(cxy[:,1]<3988)]
        dd,_=tree.query(cand,k=2) if len(cand)>1 else (np.full((len(cand),2),999.0),None)
        for (px0,py0),dnn in zip(cand,dd):
            if dnn[1]<=25: continue
            cx,cy=int(np.floor(px0+0.5)),int(np.floor(py0+0.5))
            st,ok=extract(data,dq,cx,cy,njy)
            if not ok: continue
            stf=np.where(np.isfinite(st),st,0.0); a02,_=ap_sums(stf)
            if a02>best: best=a02; src=stf
    if src is None: print("NO SOURCE",prog,exp,det,flush=True); continue
    srcA02,_=ap_sums(src)
    inj=data*njy; planted=[]
    frozen=[exp_cycle[(len(rows)+k)%3] for k in range(4)]
    bright=[srcA02*f for f in (0.001,0.003,0.01,0.03)]
    plan=[("frozen",e) for e in frozen]+[("bright",e) for e in bright]
    for kind,expA in plan:
        tries=0; done=False
        while tries<8000 and not done:
            tries+=1
            px,py=rng.uniform(60,4028,2); ix,iy=int(round(px)),int(round(py))
            if tree is not None and tree.query([px,py],k=1)[0]<30: continue
            if any(np.hypot(ix-a,iy-b)<60 for a,b in planted): continue
            core=dq[iy-5:iy+6,ix-5:ix+6]
            if (core!=0).any(): continue
            planted.append((ix,iy)); done=True
            scale=expA/srcA02
            inj[iy-20:iy+21,ix-20:ix+21]+=src*scale
            st,ok=extract(inj/njy,dq,ix,iy,njy)
            mA,_=ap_sums(st) if ok else (np.nan,np.nan)
            rows.append(dict(kind=kind,prog=prog,exp=exp,filt=filt,det=det,x=ix,y=iy,expected_A02=float(expA),measured_A02=float(mA),valid=bool(ok),ratio=float(mA/expA) if ok else np.nan))
            print(rows[-1],flush=True)
    del data,dq,arr,inj
D=pd.DataFrame(rows); D.to_csv(W+"planted_lag%s.csv"%LAG,index=False)
for kind in ("frozen","bright"):
    q=D[D.kind==kind]
    if len(q):
        med=float(np.nanmedian(q.ratio)); scat=float(np.nanstd(q.measured_A02-q.expected_A02))
        print("%s n=%d median_ratio=%.4f stack_meas_over_exp=%.4f scatter_nJy=%.1f"%(kind,len(q),med,float(q.measured_A02.mean()/q.expected_A02.mean()),scat))
