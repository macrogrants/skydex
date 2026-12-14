import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from aplib import measure
from catread import read_remote_parquet_columns
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")); W=ROOT+"/work/muse_m13crosstalk/"
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1055/L4/r01055") and "_f146_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
E=pd.read_csv(W+"sampled_exposures.csv",dtype={"exp":str})
hosts=E[E.block_idx.isin([300,600])]  # two stare exposures
rng=np.random.default_rng(20261214)
rows=[]; summary=[]
for hr in hosts.itertuples():
    for det in (1,9,18):
        gate()
        exp=str(hr.exp)
        key=f"roman/public/1055/L4/{exp}_wfi{det:02d}_f146_cat.parquet"
        cat,meta,nb=read_remote_parquet_columns(key,SIZES[key],["x_psf","y_psf","kron_flux","aper04_flux","image_flags"])
        x=cat["x_psf"].astype(float); y=cat["y_psf"].astype(float); kron=cat["kron_flux"].astype(float)
        ab=31.4-2.5*np.log10(np.maximum(kron,1e-30))
        arr,meta2=read_cal(f"roman/public/1055/L2/{exp}_wfi{det:02d}_f146_cal.asdf",names=("data","dq"),nchunk=3)
        data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta2["njy_per_pix"])
        # unsaturated stamp donor: AB 18..19.5, isolated-ish, finite stamp
        cand=np.where(np.isfinite(x)&np.isfinite(y)&(ab>=18)&(ab<19.5)&((cat["image_flags"].astype(int)&2)==0)&(x>40)&(x<4047)&(y>40)&(y<4047))[0]
        cand=cand[np.argsort(-kron[cand])]
        stamp=None; stamp_ap=None
        yy,xx=np.mgrid[-10:11,-10:11]; mask=np.hypot(xx,yy)<=1.818
        for ci in cand[:80]:
            ix,iy=int(round(x[ci])),int(round(y[ci]))
            st=data[iy-10:iy+11,ix-10:ix+11].copy()
            if st.shape!=(21,21) or not np.isfinite(st).all(): continue
            st=st-np.median(np.concatenate([st[0],st[-1],st[:,0],st[:,-1]]))
            ap=float(np.sum(st[mask])*njy)
            if 20000<ap<400000: stamp=st; stamp_ap=ap; break
        assert stamp is not None, f"no stamp donor {exp} wfi{det}"
        cxy=np.load(f"{W}catxy/1055_{exp}_f146_wfi{det:02d}_xy.npy").astype(float)
        tree=cKDTree(cxy)
        print("host",exp,"wfi%02d"%det,"stamp_ap",stamp_ap,flush=True)
        for ctrue in (2e-4,-2e-4,5e-5):
            gate()
            inj=data.copy(); planted=[]
            tries=0
            Afacs=np.exp(rng.uniform(np.log(1e5),np.log(3e6),size=60))
            for A in Afacs:
                if len(planted)>=40: break
                okpos=False
                for _ in range(50):
                    tries+=1
                    px=float(rng.uniform(60,4028)); py=float(rng.uniform(60,4028))
                    if tree.query([px,py])[0]<25: continue
                    if planted and min(np.hypot(px-q[0],py-q[1]) for q in planted)<45: continue
                    planted.append((px,py,float(A))); okpos=True; break
                if not okpos: continue
            for (px,py,A) in planted:
                jx,jy=int(round(px)),int(round(py))
                inj[jy-10:jy+11,jx-10:jx+11]+=stamp*(ctrue*A/stamp_ap)
            for (px,py,A) in planted:
                mm=measure(inj,dq,px,py,njy,tree)
                m0=measure(data,dq,px,py,njy,tree)
                if not (np.isfinite(mm["flux02"]) and np.isfinite(m0["flux02"])): continue
                rows.append(dict(exp=exp,det=det,ctrue=ctrue,A=float(A),expected=float(ctrue*A),
                                 measured=float(mm["flux02"]),measured_minus_control=float(mm["flux02"]-m0["flux02"]),err=float(mm["err02"])))
            print(" planted c",ctrue,"n",len(planted),flush=True)
        del data,dq,arr,inj
R=pd.DataFrame(rows); R.to_csv(W+"planted_proof.csv",index=False)
for ctrue,g in R.groupby("ctrue"):
    for col in ("measured","measured_minus_control"):
        # slope through origin and with intercept
        X=np.c_[np.ones(len(g)),g.A.values]; coef,*_=np.linalg.lstsq(X,g[col].values,rcond=None)
        b0=float(np.sum(g.A*g[col])/np.sum(g.A*g.A))
        summary.append(dict(ctrue=float(ctrue),estimator=col,n=int(len(g)),slope_intercept=float(coef[1]),slope_origin=b0,
                            ratio_intercept=float(coef[1]/ctrue),ratio_origin=float(b0/ctrue),
                            med_ratio=float(np.median(g[col]/g.expected))))
        print(summary[-1],flush=True)
pd.DataFrame(summary).to_csv(W+"planted_summary.csv",index=False)
print("DONE planted",flush=True)
