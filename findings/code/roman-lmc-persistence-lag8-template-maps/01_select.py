import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT="the project root"; W=ROOT+"/work/muse_lag8mapslmc/"
os.makedirs(W+"sel_chunks", exist_ok=True)
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1006/L4/") and "_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
print("cat sizes",len(SIZES),flush=True)
SUCCCOLS=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
_cache={}
def readcat(exp,filt,det):
    key=f"roman/public/1006/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    ck=(key,tuple(SUCCCOLS))
    if ck not in _cache:
        out,meta,nb=read_remote_parquet_columns(key,SIZES[key],SUCCCOLS)
        sx=out["x_psf"].astype(float); sy=out["y_psf"].astype(float)
        sok=np.isfinite(sx)&np.isfinite(sy)
        if sok.any():
            _cache[ck]=(cKDTree(np.c_[sx[sok],sy[sok]]),out["aper04_flux"].astype(float)[sok],
                        np.maximum(out["aper04_flux_err"].astype(float)[sok],0),np.where(sok)[0])
        else:
            _cache[ck]=None
    return _cache[ck]
def contam_many(exp,filt,det,x,y,kron,radius):
    c=readcat(exp,filt,det)
    if c is None: return np.zeros(len(x),bool)
    tree,ap,er,_=c
    d,j=tree.query(np.c_[x,y],distance_upper_bound=radius)
    hit=np.isfinite(d)
    out=np.zeros(len(x),bool)
    if hit.any():
        ii=np.nonzero(hit)[0]
        out[ii]=(ap[j[hit]]>0.005*kron[hit])&(ap[j[hit]]>10*er[j[hit]])
    return out
def load1():
    return float(open("/proc/loadavg").read().split()[0])
# predecessor targets: exact lag-1 LMC map list, grp==1006 (read-only), tid = original row index
T=pd.read_csv(ROOT+"/work/muse_lmcpersistencemap/targets_all.csv",dtype={"grp":str,"rprog":str})
T["tid"]=np.arange(len(T))
T=T[T.grp=="1006"].reset_index(drop=True)
print("1006 predecessor targets",len(T),flush=True)
print(T.groupby("sample").size().to_string(),flush=True)
# successor sequences per frozen pair from the lag>=2 audit (ok rows only)
PA=pd.read_csv(W+"pair_audit.csv",dtype={"prog":str})
seq={}
for r in PA[(PA.prog=="1006")].itertuples():
    if bool(r.ok):
        seq.setdefault(str(r.pair_id),{})[int(r.lag)]=str(r.succ_exp)
P1=pd.read_csv(ROOT+"/work/muse_lmcpersistencemap/pairs_selected.csv",dtype={"grp":str})
lag1={str(r.pair_id):str(r.succ_exp) for r in P1.itertuples() if str(r.grp)=="1006"}
for pid in sorted(seq):
    assert lag1[pid] is not None and pid in lag1, pid
    seq[pid][1]=lag1[pid]
# intervening successors lag2-lag7 derived from the 1006 exposure sequence (visit index), mechanics only
_vrows=[r for r in pd.read_csv(ROOT+"/work/transients/followup/CT1_third_roman_visits.csv",dtype={"prog":str}).itertuples() if str(r.prog)=="1006"]
_vrows=sorted(_vrows,key=lambda r: float(r.mjd_mid)); _vidx={str(r.exp):i for i,r in enumerate(_vrows)}
for pid in sorted(seq):
    _pred=str(T[T.pair_id==pid].pred_exp.iloc[0]); _i=_vidx[_pred]
    assert str(_vrows[_i+1].exp)==seq[pid][1], (pid,_pred)
    seq[pid][2]=str(_vrows[_i+2].exp); seq[pid][3]=str(_vrows[_i+3].exp); seq[pid][4]=str(_vrows[_i+4].exp); seq[pid][5]=str(_vrows[_i+5].exp); seq[pid][6]=str(_vrows[_i+6].exp); seq[pid][7]=str(_vrows[_i+7].exp)
    assert str(_vrows[_i+8].exp)==seq[pid][8], (pid,_pred)
print("pairs",{k:len(v) for k,v in seq.items()},flush=True)
chunks=[]
for pair_id,g in T.groupby("pair_id"):
    for lag in (8,):
        sexp=seq[str(pair_id)][lag]
        fn="%ssel_chunks/%s_lag%d.csv"%(W,pair_id,lag)
        if os.path.exists(fn):
            chunks.append(fn); print("skip done",pair_id,lag,flush=True); continue
        if load1()>=40:
            print("GATE WAIT load",load1(),"at",pair_id,lag,flush=True); sys.exit(3)
        xs=g.x.to_numpy(float); ys=g.y.to_numpy(float); kr=g.kron.to_numpy(float)
        cs=np.zeros(len(g),bool); ci=np.zeros(len(g),bool)
        for det,gg in g.groupby("det"):
            m=np.where(g.det.to_numpy()==det)[0]
            cs[m]=contam_many(sexp,str(g.filt.iloc[0]),int(det),xs[m],ys[m],kr[m],2.5)
            for il in range(1,lag):
                ci[m]|=contam_many(seq[str(pair_id)][il],str(g.filt.iloc[0]),int(det),xs[m],ys[m],kr[m],3.0)
        R=g.copy()
        R["prog"]="1006"; R["lag"]=int(lag); R["succ_exp"]=sexp
        R["contam_succ"]=cs; R["contam_interv"]=ci; R["excluded"]=cs|ci
        cols=["tid","prog","filt","det","x","y","kron","ab","sat","sample","pred_exp","succ_exp","lag","pair_id","contam_succ","contam_interv","excluded"]
        R[cols].to_csv(fn,index=False); chunks.append(fn)
        print(pair_id,"lag",lag,"rows",len(R),"excluded",int(R.excluded.sum()),"load",load1(),flush=True)
A=pd.concat([pd.read_csv(fn,dtype={"prog":str}) for fn in sorted(chunks)],ignore_index=True)
A.to_csv(W+"targets_by_lag.csv",index=False)
print(A.groupby(["lag","sample"]).size().to_string())
print("\nexcluded by lag/sample:")
print(A.groupby(["lag","sample"])["excluded"].agg(["sum","count"]).to_string())
print("\nkept by lag/sample:"); print(A[~A.excluded.astype(bool)].groupby(["lag","sample"]).size().to_string())
print("\nunique succ det-images by lag:")
for lag,g in A.groupby("lag"):
    print(lag, g.drop_duplicates(["prog","succ_exp","det"]).shape[0])
print("total rows",len(A),"kept",int((~A.excluded.astype(bool)).sum()))
