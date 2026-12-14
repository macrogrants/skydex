import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT="the project root"; W=ROOT+"/work/muse_lag9maps1061/"
# predecessor targets: exact PR1575 (muse_1061persistencemap) list, read-only; tid = row order there
T=pd.read_csv(ROOT+"/work/muse_1061persistencemap/targets_all.csv",dtype={"prog":str})
T["tid"]=np.arange(len(T))
PA=pd.read_csv(W+"pair_audit.csv",dtype={"prog":str})
OKP=sorted(PA[(PA.lag==9)&(PA.ok.astype(bool))].pair_id.astype(str).unique())
print("lag9 passing quads (frozen pair rule, headers only):",OKP,flush=True)
T=T[T.pair_id.astype(str).isin(OKP)].reset_index(drop=True)
Q=pd.read_csv(ROOT+"/work/muse_1061persistence/quads.csv",dtype={"prog":str})
seq={}
Eidx=pd.read_csv(ROOT+"/data/index/exposures_1061.csv").sort_values("mjd_mid").reset_index(drop=True)
epos={str(e):i for i,e in enumerate(Eidx.exp)}
for r in Q[Q["sample"]=="A"].itertuples():
    p=epos[str(r.pred_exp)]
    seq[str(r.quad_id)]={1:str(r.succ1_exp),2:str(r.succ2_exp),3:str(r.succ3_exp),4:str(Eidx.exp[p+4]),5:str(Eidx.exp[p+5]),6:str(Eidx.exp[p+6]),7:str(Eidx.exp[p+7]),8:str(Eidx.exp[p+8]),9:str(Eidx.exp[p+9])}
    assert seq[str(r.quad_id)][9]==str(Eidx.exp[p+9])
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1061/L4/") and "_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
print("cat sizes indexed",len(SIZES),flush=True)
SUCCCOLS=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
_cache={}
os.makedirs(W+"catxy",exist_ok=True)
def succ_tree(exp,filt,det):
    key=(exp,filt,det)
    if key in _cache: return _cache[key]
    lk="roman/public/1061/L4/%s_wfi%02d_%s_cat.parquet"%(exp,det,filt)
    out,meta,nb=read_remote_parquet_columns(lk,SIZES[lk],SUCCCOLS)
    x=out["x_psf"].astype(float); y=out["y_psf"].astype(float)
    ok=np.isfinite(x)&np.isfinite(y)
    if ok.sum()==0:
        _cache[key]=None; return None
    np.save(W+"catxy/1061_%s_%s_wfi%02d.npy"%(exp,filt,det),np.c_[x[ok],y[ok]].astype("f4"))
    c=(cKDTree(np.c_[x[ok],y[ok]]),out["aper04_flux"][ok].astype(float),np.maximum(out["aper04_flux_err"][ok].astype(float),0))
    _cache[key]=c; return c
def contam_batch(exp,filt,det,px,py,kron,rad):
    """flag per target: nearest catalogue source within rad px passes aper04>0.005*kron and >10*err (PR920/1061persistence flux test)."""
    c=succ_tree(exp,filt,det)
    flag=np.zeros(len(px),bool)
    if c is None: return flag
    tree,ap,er=c
    d,j=tree.query(np.c_[px,py],distance_upper_bound=rad)
    hit=np.isfinite(d)
    if hit.any():
        ii=np.nonzero(hit)[0]; jj=j[hit]
        bad=(ap[jj]>0.005*kron[ii])&(ap[jj]>10*er[jj])
        flag[ii[bad]]=True
    return flag
rows=[]
for (pair_id,det),g in T.groupby(["pair_id","det"],sort=True):
    s=seq[str(pair_id)]; filt=str(g.filt.iloc[0]); det=int(det)
    px=g.x.to_numpy(float); py=g.y.to_numpy(float); kr=g.kron.to_numpy(float)
    f_succ={1:contam_batch(s[1],filt,det,px,py,kr,3.0),
            2:contam_batch(s[2],filt,det,px,py,kr,3.0),
            3:contam_batch(s[3],filt,det,px,py,kr,3.0),
            4:contam_batch(s[4],filt,det,px,py,kr,3.0),
            5:contam_batch(s[5],filt,det,px,py,kr,3.0),
            6:contam_batch(s[6],filt,det,px,py,kr,3.0),
            7:contam_batch(s[7],filt,det,px,py,kr,3.0),
            8:contam_batch(s[8],filt,det,px,py,kr,3.0),
            9:contam_batch(s[9],filt,det,px,py,kr,2.5)}
    for k,r in enumerate(g.itertuples()):
        for lag in (9,):
            cs=bool(f_succ[9][k])
            ci=bool(f_succ[1][k] or f_succ[2][k] or f_succ[3][k] or f_succ[4][k] or f_succ[5][k] or f_succ[6][k] or f_succ[7][k] or f_succ[8][k])
            rows.append(dict(tid=int(r.tid),prog="1061",filt=filt,det=det,x=float(r.x),y=float(r.y),kron=float(r.kron),ab=float(r.ab),
                sat=bool(r.sat),sample=str(r.sample),pred_exp=str(r.pred_exp),succ_exp=s[lag],lag=int(lag),
                pair_id=str(pair_id),contam_succ=cs,contam_interv=ci,excluded=bool(cs or ci)))
    print("done %s wfi%02d n=%d cats cached=%d"%(pair_id,det,len(g),len(_cache)),flush=True)
A=pd.DataFrame(rows); A.to_csv(W+"targets_by_lag.csv",index=False)
print(A.groupby(["lag","sample"]).size().to_string())
print("\nexcluded (contam_succ or contam_interv) by lag/sample:")
print(A.groupby(["lag","sample"])["excluded"].agg(["sum","count"]).to_string())
print(A.groupby(["lag"])["contam_succ"].sum().to_string(),"\ninterv:"); print(A.groupby(["lag"])["contam_interv"].sum().to_string())
print("\nkept by lag/sample:"); print(A[~A.excluded].groupby(["lag","sample"]).size().to_string())
print("\nunique succ det-images by lag:")
for lag,g in A.groupby("lag"):
    print(lag, g.drop_duplicates(["succ_exp","det"]).shape[0])
print("total rows",len(A),"kept",int((~A.excluded).sum()))
