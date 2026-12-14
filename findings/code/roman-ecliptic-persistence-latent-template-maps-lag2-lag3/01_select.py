import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from catread import read_remote_parquet_columns
from s3util import ls
ROOT="the project root"
W=ROOT+"/work/muse_lag2mapsecliptic/"; EW=ROOT+"/work/muse_eclipticpersistence/"; LW=ROOT+"/work/muse_eclipticpersistencemap/"
os.makedirs(W,exist_ok=True)
# --- reproduce the ecliptic lag-1 map target list exactly (orig_tid is its row order) ---
P=pd.read_csv(EW+"targets.csv",dtype={"succ1_exp":str,"succ1_filt":str,"succ2_exp":str,"succ2_filt":str,"succ3_exp":str,"succ3_filt":str})
P=P[~P["contam1"].astype(bool)].copy()
def lab(r):
    if bool(r.sat) and 16<=float(r.ab)<18: return "primary"
    if bool(r.sat) and float(r.ab)<16: return "bright"
    if (not bool(r.sat)) and 19<=float(r.ab)<21: return "nullpop"
    return None
P["mapsample"]=P.apply(lab,axis=1)
P=P[P.mapsample.notna()].reset_index(drop=True)
L1=pd.read_csv(LW+"targets_all.csv",dtype={"succ1_exp":str,"succ1_filt":str})
assert len(P)==len(L1), (len(P),len(L1))
same = (P["sample"].to_numpy()==L1["sample"].to_numpy()) & (P["item_id"].to_numpy()==L1["item_id"].to_numpy()) \
     & (P["prog"].to_numpy()==L1["prog"].to_numpy()) & (P["det"].to_numpy()==L1["det"].to_numpy()) \
     & np.isclose(P["x"].to_numpy(float),L1["x"].to_numpy(float)) & np.isclose(P["y"].to_numpy(float),L1["y"].to_numpy(float)) \
     & (P["mapsample"].to_numpy()==L1["samplelabel"].to_numpy()) & (P["succ1_exp"].to_numpy()==L1["succ1_exp"].to_numpy())
assert bool(same.all()), "lag-1 target correspondence failed at %d rows"%int((~same).sum())
P["orig_tid"]=np.arange(len(P))
print("reproduced lag-1 map targets:",len(P))
print(P.groupby(["sample","mapsample"]).size().to_string())
# --- L4 catalogue sizes (PR1417 pattern) for the lag-L successor flux test ---
SIZES={}
for prog in ("1020","1083"):
    _,keys=ls("roman/public/%s/L4/"%prog)
    for k,m,s in keys:
        if k.endswith("_cat.parquet") and "_p_" not in k: SIZES[k]=s
SUCCCOLS=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
_cache={}
def succ_cat(prog,exp,filt,det):
    key="roman/public/%d/L4/%s_wfi%02d_%s_cat.parquet"%(int(prog),str(exp),int(det),str(filt))
    ck=(key,tuple(SUCCCOLS))
    if ck not in _cache:
        out,meta,nb=read_remote_parquet_columns(key,SIZES[key],SUCCCOLS)
        x=out["x_psf"].astype(float); y=out["y_psf"].astype(float); ok=np.isfinite(x)&np.isfinite(y)
        _cache[ck]=(cKDTree(np.c_[x[ok],y[ok]]), out["aper04_flux"].astype(float)[ok], np.maximum(out["aper04_flux_err"].astype(float)[ok],0)) if ok.any() else (None,None,None)
    return _cache[ck]
def contam_succ(prog,exp,filt,det,x,y,kron):
    # exact PR1417 flux test at 2.5 px; catalogue fetched lazily only when the
    # cached successor positions put a source inside 2.5 px (identical outcome).
    tree,ap,er=succ_cat(prog,exp,filt,det)
    if tree is None: return False
    d,j=tree.query([x,y],distance_upper_bound=2.5)
    if not np.isfinite(d): return False
    return bool(ap[j]>0.005*kron and ap[j]>10*er[j])
