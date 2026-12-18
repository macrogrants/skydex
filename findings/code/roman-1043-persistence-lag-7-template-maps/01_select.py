import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_lag7maps1043/"; PW=ROOT+"/work/muse_1043persistence/"
LMW=ROOT+"/work/muse_1043persistencemap/"; CACHE=ROOT+"/work/muse_1043deepvar/cache/catcompact/"
os.makedirs(W,exist_ok=True); os.makedirs(W+"catxy_lag/",exist_ok=True)
T=pd.read_csv(LMW+"targets_all.csv",dtype={"pred_exp":str,"succ1_exp":str,"pred_filt":str,"succ1_filt":str,"pair_id":str})
print("lag-1 map base targets",len(T),flush=True)
AUD=pd.read_csv(W+"pair_audit.csv",dtype={"pair_id":str,"succ_exp":str,"succ1_exp":str,"succ_filt":str,"pred_exp":str})
succmap={(str(r.pair_id),int(r.lag)):(str(r.succ_exp),str(r.succ_filt),float(r.dt_from_pred_min),str(r.succ2_exp),str(r.succ2_filt),str(r.succ3_exp),str(r.succ3_filt),str(r.succ4_exp),str(r.succ4_filt),str(r.succ5_exp),str(r.succ5_filt),str(r.succ6_exp),str(r.succ6_filt)) for r in AUD.itertuples() if bool(getattr(r,"pass_audit",True))}
print("audit pair-lags",len(succmap),flush=True)
# compact-cache catalogue loader (per exp: per-det arrays + trees), read-only
_cat={}
def cat(exp,filt,det):
    k=(str(exp),str(filt),int(det))
    if k in _cat: return _cat[k]
    f="%s%s_%s.parquet"%(CACHE,str(exp),str(filt))
    t=pq.read_table(f,columns=["x_psf","y_psf","aper02_flux","aper02_flux_err","det"])
    m=t.column("det").to_numpy()==int(det)
    x=t.column("x_psf").to_numpy()[m].astype(float); y=t.column("y_psf").to_numpy()[m].astype(float)
    fl=t.column("aper02_flux").to_numpy()[m].astype(float); fe=t.column("aper02_flux_err").to_numpy()[m].astype(float)
    ok=np.isfinite(x)&np.isfinite(y)
    out=(np.c_[x[ok],y[ok]],fl[ok],fe[ok])
    _cat[k]=out
    return out
def tree_of(exp,filt,det):
    xy,_,_=cat(exp,filt,det)
    return cKDTree(xy) if len(xy) else None
def contam_test(exp,filt,det,cx,cy,radius,predflux):
    """True if any catalogue source within radius px passes aper02 > 0.005*predflux and > 10*err."""
    xy,fl,fe=cat(exp,filt,det)
    if len(xy)==0: return False
    tr=cKDTree(xy)
    idx=tr.query_ball_point([cx,cy],radius)
    if not idx: return False
    return bool(np.any((fl[idx]>0.005*predflux)&(fl[idx]>10*fe[idx])))
SHIFTS=[(0,0),(37,-29),(-29,41)]
rows=[]
for bi,r in enumerate(T.itertuples()):
    cx,cy=float(r.x),float(r.y); det=int(r.det); predflux=float(r.normflux)
    if (str(r.pair_id),7) not in succmap: continue
    for lag in (7,):
        sexp,sfilt,dtmin,s2exp,s2filt,s3exp,s3filt,s4exp,s4filt,s5exp,s5filt,s6exp,s6filt=succmap[(str(r.pair_id),lag)]
        c_succ=contam_test(sexp,sfilt,det,cx,cy,2.5,predflux)
        interv=[]
        interv_exps=[(str(r.succ1_exp),str(r.succ1_filt)),(s2exp,s2filt),(s3exp,s3filt),(s4exp,s4filt),(s5exp,s5filt),(s6exp,s6filt)]
        c_int=False
        for iexp,ifilt in interv_exps:
            if contam_test(iexp,ifilt,det,cx,cy,3.0,predflux): c_int=True; interv.append(iexp)
        tr=tree_of(sexp,sfilt,det)
        dist=np.full(3,np.nan)
        if tr is not None:
            for si,(dx,dy) in enumerate(SHIFTS):
                dist[si],_=tr.query([cx+dx,cy+dy],k=1)
        rows.append(dict(lag=lag,tilesamp=str(r.tilesamp),pair_id=str(r.pair_id),epoch_block=str(r.epoch_block),
            det=det,pred_exp=str(r.pred_exp),pred_filt=str(r.pred_filt),succ1_exp=str(r.succ1_exp),succ1_filt=str(r.succ1_filt),
            succ_exp=sexp,succ_filt=sfilt,x=cx,y=cy,ra=float(r.ra),dec=float(r.dec),normflux=predflux,
            ab=float(r.ab),absub_lt15=bool(r.absub_lt15),sat=bool(r.sat),image_flags=int(r.image_flags),
            disp_px=float(r.disp_px),dt_from_pred_min=dtmin,mapsample=str(r.mapsample),
            contam_succ=bool(c_succ),contam_interv=bool(c_int),contamL=bool(c_succ or c_int),
            succ_dist_centre=dist[0],succ_dist_shiftA=dist[1],succ_dist_shiftB=dist[2],
            symclean3=bool(np.all(dist>3.0))))
    if bi%500==0: print("rows",bi,flush=True)
O=pd.DataFrame(rows)
O.to_csv(W+"targets_by_lag.csv",index=False)
print("target-lag rows",len(O))
print("contamL excluded by lag x samp x sample:\n",O.groupby(["lag","tilesamp","mapsample"])["contamL"].agg(["sum","count"]).to_string())
K=O[~O.contamL].copy()
K.to_csv(W+"targets_all.csv",index=False)
print("kept rows",len(K))
print(K.groupby(["lag","tilesamp","mapsample"]).size().to_string())
print("unique succ det-images by lag:\n",K.groupby("lag").apply(lambda g: g.drop_duplicates(["succ_exp","succ_filt","det"]).shape[0]).to_string())
# catxy caches for lag-7 successor images (ring-exclusion trees in 02_stack)
keys=sorted(set(zip(K.succ_exp.astype(str),K.succ_filt.astype(str),K.det.astype(int))))
for exp,filt,det in keys:
    fn="%scatxy_lag/%s_%s_wfi%02d.npy"%(W,exp,filt,det)
    if not os.path.exists(fn):
        xy,_,_=cat(exp,filt,det)
        np.save(fn,xy.astype("f4"))
print("catxy_lag images",len(keys))
print("A primary lag7 per det min/max",K[(K.lag==7)&(K.tilesamp=="A")&(K.mapsample=="primary")].groupby("det").size().min(),K[(K.lag==7)&(K.tilesamp=="A")&(K.mapsample=="primary")].groupby("det").size().max())
