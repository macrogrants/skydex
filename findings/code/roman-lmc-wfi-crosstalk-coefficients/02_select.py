import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import time
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT="the project root"; W=ROOT+"/work/muse_lmccrosstalk/"; os.makedirs(W+"catxy",exist_ok=True)
def load1(): return float(open("/proc/loadavg").read().split()[0])
def gate():
    while load1()>=40.0:
        print("GATE WAIT",load1(),flush=True); time.sleep(15)
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if ("roman/public/1006/L4/" in line or "roman/public/1018/L4/" in line) and "_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
print("cat sizes",len(SIZES),flush=True)
COLS=["x_psf","y_psf","ra","dec","kron_flux","psf_flux","aper02_flux","aper04_flux","image_flags"]
EX=pd.read_csv(W+"exposures.csv")
def readcat(prog,exp,filt,det):
    key=f"roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    out,meta,nb=read_remote_parquet_columns(key,SIZES[key],COLS)
    return out
aggr=[]; fails=[]
for _,e in EX.iterrows():
    prog=str(e.prog); exp=str(e.exp); filt=str(e.filt)
    for det in range(1,19):
        gate()
        try:
            c=readcat(prog,exp,filt,det)
        except Exception as ex:
            fails.append(dict(prog=prog,exp=exp,filt=filt,det=det,error=repr(ex)[:200])); print("FAIL",prog,exp,det,repr(ex)[:120],flush=True); continue
        x=c["x_psf"].astype(float); y=c["y_psf"].astype(float); kron=c["kron_flux"].astype(float)
        ok=np.isfinite(x)&np.isfinite(y)&np.isfinite(kron)&(kron>0)
        np.save(f"{W}catxy/{prog}_{exp}_{filt}_wfi{det:02d}.npy", np.c_[x[ok],y[ok]].astype("f4"))
        if ok.sum()==0: continue
        ab=np.full(len(x),np.nan); ab[ok]=31.4-2.5*np.log10(kron[ok])
        cand=np.where(ok&(ab<18.5)&((c["image_flags"].astype(int)&2)>0)&(x>30)&(x<4058)&(y>30)&(y<4058))[0]
        if len(cand)==0: continue
        allidx=np.where(ok)[0]
        tree=cKDTree(np.c_[x[allidx],y[allidx]]); pos={v:i for i,v in enumerate(allidx)}
        neigh=tree.query_ball_point(np.c_[x[cand],y[cand]],12.0)
        keep=[]
        for k,m in enumerate(neigh):
            tk=kron[cand[k]]
            if all((j==pos[cand[k]]) or (kron[allidx[j]]<=0.01*tk) for j in m): keep.append(cand[k])
        keep=np.array(keep)
        if len(keep)==0: continue
        keep=keep[np.argsort(-kron[keep])[:4]]
        for ci in keep:
            aggr.append(dict(prog=prog,exp=exp,filt=filt,det=int(det),x=float(x[ci]),y=float(y[ci]),
                ra=float(c["ra"][ci]),dec=float(c["dec"][ci]),kron=float(kron[ci]),psf_flux=float(c["psf_flux"][ci]),
                cat_aper02=float(c["aper02_flux"][ci]),cat_aper04=float(c["aper04_flux"][ci]),ab=float(ab[ci]),
                image_flags=int(c["image_flags"][ci]),exptime=float(e.exptime)))
        print(prog,exp,filt,det,"aggr",len(keep),"load",round(load1(),1),flush=True)
A=pd.DataFrame(aggr); A.to_csv(W+"aggressors.csv",index=False)
pd.DataFrame(fails).to_csv(W+"select_fails.csv",index=False)
print("TOTAL aggressors",len(A),"fails",len(fails),flush=True)
if len(A): print(A.groupby(["prog","det"]).size().unstack(fill_value=0).to_string())
print("DONE select",flush=True)
