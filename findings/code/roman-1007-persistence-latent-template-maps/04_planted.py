import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, ap_sums
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_1007persistencemap/"
BW=ROOT+"/work/muse_1007persistence/"
T=pd.read_csv(W+"targets_all.csv",dtype={"succ_exp":str,"succ_filt":str,"pred_exp":str,"pred_filt":str})
A=T[T.batch=="A"]
keys=sorted(set(zip(A.succ_exp.astype(str),A.succ_filt.astype(str),A.det.astype(int))))[:3]
print("images",keys,flush=True)
rng=np.random.default_rng(20261214); rows=[]
exp_cycle=[20.0,40.0,80.0]
for exp,filt,det in keys:
    prog="1007"
    arr,meta=read_cal("roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(prog,exp,det,filt),names=("data","dq"),nchunk=3)
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    grp=T[(T.succ_exp==exp)&(T.det==det)].sort_values("kron",ascending=False).head(60)
    src=None; srcA02=None; src_pred=None
    for r in grp.itertuples():
        pfilt=str(r.pred_filt)
        parr,pmeta=read_cal("roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(prog,str(r.pred_exp),det,pfilt),names=("data","dq"),nchunk=3)
        pdata=parr["data"].astype(float); pdq=parr["dq"]; pnjy=float(pmeta["njy_per_pix"])
        cx=int(np.floor(float(r.x)+0.5)); cy=int(np.floor(float(r.y)+0.5))
        st,ok=extract(pdata,pdq,cx,cy,pnjy)
        del parr,pdata,pdq
        if ok:
            src=np.where(np.isfinite(st),st,0.0); src_pred=str(r.pred_exp)
            srcA02,_=ap_sums(src); break
    if src is None:
        print("NO SOURCE",exp,filt,det,flush=True); del data,dq,arr; continue
    print("source pred",src_pred,"srcA02=%.1f"%srcA02,flush=True)
    cf="%scatxy/1007_%s_%s_wfi%02d.npy"%(BW,exp,filt,det)
    cxy=np.load(cf).astype(float) if os.path.exists(cf) else np.empty((0,2))
    tree=cKDTree(cxy) if len(cxy) else None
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
            if (dq[iy-5:iy+6,ix-5:ix+6]!=0).any(): continue
            planted.append((ix,iy)); done=True
            inj[iy-20:iy+21,ix-20:ix+21]+=src*(expA/srcA02)
            st,ok=extract(inj/njy,dq,ix,iy,njy)
            mA,_=ap_sums(st) if ok else (np.nan,np.nan)
            rows.append(dict(kind=kind,prog=prog,succ_exp=exp,filt=filt,det=det,x=ix,y=iy,expected_A02=float(expA),measured_A02=float(mA),valid=bool(ok),ratio=float(mA/expA) if ok else np.nan))
            print(rows[-1],flush=True)
    del data,dq,arr,inj
cols=["kind","prog","succ_exp","filt","det","x","y","expected_A02","measured_A02","valid","ratio"]
D=pd.DataFrame(rows,columns=cols) if not rows else pd.DataFrame(rows)
D.to_csv(W+"planted.csv",index=False)
for kind in ("frozen","bright"):
    q=D[D.kind==kind]
    if len(q):
        print("%s n=%d median_ratio=%.4f stack_meas_over_exp=%.4f"%(kind,len(q),float(np.nanmedian(q.ratio)),float(q.measured_A02.mean()/q.expected_A02.mean())))
