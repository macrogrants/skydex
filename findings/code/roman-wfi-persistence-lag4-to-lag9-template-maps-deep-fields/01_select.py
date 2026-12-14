import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapsdeep/"
LAGS=(4,5,6,7,8,9)
# predecessor targets: exact PR1546 list (read-only), row order preserved as tid
T=pd.read_csv(ROOT+"/work/muse_persistencemapsdeep/targets_all.csv",dtype={"prog":str})
T["tid"]=np.arange(len(T))
# pair audit (headers only, frozen criteria impl. in 00_audit_pairs.py)
PA=pd.read_csv(W+"pair_audit.csv",dtype={"prog":str})
ok=PA[PA.ok==True]
succ={}   # (prog,pair_id,lag) -> (succ_exp, succ_filt)
for r in ok.itertuples():
    succ[(str(r.prog),str(r.pair_id),int(r.lag))]=(str(r.succ_exp),str(r.succ_filt))
print("passing pair-lags:",len(succ))
print(ok.groupby(["prog","lag"]).size().to_string())
# full consecutive sequences per pair from exposure tables (for intervening lags 1..L-1)
TR=pd.read_csv(ROOT+"/work/muse_persistence/triples.csv",dtype={"prog":str})
pairs={}  # pair_id -> (prog, pred_exp)
for r in TR.itertuples(): pairs[str(r.triple_id)]=(str(r.prog),str(r.pred_exp))
# 1062 pairs (no passing lag>=4 in audit; included so the empty result is explicit, not a silent skip)
T1062=T[T.prog=="1062"][["pair_id","pred_exp"]].drop_duplicates()
for r in T1062.itertuples(): pairs[str(r.pair_id)]=("1062",str(r.pred_exp))
ET={}
for prog in ("1049","1062","1084"):
    E=pd.read_csv(ROOT+"/data/index/exposures_%s.csv"%prog).sort_values("mjd_mid").reset_index(drop=True)
    E["filtl"]=E.filt.astype(str).str.lower()
    ET[prog]=(E,{str(e):i for i,e in enumerate(E.exp)})
def seq(prog,pred_exp):
    E,idx=ET[prog]; p=idx[str(pred_exp)]
    return {lag:(str(E.exp.iloc[p+lag]),str(E.filtl.iloc[p+lag])) for lag in range(1,10) if p+lag<len(E)}
def catxy(prog,exp,filt,det):
    f="%s/work/transients/cat/%s/%s_%s.parquet"%(ROOT,prog,exp,filt)
    if not os.path.exists(f): return "MISSING"
    t=pd.read_parquet(f,columns=["det","x_psf","y_psf","aper04_flux","aper04_flux_err"])
    t=t[(t.det==det)&np.isfinite(t.x_psf)&np.isfinite(t.y_psf)]
    return t
cache={}
def contam(prog,exp,filt,det,x,y,kron,radius):
    key=(prog,exp,filt,det)
    if key not in cache:
        t=catxy(prog,exp,filt,det)
        cache[key]="MISSING" if (isinstance(t,str) or len(t)==0) else (cKDTree(np.c_[t.x_psf,t.y_psf]),t.aper04_flux.to_numpy(float),np.maximum(t.aper04_flux_err.to_numpy(float),0))
    c=cache[key]
    if c=="MISSING": return None   # untestable -> caller excludes (frozen)
    tree,ap,er=c
    d,j=tree.query([x,y],distance_upper_bound=radius)
    if not np.isfinite(d): return False
    return bool(ap[j]>0.005*kron and ap[j]>10*er[j])
rows=[]; missing=[]
for r in T.itertuples():
    prog=str(r.prog); pair=str(r.pair_id)
    if pair not in pairs: continue
    sq=seq(prog,str(r.pred_exp))
    for lag in LAGS:
        key=(prog,pair,lag)
        if key not in succ: continue
        sexp,sfilt=succ[key]
        kron=float(r.kron); x=float(r.x); y=float(r.y); det=int(r.det)
        cs=contam(prog,sexp,sfilt,det,x,y,kron,2.5)
        ci=False; untest=False
        if cs is None: untest=True
        for il in range(1,lag):
            if il not in sq: untest=True; continue
            iexp,ifilt=sq[il]
            c=contam(prog,iexp,ifilt,det,x,y,kron,3.0)
            if c is None: untest=True
            elif c: ci=True
        if untest: missing.append((prog,pair,lag,int(r.tid)))
        rows.append(dict(tid=int(r.tid),prog=prog,filt=str(r.filt),det=det,x=x,y=y,kron=kron,ab=float(r.ab),
            sat=bool(r.sat),sample=str(r.sample),pred_exp=str(r.pred_exp),succ_exp=sexp,lag=int(lag),
            pair_id=pair,contam_succ=bool(cs),contam_interv=bool(ci),untestable=bool(untestable:=untest),
            excluded=bool(cs or ci or untest)))
A=pd.DataFrame(rows); A.to_csv(W+"targets_by_lag.csv",index=False)
print("\nuntestable rows (missing catalogue):",len(missing), missing[:10])
print(A.groupby(["lag","prog","sample"]).size().to_string())
print("\nexcluded by lag/prog/sample:")
print(A.groupby(["lag","prog","sample"])["excluded"].agg(["sum","count"]).to_string())
print("\nkept by lag/sample:"); print(A[~A.excluded].groupby(["lag","sample"]).size().to_string())
print("\nunique succ det-images by lag:")
for lag,g in A.groupby("lag"):
    print(lag, g.drop_duplicates(["prog","succ_exp","det"]).shape[0], "kept-images", g[~g.excluded].drop_duplicates(["prog","succ_exp","det"]).shape[0])
print("total rows",len(A),"kept",int((~A.excluded).sum()))
