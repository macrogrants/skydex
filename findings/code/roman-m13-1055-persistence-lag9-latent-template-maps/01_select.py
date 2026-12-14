import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsm13/"
# base targets: exact M13 lag-1 map list (read-only), tid = row order there
T=pd.read_csv(ROOT+"/work/muse_m13persistencemap/targets_all.csv",dtype={"prog":str})
T["tid"]=np.arange(len(T))
# PR1419 contamin flags (contam_mid1 = lag1 catalogue @3px, contam_mid2 = lag2 catalogue @3px)
P=pd.read_csv(ROOT+"/work/muse_m13persistence/targets.csv")
P=P[P["sample"]=="A"].copy()
key=lambda d: list(zip(d.pred_id.astype(str), d.det.astype(int), np.round(d.x.to_numpy(float),3), np.round(d.y.to_numpy(float),3)))
pmap={k:(bool(r.contam_mid1),bool(r.contam_mid2)) for k,r in zip(key(P),P.itertuples())}
hits=[pmap.get(k,(np.nan,np.nan)) for k in key(T.rename(columns={"pair_id":"pred_id"}))]
T["contam_mid1"]=[h[0] for h in hits]; T["contam_mid2"]=[h[1] for h in hits]
print("flag merge matched", int(T.contam_mid1.notna().sum()), "of", len(T))
assert T.contam_mid1.notna().all()
# pair audit successors
PA=pd.read_csv(W+"pair_audit.csv",dtype={"pred_exp":str,"succ_exp":str})
smap={}
for r in PA.itertuples():
    smap[(str(r.pred_id),int(r.lag))]=(str(r.succ_exp),bool(r.ok),float(r.sep_arcsec),float(r.dt_s))
# successor-catalogue contamination tests: lag-9 succ catalogue @2.5px (direct), lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 succ catalogues @3px (intervening mid3/mid4/mid5/mid6/mid7/mid8, frozen in RULES)
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1055/L4/r01055") and "_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
_cache={}
def succ_cat(exp,det):
    ck=(exp,det)
    if ck not in _cache:
        kkey="roman/public/1055/L4/%s_wfi%02d_f146_cat.parquet"%(exp,det)
        out,meta,nb=read_remote_parquet_columns(kkey,SIZES[kkey],["x_psf","y_psf","aper04_flux","aper04_flux_err"])
        ok=np.isfinite(out["x_psf"])&np.isfinite(out["y_psf"])
        _cache[ck]=(cKDTree(np.c_[out["x_psf"][ok],out["y_psf"][ok]]),out["aper04_flux"][ok],np.maximum(out["aper04_flux_err"][ok],0))
    return _cache[ck]
def contam_succ(exp,det,x,y,kron,radius=2.5):
    tree,ap,er=succ_cat(exp,det)
    d,j=tree.query([x,y],distance_upper_bound=radius)
    if not np.isfinite(d): return False
    return bool(ap[j]>0.005*kron and ap[j]>10*er[j])
rows=[]
for r in T.itertuples():
    for lag in (9,):
        sexp,ok,sep,dt=smap.get((str(r.pair_id),lag),(None,False,np.nan,np.nan))
        if not ok: continue
        cs=contam_succ(sexp,int(r.det),float(r.x),float(r.y),float(r.kron),2.5)
        sexp3,ok3,_,_=smap.get((str(r.pair_id),3),(None,False,np.nan,np.nan))
        sexp4,ok4,_,_=smap.get((str(r.pair_id),4),(None,False,np.nan,np.nan))
        sexp5,ok5,_,_=smap.get((str(r.pair_id),5),(None,False,np.nan,np.nan))
        sexp6,ok6,_,_=smap.get((str(r.pair_id),6),(None,False,np.nan,np.nan))
        sexp7,ok7,_,_=smap.get((str(r.pair_id),7),(None,False,np.nan,np.nan))
        sexp8,ok8,_,_=smap.get((str(r.pair_id),8),(None,False,np.nan,np.nan))
        assert ok3 and sexp3 and sexp3!="None", (str(r.pair_id),sexp3)
        assert ok4 and sexp4 and sexp4!="None", (str(r.pair_id),sexp4)
        assert ok5 and sexp5 and sexp5!="None", (str(r.pair_id),sexp5)
        assert ok6 and sexp6 and sexp6!="None", (str(r.pair_id),sexp6)
        assert ok7 and sexp7 and sexp7!="None", (str(r.pair_id),sexp7)
        assert ok8 and sexp8 and sexp8!="None", (str(r.pair_id),sexp8)
        cmid3=contam_succ(sexp3,int(r.det),float(r.x),float(r.y),float(r.kron),3.0)
        cmid4=contam_succ(sexp4,int(r.det),float(r.x),float(r.y),float(r.kron),3.0)
        cmid5=contam_succ(sexp5,int(r.det),float(r.x),float(r.y),float(r.kron),3.0)
        cmid6=contam_succ(sexp6,int(r.det),float(r.x),float(r.y),float(r.kron),3.0)
        cmid7=contam_succ(sexp7,int(r.det),float(r.x),float(r.y),float(r.kron),3.0)
        cmid8=contam_succ(sexp8,int(r.det),float(r.x),float(r.y),float(r.kron),3.0)
        ci=bool(r.contam_mid1 or r.contam_mid2 or cmid3 or cmid4 or cmid5 or cmid6 or cmid7 or cmid8)
        rows.append(dict(tid=int(r.tid),prog="1055",filt="f146",det=int(r.det),x=float(r.x),y=float(r.y),kron=float(r.kron),ab=float(r.ab),
            sat=bool(r.sat),sample=str(r.sample),pred_exp=str(r.pred_exp),succ_exp=sexp,lag=int(lag),
            pair_id=str(r.pair_id),block=str(r.block),sep_arcsec=sep,dt_s=dt,
            contam_succ=bool(cs),contam_interv=bool(ci),excluded=bool(cs or ci)))
A=pd.DataFrame(rows); A.to_csv(W+"targets_by_lag.csv",index=False)
print(A.groupby(["lag","block","sample"]).size().to_string())
print("\nexcluded by lag/block/sample:")
print(A.groupby(["lag","block","sample"])["excluded"].agg(["sum","count"]).to_string())
print("\nkept by lag/sample:"); print(A[~A.excluded].groupby(["lag","sample"]).size().to_string())
for lag,g in A.groupby("lag"):
    print("lag",lag,"unique succ det-images",g.drop_duplicates(["succ_exp","det"]).shape[0],"kept-images",g[~g.excluded].drop_duplicates(["succ_exp","det"]).shape[0])
print("total rows",len(A),"kept",int((~A.excluded).sum()),"base tids",A.tid.nunique())