# --- catxy trees (positions) per successor det-image, for crowding + lazy trigger ---
trees={}
def xy_tree(prog,exp,filt,det):
    k=(int(prog),str(exp),str(filt),int(det))
    if k not in trees:
        f="%scatxy/%d_%s_%s_wfi%02d.npy"%(EW,int(prog),str(exp),str(filt),int(det))
        a=np.load(f).astype(float) if os.path.exists(f) else np.empty((0,2))
        trees[k]=cKDTree(a) if len(a) else None
    return trees[k]
SHIFTS=[(0,0),(37,-29),(-29,41)]
rows=[]; nfetch0=0
for r in P.itertuples():
    for lag in (2,3):
        sexp=getattr(r,"succ%d_exp"%lag); sfilt=getattr(r,"succ%d_filt"%lag)
        if sexp is None or (isinstance(sexp,float) and np.isnan(sexp)) or str(sexp)=="" or str(sexp)=="nan": continue
        sexp=str(sexp); sfilt=str(sfilt)
        # intervening catalogue flags (frozen PR1417 same-test flags, read-only)
        ci = bool(r.contam_mid1) if lag==2 else bool(bool(r.contam_mid1) or bool(r.contam_mid2))
        tr=xy_tree(r.prog,sexp,sfilt,int(r.det))
        cx,cy=float(r.x),float(r.y); dist=np.full(3,np.nan); dens16=0.0
        if tr is not None:
            for si,(dx,dy) in enumerate(SHIFTS):
                d,_=tr.query([cx+dx,cy+dy],k=1); dist[si]=d
            dens16=float(len(tr.query_ball_point([cx,cy],16.0)))
        cs=False
        if np.isfinite(dist[0]) and dist[0]<=2.5:
            cs=contam_succ(r.prog,sexp,sfilt,int(r.det),cx,cy,float(r.kron))
        rows.append(dict(orig_tid=int(r.orig_tid),lag=int(lag),sample=r.sample,item_id=r.item_id,prog=int(r.prog),det=int(r.det),
                         filt=r.filt,x=cx,y=cy,ra=float(r.ra),dec=float(r.dec),kron=float(r.kron),ab=float(r.ab),ab_bin=r.ab_bin,sat=bool(r.sat),
                         succ_exp=sexp,succ_filt=sfilt,exptime_pred=float(r.exptime_pred),
                         contam_succ=bool(cs),contam_interv=bool(ci),excluded=bool(cs or ci),
                         succ_dist_centre=float(dist[0]),succ_dist_shiftA=float(dist[1]),succ_dist_shiftB=float(dist[2]),
                         succ_dens16=dens16,symclean3=bool(np.isfinite(dist).all() and (dist>3.0).all()),
                         samplelabel=r.mapsample))
A=pd.DataFrame(rows); A["tid"]=np.arange(len(A))
A.to_csv(W+"targets_by_lag.csv",index=False)
print("\nrows by lag/sample/mapsample (all):"); print(A.groupby(["lag","sample","samplelabel"]).size().to_string())
print("\nexcluded by lag/sample:"); print(A.groupby(["lag","sample"])["excluded"].agg(["sum","count"]).to_string())
print("contam_succ by lag:",A.groupby("lag")["contam_succ"].sum().to_dict()," contam_interv by lag:",A.groupby("lag")["contam_interv"].sum().to_dict())
print("\nkept by lag/sample/mapsample:"); print(A[~A.excluded].groupby(["lag","sample","samplelabel"]).size().to_string())
print("\nunique succ det-images per lag/sample:")
for (lag,es),g in A.groupby(["lag","sample"]):
    print(lag,es,g.drop_duplicates(["prog","succ_exp","succ_filt","det"]).shape[0])
print("total rows",len(A),"kept",int((~A.excluded).sum()),"catalogues fetched for flux test",len(_cache))
print("symclean fraction kept:\n",A[~A.excluded].groupby(["lag","sample","samplelabel"])["symclean3"].mean().to_string())
