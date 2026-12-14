import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from catread import read_remote_parquet_columns
from stamps_lib import extract, ap_sums, RR
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_lmcpersistencemap/"
T=pd.read_csv(W+"targets_all.csv",dtype={"grp":str,"rprog":str})
keys=sorted(set(zip(T.rprog.astype(str),T.grp.astype(str),T.succ_exp.astype(str),T.filt.astype(str),T.det.astype(int))))
# first 3 successor detector-images of the 1006 primary sample (sorted keys), skipping failed reads
keys=[k for k in keys if k[1]=="1006"][:3]
print("images",keys,flush=True)
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1006/L4/") and "_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
def readcat(prog,exp,filt,det):
    key=f"roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    out,meta,nb=read_remote_parquet_columns(key,SIZES[key],["x_psf","y_psf","kron_flux"])
    return pd.DataFrame(out)
rng=np.random.default_rng(20261214); rows=[]
exp_cycle=[40.0,80.0,160.0]
for rprog,grp,exp,filt,det in keys:
    lkey="roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(rprog,exp,det,filt)
    arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    cat=readcat(rprog,exp,filt,det); cat=cat[(cat.det==det)&np.isfinite(cat.x_psf)&np.isfinite(cat.y_psf)] if "det" in cat else cat[np.isfinite(cat.x_psf)&np.isfinite(cat.y_psf)]
    xy=np.c_[cat.x_psf,cat.y_psf]; tree=cKDTree(xy)
    cand=cat[(cat.x_psf>100)&(cat.x_psf<3988)&(cat.y_psf>100)&(cat.y_psf<3988)].sort_values("kron_flux",ascending=False)
    src=None
    for r in cand.itertuples():
        d,_=tree.query([r.x_psf,r.y_psf],k=2)
        if d[1]>12:
            cx=int(np.floor(r.x_psf+0.5)); cy=int(np.floor(r.y_psf+0.5))
            st,ok=extract(data,dq,cx,cy,njy)
            if ok:
                src=np.where(np.isfinite(st),st,0.0); break
    if src is None: print("NO SOURCE",rprog,exp,det,flush=True); continue
    srcA02,_=ap_sums(src)
    inj=data*njy; planted=[]
    frozen=[]
    for k in range(4):
        frozen.append(exp_cycle[(len(rows)+k)%3])
    bright=[srcA02*f for f in (0.001,0.003,0.01,0.03)]
    plan=[("frozen",e) for e in frozen]+[("bright",e) for e in bright]
    for kind,expA in plan:
        tries=0; done=False
        while tries<8000 and not done:
            tries+=1
            px,py=rng.uniform(60,4028,2); ix,iy=int(round(px)),int(round(py))
            if tree.query([px,py],k=1)[0]<15: continue
            if any(np.hypot(ix-a,iy-b)<60 for a,b in planted): continue
            core=dq[iy-5:iy+6,ix-5:ix+6]
            if (core!=0).any(): continue
            planted.append((ix,iy)); done=True
            scale=expA/srcA02
            inj[iy-20:iy+21,ix-20:ix+21]+=src*scale
            st,ok=extract(inj/njy,dq,ix,iy,njy)
            mA,_=ap_sums(st) if ok else (np.nan,np.nan)
            rows.append(dict(kind=kind,prog=rprog,grp=grp,exp=exp,filt=filt,det=det,x=ix,y=iy,expected_A02=float(expA),measured_A02=float(mA),valid=bool(ok),ratio=float(mA/expA) if ok else np.nan))
            print(rows[-1],flush=True)
    del data,dq,arr,inj
cols=["kind","prog","grp","exp","filt","det","x","y","expected_A02","measured_A02","valid","ratio"]
D=pd.DataFrame(rows,columns=cols) if not rows else pd.DataFrame(rows); D.to_csv(W+"planted.csv",index=False)
for kind in ("frozen","bright"):
    q=D[D.kind==kind]
    if len(q):
        med=float(np.nanmedian(q.ratio))
        print("%s n=%d median_ratio=%.4f stack_meas_over_exp=%.4f"%(kind,len(q),med,float(q.measured_A02.mean()/q.expected_A02.mean())))
