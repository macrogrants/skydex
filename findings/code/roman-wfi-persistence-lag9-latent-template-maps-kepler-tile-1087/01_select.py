import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapskep/"
os.makedirs(W+"catxy",exist_ok=True)
def gate():
    while float(open("/proc/loadavg").read().split()[0])>=40:
        print("GATE WAIT load",open("/proc/loadavg").read().split()[0],flush=True); time.sleep(15)
T=pd.read_csv(ROOT+"/work/muse_keppersistence/targets.csv",dtype={"prog":str})
Q=pd.read_csv(ROOT+"/work/muse_keppersistence/quads.csv",dtype={"prog":str})
AUD=pd.read_csv(W+"pair_audit_lag9.csv",dtype={"prog":str})
aud={str(r.quad_id):r for r in AUD.itertuples()}
passing=set(AUD[AUD.pass_lag9.astype(bool)].quad_id.astype(str))
print("passing quads",sorted(passing),"excluded",sorted(set(AUD.quad_id.astype(str))-passing))
# frozen: identical sample to muse_keppersistencemap (contam1==False only), restricted to audit-passing quadruples (quadruples with no pred+9 in the 988-exposure sequence, or failing step/filter/shift/L2 criteria, are excluded before any stamp)
T=T[(~T.contam1.astype(bool))&(T.quad_id.astype(str).isin(passing))].copy()
sat=T["sat"].astype(bool)
prim=T[sat&(T.ab>=15)&(T.ab<17)].copy(); prim["sample"]="primary"
bright=T[sat&(T.ab<15)].copy(); bright["sample"]="bright"
rng=np.random.default_rng(20261214)
null=T[(~sat)&(T.ab>=19)&(T.ab<21)].copy()
keep=[]
for det,g in null.groupby("det"):
    keep.append(g.iloc[rng.permutation(len(g))[:30]])
null=pd.concat(keep) if keep else null.iloc[0:0]
null["sample"]="nullpop"
# Level-4 catalogue sizes for succ3..succ8 contamination flags and succ9 catxy cache
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1087/L4/") and "_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
SUCCCOLS=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
_cache={}
def readcat(exp,filt,det):
    key=f"roman/public/1087/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    ck=(key,tuple(SUCCCOLS))
    if ck not in _cache:
        gate()
        out,meta,nb=read_remote_parquet_columns(key,SIZES[key],SUCCCOLS)
        _cache[ck]=out
    return _cache[ck]
def contam(px,py,kron,succ,rad):
    x=succ["x_psf"].astype(float); y=succ["y_psf"].astype(float)
    ok=np.isfinite(x)&np.isfinite(y)
    flag=np.zeros(len(px),bool)
    if ok.sum()==0: return flag
    tree=cKDTree(np.c_[x[ok],y[ok]])
    d,j=tree.query(np.c_[px,py],distance_upper_bound=rad)
    hit=np.isfinite(d)
    if hit.any():
        idx=np.where(ok)[0][j[hit]]
        ap=succ["aper04_flux"][idx]; er=succ["aper04_flux_err"][idx]
        bad=(ap>0.005*kron[hit])&(ap>10*np.maximum(er,0))
        ii=np.nonzero(hit)[0]; flag[ii[bad]]=True
    return flag
def savexy(exp,filt,det,succ):
    x=succ["x_psf"].astype(float); y=succ["y_psf"].astype(float); ok=np.isfinite(x)&np.isfinite(y)
    np.save(f"{W}catxy/1087_{exp}_{filt}_wfi{det:02d}.npy", np.c_[x[ok],y[ok]].astype("f4"))
qmap={str(r.quad_id):r for r in Q.itertuples()}
rows=[]
for df in (prim,bright,null):
    for r in df.itertuples():
        q=qmap[str(r.quad_id)]; a=aud[str(r.quad_id)]
        rows.append(dict(prog="1087",filt="f146",det=int(r.det),x=float(r.x),y=float(r.y),
            kron=float(r.kron),ab=float(r.ab),sat=bool(r.sat),sample=str(r.sample),
            pred_exp=str(q.pred_exp),succ_exp=str(a.succ9_exp),succ3_exp=str(q.succ3_exp),
            succ4_exp=str(a.succ4_exp),succ5_exp=str(a.succ5_exp),succ6_exp=str(a.succ6_exp),
            succ7_exp=str(a.succ7_exp),succ8_exp=str(a.succ8_exp),lag=9,
            dt_min=float(a.dt9_min),pair_id=str(r.quad_id),
            contam_mid1=bool(r.contam_mid1),contam_mid2=bool(r.contam_mid2)))
A=pd.DataFrame(rows)
# contam_mid3..mid8 (succ3..succ8 cat, 3px) and contam9_direct (succ9 cat, 2.5px), grouped by (exp,det)
for c in ("contam_mid3","contam_mid4","contam_mid5","contam_mid6","contam_mid7","contam_mid8","contam9_direct"):
    A[c]=False
for expcol,flagcol,rad in (("succ3_exp","contam_mid3",3.0),("succ4_exp","contam_mid4",3.0),("succ5_exp","contam_mid5",3.0),("succ6_exp","contam_mid6",3.0),("succ7_exp","contam_mid7",3.0),("succ8_exp","contam_mid8",3.0),("succ_exp","contam9_direct",2.5)):
    for (exp,det),g in A.groupby([expcol,"det"]):
        succ=readcat(str(exp),"f146",int(det))
        if flagcol=="contam9_direct": savexy(str(exp),"f146",int(det),succ)
        fl=contam(g.x.to_numpy(float),g.y.to_numpy(float),g.kron.to_numpy(float),succ,rad)
        A.loc[g.index,flagcol]=fl
        print(expcol,exp,"wfi%02d"%det,"n",len(g),"flagged",int(fl.sum()),flush=True)
A.to_csv(W+"targets_lag9.csv",index=False)
print("lag 9 prim",len(prim),"bright",len(bright),"nullpop(capped)",len(null),"total",len(A))
print(A.groupby("sample").size().to_string())
print("unique succ det-images",A.drop_duplicates(["succ_exp","det"]).shape[0],"pairs (quads)",A.pair_id.nunique())
print("dt_min range %.2f-%.2f"%(A.dt_min.min(),A.dt_min.max()))
for c in ("contam_mid1","contam_mid2","contam_mid3","contam_mid4","contam_mid5","contam_mid6","contam_mid7","contam_mid8","contam9_direct"):
    print(c,"primary flagged",int(((A["sample"]=="primary")&A[c].astype(bool)).sum()))
clean=A[(A["sample"]=="primary")&(~A.contam_mid1.astype(bool))&(~A.contam_mid2.astype(bool))&(~A.contam_mid3.astype(bool))&(~A.contam_mid4.astype(bool))&(~A.contam_mid5.astype(bool))&(~A.contam_mid6.astype(bool))&(~A.contam_mid7.astype(bool))&(~A.contam_mid8.astype(bool))&(~A.contam9_direct.astype(bool))]
print("clean primary",len(clean))
print(A[A["sample"]=="primary"].groupby("det").size().to_string())
