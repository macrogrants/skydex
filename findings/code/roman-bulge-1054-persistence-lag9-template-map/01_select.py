import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT="the project root"
W=ROOT+"/work/muse_lag9mapsbulge/"
BW=ROOT+"/work/muse_bulgepersistence/"
os.makedirs(W+"catxy",exist_ok=True)
def load1():
    try: return float(os.getloadavg()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
    if load1()>=48.0: raise SystemExit("load>=48")
_sess=requests.Session(); _sess.headers.update({"User-Agent":"python-requests"})
_size={}
def cat_size(key):
    if key not in _size:
        r=_sess.head("https://stpubdata.s3.amazonaws.com/"+key,timeout=60); r.raise_for_status()
        _size[key]=int(r.headers["Content-Length"])
    return _size[key]
SUCCCOLS=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
def load_succ(exp,filt,det):
    """Return (xy array, aper04, aper04_err) for one lag-9 successor detector image.
    Catalogue positions saved to own catxy cache (same naming as the bulge bracket cache)."""
    cf="%scatxy/1054_%s_%s_wfi%02d.npy"%(W,str(exp),str(filt),int(det))
    key="roman/public/1054/L4/%s_wfi%02d_%s_cat.parquet"%(exp,int(det),str(filt).lower())
    gate()
    out,meta,nb=read_remote_parquet_columns(key,cat_size(key),SUCCCOLS)
    x=out["x_psf"].astype(float); y=out["y_psf"].astype(float); ok=np.isfinite(x)&np.isfinite(y)
    np.save(cf,np.c_[x[ok],y[ok]].astype("f4"))
    return (np.c_[x,y], out["aper04_flux"].astype(float), out["aper04_flux_err"].astype(float), ok)
T=pd.read_csv(BW+"targets.csv",dtype={"succ1_exp":str,"succ2_exp":str,"succ3_exp":str,"succ4_exp":str,"succ1_filt":str,"succ2_filt":str,"succ3_filt":str,"succ4_filt":str,"pred_exp":str})
T=T[(T["sample"]=="A")&(~T["contam1_25"].astype(bool))].copy()
def lab(r):
    if bool(r.sat) and 16<=float(r.ab)<18: return "primary"
    if bool(r.sat) and float(r.ab)<16: return "bright"
    if (not bool(r.sat)) and 19<=float(r.ab)<21: return "nullpop"
    return None
T["mapsample"]=T.apply(lab,axis=1)
T=T[T.mapsample.notna()].reset_index(drop=True)
print("base pool",len(T),T.groupby("mapsample").size().to_dict(),flush=True)
AU=pd.read_csv(W+"pair_audit.csv",dtype={"pred_exp":str,"succ4_exp":str,"succ_exp":str,"succ_filt":str,"succ5_exp":str,"succ6_exp":str,"succ7_exp":str,"succ8_exp":str})
passed=set(AU[AU.pass_audit.astype(bool)]["quad_id"].astype(str))
succ5={str(r.quad_id):(str(r.succ_exp),str(r.succ_filt),float(r.dt_min)) for r in AU.itertuples()}
print("audit passed quads",sorted(passed),"of",len(AU),flush=True)
S=pd.read_csv(BW+"seqs.csv",dtype={"pred_exp":str})
dets_of={str(r.quad_id):[int(v) for v in str(r.dets).split(",")] for r in S[S["sample"]=="A"].itertuples()}
# Build lag-9 successor catalogue cache + contam9_25 for every base row in a passed sequence.
contam9=np.zeros(len(T),bool); trees={}
for quad in sorted(T["quad_id"].unique()):
    if str(quad) not in passed:
        print("quad",quad,"not audit-passed, no lag-9 rows",flush=True); continue
    exp,filt,dt5=succ5[str(quad)]
    for det in dets_of[str(quad)]:
        gate()
        cf="%scatxy/1054_%s_%s_wfi%02d.npy"%(W,exp,filt,int(det))
        if os.path.exists(cf):
            cxy=np.load(cf)
            # need fluxes too for the contamination test; refetch columns (cache stores positions only)
            key="roman/public/1054/L4/%s_wfi%02d_%s_cat.parquet"%(exp,int(det),str(filt).lower())
            out,meta,nb=read_remote_parquet_columns(key,cat_size(key),SUCCCOLS)
            xy=np.c_[out["x_psf"].astype(float),out["y_psf"].astype(float)]
            ap04=out["aper04_flux"].astype(float); er=out["aper04_flux_err"].astype(float)
        else:
            xy,ap04,er,okm=load_succ(exp,filt,det)
            cxy=np.load(cf)
        ok=np.isfinite(xy[:,0])&np.isfinite(xy[:,1])
        trees[(exp,filt,int(det))]=cKDTree(xy[ok]) if ok.sum() else None
        sel=np.where((T["quad_id"].astype(str)==str(quad))&(T["det"].astype(int)==int(det)))[0]
        if not len(sel) or trees[(exp,filt,int(det))] is None: continue
        tr=cKDTree(xy[ok]); apos=np.where(ok)[0]
        px=T["x"].to_numpy(float)[sel]; py=T["y"].to_numpy(float)[sel]; pk=T["kron"].to_numpy(float)[sel]
        d,j=tr.query(np.c_[px,py],distance_upper_bound=2.5)
        hit=np.isfinite(d)
        if hit.any():
            idx=apos[j[hit]]
            bad=(ap04[idx]>0.005*pk[hit])&(ap04[idx]>10*np.maximum(er[idx],0))
            contam9[sel[hit][bad]]=True
        print("quad",quad,"det",det,"rows",len(sel),"contam9 so far",int(contam9.sum()),"load",load1(),flush=True)
T["contam9_25"]=contam9
# intervening lag-6 (3 px) contamination, recomputed from public L4 lag-6 catalogues
def _contam3(expmap, label):
    out=np.zeros(len(T),bool)
    for quad in sorted(T["quad_id"].unique()):
        if str(quad) not in passed: continue
        expq,filtq=expmap[str(quad)]
        for det in dets_of[str(quad)]:
            gate()
            xy,ap04,er,okm=load_succ(expq,filtq,int(det))
            ok=np.isfinite(xy[:,0])&np.isfinite(xy[:,1])
            sel=np.where((T["quad_id"].astype(str)==str(quad))&(T["det"].astype(int)==int(det)))[0]
            if not len(sel) or ok.sum()==0: continue
            trq=cKDTree(xy[ok]); apos=np.where(ok)[0]
            px=T["x"].to_numpy(float)[sel]; py=T["y"].to_numpy(float)[sel]; pk=T["kron"].to_numpy(float)[sel]
            d,j=trq.query(np.c_[px,py],distance_upper_bound=3.0)
            hit=np.isfinite(d)
            if hit.any():
                idx=apos[j[hit]]
                bad=(ap04[idx]>0.005*pk[hit])&(ap04[idx]>10*np.maximum(er[idx],0))
                out[sel[hit][bad]]=True
            print(label+"contam quad",quad,"det",det,"so far",int(out.sum()),"load",load1(),flush=True)
    return out
succ6exp={str(r.quad_id):(str(r.succ6_exp),str(r.succ_filt)) for r in AU.itertuples()}
contam6_3=_contam3(succ6exp,"lag6")
# intervening lag-8 (3 px) contamination, recomputed from public L4 lag-8 catalogues
succ7exp={str(r.quad_id):(str(r.succ7_exp),str(r.succ_filt)) for r in AU.itertuples()}
contam7_3=_contam3(succ7exp,"lag7")
# intervening lag-5 (3 px) contamination, recomputed from public L4 lag-5 catalogues
succ5exp={str(r.quad_id):(str(r.succ5_exp),str(r.succ_filt)) for r in AU.itertuples()}
contam5_3=np.zeros(len(T),bool)
for quad in sorted(T["quad_id"].unique()):
    if str(quad) not in passed: continue
    e5,f5=succ5exp[str(quad)]
    for det in dets_of[str(quad)]:
        gate()
        xy,ap04,er,okm=load_succ(e5,f5,int(det))
        ok=np.isfinite(xy[:,0])&np.isfinite(xy[:,1])
        sel=np.where((T["quad_id"].astype(str)==str(quad))&(T["det"].astype(int)==int(det)))[0]
        if not len(sel) or ok.sum()==0: continue
        tr5=cKDTree(xy[ok]); apos=np.where(ok)[0]
        px=T["x"].to_numpy(float)[sel]; py=T["y"].to_numpy(float)[sel]; pk=T["kron"].to_numpy(float)[sel]
        d,j=tr5.query(np.c_[px,py],distance_upper_bound=3.0)
        hit=np.isfinite(d)
        if hit.any():
            idx=apos[j[hit]]
            bad=(ap04[idx]>0.005*pk[hit])&(ap04[idx]>10*np.maximum(er[idx],0))
            contam5_3[sel[hit][bad]]=True
        print("lag5contam quad",quad,"det",det,"so far",int(contam5_3.sum()),"load",load1(),flush=True)
T["contam5_3"]=contam5_3
T["contam6_3"]=contam6_3
T["contam7_3"]=contam7_3
succ8exp={str(r.quad_id):(str(r.succ8_exp),str(r.succ_filt)) for r in AU.itertuples()}
contam8_3=_contam3(succ8exp,"lag8")
T["contam8_3"]=contam8_3
def excl(r):
    return bool(r.contam9_25) or bool(r.contam1_3) or bool(r.contam2_3) or bool(r.contam3_3) or bool(r.contam4_3) or bool(r.contam5_3) or bool(r.contam6_3) or bool(r.contam7_3) or bool(r.contam8_3)
keep=np.array([(str(q) in passed) and (not excl(r)) for q,r in zip(T["quad_id"].astype(str),T.itertuples())])
sub=T[keep].copy().reset_index(drop=True)
print("lag9 kept",len(sub),sub.groupby("mapsample").size().to_dict(),"excluded",len(T)-len(sub),flush=True)
print("exclusion breakdown of base pool: contam9_25",int(contam9.sum()),
      "contam1_3",int(T["contam1_3"].astype(bool).sum()),"contam2_3",int(T["contam2_3"].astype(bool).sum()),
      "contam3_3",int(T["contam3_3"].astype(bool).sum()),"contam4_3",int(T["contam4_3"].astype(bool).sum()),"contam5_3",int(contam5_3.sum()),"contam6_3",int(contam6_3.sum()),"contam7_3",int(contam7_3.sum()),"contam8_3",int(contam8_3.sum()),
      "not audit-passed quad rows",int((~T["quad_id"].astype(str).isin(passed)).sum()),flush=True)
SHIFTS=[(0,0),(37,-29),(-29,41)]
dist=np.full((len(sub),3),np.nan); dens16=np.zeros(len(sub))
for i,r in enumerate(sub.itertuples()):
    exp,filt,dt5=succ5[str(r.quad_id)]
    tr=trees.get((exp,filt,int(r.det)))
    if tr is None: continue
    cx,cy=float(r.x),float(r.y)
    for si,(dx,dy) in enumerate(SHIFTS):
        d,_=tr.query([cx+dx,cy+dy],k=1); dist[i,si]=d
    dens16[i]=len(tr.query_ball_point([cx,cy],16.0))
sub["succ_dist_centre"]=dist[:,0]; sub["succ_dist_shiftA"]=dist[:,1]; sub["succ_dist_shiftB"]=dist[:,2]
sub["succ_dens16"]=dens16
sub["symclean3"]=(dist>3.0).all(axis=1)
sub["lag"]=9
sub["succ_exp"]=[succ5[str(q)][0] for q in sub["quad_id"].astype(str)]
sub["succ_filt"]=[succ5[str(q)][1] for q in sub["quad_id"].astype(str)]
sub["dt9_min"]=[succ5[str(q)][2] for q in sub["quad_id"].astype(str)]
_dt8={str(r.quad_id):float(r.dt_min) for r in pd.read_csv(ROOT+"/work/muse_lag8mapsbulge/pair_audit.csv").itertuples()}
sub["dt8_min"]=[_dt8.get(str(q),np.nan) for q in sub["quad_id"].astype(str)]
_dt5={str(r.quad_id):float(r.dt_min) for r in pd.read_csv(ROOT+"/work/muse_lag5mapsbulge/pair_audit.csv").itertuples()}
sub["dt5_min"]=[_dt5.get(str(q),np.nan) for q in sub["quad_id"].astype(str)]
_dt6={str(r.quad_id):float(r.dt_min) for r in pd.read_csv(ROOT+"/work/muse_lag6mapsbulge/pair_audit.csv").itertuples()}
sub["dt6_min"]=[_dt6.get(str(q),np.nan) for q in sub["quad_id"].astype(str)]
_dt7={str(r.quad_id):float(r.dt_min) for r in pd.read_csv(ROOT+"/work/muse_lag7mapsbulge/pair_audit.csv").itertuples()}
sub["dt7_min"]=[_dt7.get(str(q),np.nan) for q in sub["quad_id"].astype(str)]
sub["excluded_lag"]=False
cols=["lag","quad_id","det","x","y","ra","dec","kron","ab","sat","filt","pred_exp","pred_filt",
      "succ_exp","succ_filt","dt1_min","dt2_min","dt3_min","dt4_min","dt5_min","dt6_min","dt7_min","dt8_min","dt9_min","exptime_pred","date","pred_field",
      "pred_nneigh12","pred_nndist","succ_dist_centre","succ_dist_shiftA","succ_dist_shiftB",
      "succ_dens16","symclean3","mapsample","contam1_25","contam1_3","contam2_25","contam2_3","contam3_25","contam4_25","contam3_3","contam4_3","contam5_3","contam6_3","contam7_3","contam8_3","contam9_25"]
sub[cols].to_csv(W+"targets_by_lag.csv",index=False)
print("TOTAL kept target-lag rows",len(sub))
print(sub.groupby(["lag","mapsample"]).size().to_string())
print("symclean fraction by lag x sample:\n",sub.groupby(["lag","mapsample"])["symclean3"].mean().to_string())
print("unique lag succ det-images",sub.drop_duplicates(["lag","succ_exp","succ_filt","det"]).shape[0])
print("catxy files built",len(trees))
