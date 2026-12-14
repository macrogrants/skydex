import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, ap_sums
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapsm13/"
M13W=ROOT+"/work/muse_m13persistence/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
T2=T[(T.lag==4)&(~T.excluded.astype(bool))]
keys=[]
for block in ("nov","oct"):
    q=T2[T2.block==block][["prog","succ_exp","filt","det","block"]].drop_duplicates().sort_values(["succ_exp","det"])
    keys.append(tuple(q.iloc[0]))
print("images",keys,flush=True)
rng=np.random.default_rng(20261214); rows=[]
exp_cycle=[10.0,20.0,40.0]
for prog,exp,filt,det,block in keys:
    prog=str(prog); exp=str(exp); filt=str(filt); det=int(det)
    arr,meta=read_cal("roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(prog,exp,det,filt),names=("data","dq"),nchunk=3)
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    grp=T2[(T2.succ_exp==exp)&(T2.det==det)].sort_values("kron",ascending=False).head(60)
    src=None; srcA02=None; src_pred=None
    for r in grp.itertuples():
        parr,pmeta=read_cal("roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(prog,str(r.pred_exp),det,filt),names=("data","dq"),nchunk=3)
        pdata=parr["data"].astype(float); pdq=parr["dq"]; pnjy=float(pmeta["njy_per_pix"])
        cx=int(np.floor(float(r.x)+0.5)); cy=int(np.floor(float(r.y)+0.5))
        st,ok=extract(pdata,pdq,cx,cy,pnjy)
        del parr,pdata,pdq
        if ok:
            src=np.where(np.isfinite(st),st,0.0); src_pred=str(r.pred_exp); srcA02,_=ap_sums(src); break
    if src is None:
        print("NO SOURCE",prog,exp,det,flush=True); del data,dq,arr; continue
    print("source pred",src_pred,"srcA02=%.1f"%srcA02,flush=True)
    cf="%scatxy/1055_%s_f146_wfi%02d.npy"%(M13W,exp,det)
    cxy=np.load(cf).astype(float) if os.path.exists(cf) else np.empty((0,2))
    tree=cKDTree(cxy) if len(cxy) else None
    inj=data*njy; planted=[]
    frozen=[exp_cycle[k%3] for k in range(12)]
    bright=[srcA02*f for f in (0.001,0.003,0.01,0.03)]
    plan=[("frozen",e) for e in frozen]+[("bright",e) for e in bright]
    for kind,expA in plan:
        tries=0; done=False
        while tries<8000 and not done:
            tries+=1
            px,py=rng.uniform(60,4028,2); ix,iy=int(round(px)),int(round(py))
            if tree is not None and tree.query([px,py],k=1)[0]<30: continue
            if any(np.hypot(ix-a,iy-b)<60 for a,b in planted): continue
            if (dq[iy-5:iy+6,ix-5:ix+6]!=0).any(): continue
            planted.append((ix,iy)); done=True
            inj[iy-20:iy+21,ix-20:ix+21]+=src*(expA/srcA02)
            st,ok=extract(inj/njy,dq,ix,iy,njy)
            mA,_=ap_sums(st) if ok else (np.nan,np.nan)
            rows.append(dict(kind=kind,block=str(block),prog=prog,exp=exp,filt=filt,det=det,x=ix,y=iy,expected_A02=float(expA),measured_A02=float(mA),valid=bool(ok),ratio=float(mA/expA) if ok else np.nan))
            print(rows[-1],flush=True)
    del data,dq,arr,inj
D=pd.DataFrame(rows); D.to_csv(W+"planted.csv",index=False)
for kind in ("frozen","bright"):
    q=D[D.kind==kind]
    if len(q):
        print("%s n=%d median_ratio=%.4f stack=%.4f"%(kind,len(q),float(np.nanmedian(q.ratio)),float(q.measured_A02.mean()/q.expected_A02.mean())))
        for block,g in q.groupby("block"):
            print("  %s n=%d median=%.3f stack=%.3f"%(block,len(g),float(np.nanmedian(g.ratio)),float(g.measured_A02.mean()/g.expected_A02.mean())))
