import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, ap_sums
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_1043persistencemap/"
PW=ROOT+"/work/muse_1043persistence/"
T=pd.read_csv(W+"targets_all.csv",dtype={"succ1_exp":str,"succ1_filt":str,"pred_exp":str,"pred_filt":str})

def load_tree(exp,filt,det):
    cf="%scatxy/%s_%s_wfi%02d.npy"%(PW,str(exp),str(filt),int(det))
    cxy=np.load(cf).astype(float) if os.path.exists(cf) else np.empty((0,2))
    return cKDTree(cxy) if len(cxy) else None

keys=sorted(set(zip(T.succ1_exp.astype(str),T.succ1_filt.astype(str),T.det.astype(int))))[:3]
print("images",keys,flush=True)
rng=np.random.default_rng(20261214); rows=[]
exp_cycle=[20.0,40.0,80.0]
for exp,filt,det in keys:
    lkey="roman/public/1043/L2/%s_wfi%02d_%s_cal.asdf"%(exp,det,filt)
    arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    grp=T[(T.succ1_exp==exp)&(T.det==det)].sort_values("normflux",ascending=False).head(60)
    src=None; srcA02=None; src_pred=None
    for r in grp.itertuples():
        parr,pmeta=read_cal("roman/public/1043/L2/%s_wfi%02d_%s_cal.asdf"%(str(r.pred_exp),det,str(r.pred_filt)),names=("data","dq"),nchunk=3)
        pdata=parr["data"].astype(float); pdq=parr["dq"]; pnjy=float(pmeta["njy_per_pix"])
        ptr=load_tree(r.pred_exp,r.pred_filt,det)
        cx=int(np.floor(float(r.x)+0.5)); cy=int(np.floor(float(r.y)+0.5))
        st,ok=extract(pdata,pdq,cx,cy,pnjy,ptr)
        del parr,pdata,pdq
        # Amendment 2026-12-14: source stamp without validity gate (saturated cores fail it);
        # DQ/non-finite filled 0, expected A02 from the filled stamp.
        if np.isfinite(st).sum()>100:
            cand=np.where(np.isfinite(st),st,0.0)
            cA02,_=ap_sums(cand)
            if np.isfinite(cA02) and cA02>0:
                src=cand; src_pred=str(r.pred_exp); srcA02=cA02; break
    if src is None:
        print("NO SOURCE",exp,filt,det,flush=True); del data,dq,arr; continue
    print("source pred",src_pred,"srcA02=%.1f"%srcA02,flush=True)
    tree=load_tree(exp,filt,det)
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
            st0,ok0=extract(inj/njy,dq,ix,iy,njy,tree)
            unA,_=ap_sums(st0) if ok0 else (np.nan,np.nan)
            inj[iy-20:iy+21,ix-20:ix+21]+=src*(expA/srcA02)
            st,ok=extract(inj/njy,dq,ix,iy,njy,tree)
            mA,_=ap_sums(st) if ok else (np.nan,np.nan)
            rows.append(dict(kind=kind,succ_exp=exp,filt=filt,det=det,x=ix,y=iy,expected_A02=float(expA),measured_A02=float(mA),unplanted_A02=float(unA),valid=bool(ok),
                             ratio=float(mA/expA) if ok else np.nan,
                             diff_ratio=float((mA-unA)/expA) if (ok and np.isfinite(unA)) else np.nan))
            print(rows[-1],flush=True)
    del data,dq,arr,inj
D=pd.DataFrame(rows,columns=["kind","succ_exp","filt","det","x","y","expected_A02","measured_A02","unplanted_A02","valid","ratio","diff_ratio"]) if not rows else pd.DataFrame(rows)
D.to_csv(W+"planted.csv",index=False)
for kind in ("frozen","bright"):
    q=D[D.kind==kind] if len(D) else D
    if len(q):
        print("%s n=%d median_ratio=%.4f stack_meas_over_exp=%.4f median_diff_ratio=%.4f"%(kind,len(q),float(np.nanmedian(q.ratio)),float(q.measured_A02.mean()/q.expected_A02.mean()),float(np.nanmedian(q.diff_ratio))))
