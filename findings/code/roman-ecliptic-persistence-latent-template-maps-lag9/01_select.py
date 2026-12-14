import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from catread import read_remote_parquet_columns
from s3util import ls
ROOT="the project root"
W=ROOT+"/work/muse_lag9mapsecliptic/"; EW=ROOT+"/work/muse_eclipticpersistence/"; LW=ROOT+"/work/muse_eclipticpersistencemap/"
os.makedirs(W,exist_ok=True); os.makedirs(W+"catxy",exist_ok=True)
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
# --- lag-9 pairs from the header audit (passing only) + succ1-8 sequence ---
A=pd.read_csv(W+"pair_audit.csv",dtype={"prog":str,"pred_exp":str,"succ_exp":str,"succ_filt":str,"succ1_exp":str,"succ2_exp":str,"succ3_exp":str,"succ1_filt":str,"succ2_filt":str,"succ3_filt":str,"succ4_exp":str,"succ4_filt":str,"succ5_exp":str,"succ5_filt":str,"succ6_exp":str,"succ6_filt":str,"succ7_exp":str,"succ7_filt":str,"succ8_exp":str,"succ8_filt":str})
OK=A[A["pass_frozen"].astype(bool)].copy()
print("passing lag-9 items by sample:"); print(OK.groupby("sample").size().to_string())
lag9={(str(r.sample),str(r.item_id)):(str(r.succ_exp),str(r.succ_filt)) for r in OK.itertuples()}
seq3={(str(r.sample),str(r.item_id)):(str(r.succ3_exp),str(r.succ3_filt)) for r in A.itertuples()}
seq4={(str(r.sample),str(r.item_id)):(str(r.succ4_exp),str(r.succ4_filt)) for r in A.itertuples()}
seq5={(str(r.sample),str(r.item_id)):(str(r.succ5_exp),str(r.succ5_filt)) for r in A.itertuples()}
seq6={(str(r.sample),str(r.item_id)):(str(r.succ6_exp),str(r.succ6_filt)) for r in A.itertuples()}
seq7={(str(r.sample),str(r.item_id)):(str(r.succ7_exp),str(r.succ7_filt)) for r in A.itertuples()}
seq8={(str(r.sample),str(r.item_id)):(str(r.succ8_exp),str(r.succ8_filt)) for r in A.itertuples()}
# --- L4 catalogue sizes (PR1417 pattern) ---
SIZES={}
for prog in ("1020","1083"):
    _,keys=ls("roman/public/%s/L4/"%prog)
    for k,m,s in keys:
        if k.endswith("_cat.parquet") and "_p_" not in k: SIZES[k]=s
COLS=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
_cache={}
def fetch_cat(prog,exp,filt,det):
    """(tree, aper, err, xy) for one det-image, remote-read; xy cached to W catxy."""
    key=(int(prog),str(exp),str(filt),int(det))
    if key in _cache: return _cache[key]
    skey="roman/public/%d/L4/%s_wfi%02d_%s_cat.parquet"%(int(prog),str(exp),int(det),str(filt))
    out,meta,nb=read_remote_parquet_columns(skey,SIZES[skey],COLS)
    x=out["x_psf"].astype(float); y=out["y_psf"].astype(float); ok=np.isfinite(x)&np.isfinite(y)
    xy=np.c_[x[ok],y[ok]]
    np.save("%scatxy/%d_%s_%s_wfi%02d.npy"%(W,int(prog),str(exp),str(filt),int(det)),xy)
    res=(cKDTree(xy) if len(xy) else None, out["aper04_flux"].astype(float)[ok], np.maximum(out["aper04_flux_err"].astype(float)[ok],0), xy)
    _cache[key]=res; return res
def load_xy(prog,exp,filt,det):
    """positions only: EW PR1417 cache, else this task cache, else remote fetch."""
    for base in (EW+"catxy/", W+"catxy/"):
        f="%s%d_%s_%s_wfi%02d.npy"%(base,int(prog),str(exp),str(filt),int(det))
        if os.path.exists(f):
            a=np.load(f).astype(float); return a
    return fetch_cat(prog,exp,filt,det)[3]
def flux_test(prog,exp,filt,det,x,y,kron,radius):
    tree,ap,er,_=fetch_cat(prog,exp,filt,det)
    if tree is None: return False
    d,j=tree.query([x,y],distance_upper_bound=radius)
    if not np.isfinite(d): return False
    return bool(ap[j]>0.005*kron and ap[j]>10*er[j])
def near_source(prog,exp,filt,det,x,y,radius):
    xy=load_xy(prog,exp,filt,det)
    if len(xy)==0: return False
    d,_=cKDTree(xy).query([x,y],distance_upper_bound=radius)
    return bool(np.isfinite(d))
SHIFTS=[(0,0),(37,-29),(-29,41)]
rows=[]; untest=0
trees4={}
def tree4(prog,exp,filt,det):
    k=(int(prog),str(exp),str(filt),int(det))
    if k not in trees4:
        xy=load_xy(prog,exp,filt,det); trees4[k]=cKDTree(xy) if len(xy) else None
    return trees4[k]
for r in P.itertuples():
    k9=(str(r.sample),str(r.item_id))
    if k9 not in lag9: continue
    sexp,sfilt=lag9[k9]; lag3exp,lag3filt=seq3[k9]; lag4exp,lag4filt=seq4[k9]; lag5exp,lag5filt=seq5[k9]; lag6exp,lag6filt=seq6[k9]; lag7exp,lag7filt=seq7[k9]; lag8exp,lag8filt=seq8[k9]
    cx,cy=float(r.x),float(r.y); det=int(r.det); kron=float(r.kron)
    # intervening lag-3 catalogue test (flux fetched only when a source sits within 3 px, identical outcome)
    cm3=False
    try:
        if near_source(r.prog,lag3exp,lag3filt,det,cx,cy,3.0):
            cm3=flux_test(r.prog,lag3exp,lag3filt,det,cx,cy,kron,3.0)
    except Exception as e:
        print("lag3 test failed",k9,lag3exp,repr(e)[:120]); untest+=1; cm3=True
    cm4=False
    try:
        if near_source(r.prog,lag4exp,lag4filt,det,cx,cy,3.0):
            cm4=flux_test(r.prog,lag4exp,lag4filt,det,cx,cy,kron,3.0)
    except Exception as e:
        print("lag4 test failed",k9,lag4exp,repr(e)[:120]); untest+=1; cm4=True
    cm5=False
    try:
        if near_source(r.prog,lag5exp,lag5filt,det,cx,cy,3.0):
            cm5=flux_test(r.prog,lag5exp,lag5filt,det,cx,cy,kron,3.0)
    except Exception as e:
        print("lag5 test failed",k9,lag5exp,repr(e)[:120]); untest+=1; cm5=True
    cm6=False
    try:
        if near_source(r.prog,lag6exp,lag6filt,det,cx,cy,3.0):
            cm6=flux_test(r.prog,lag6exp,lag6filt,det,cx,cy,kron,3.0)
    except Exception as e:
        print("lag6 test failed",k9,lag6exp,repr(e)[:120]); untest+=1; cm6=True
    cm7=False
    try:
        if near_source(r.prog,lag7exp,lag7filt,det,cx,cy,3.0):
            cm7=flux_test(r.prog,lag7exp,lag7filt,det,cx,cy,kron,3.0)
    except Exception as e:
        print("lag7 test failed",k9,lag7exp,repr(e)[:120]); untest+=1; cm7=True
    cm8=False
    try:
        if near_source(r.prog,lag8exp,lag8filt,det,cx,cy,3.0):
            cm8=flux_test(r.prog,lag8exp,lag8filt,det,cx,cy,kron,3.0)
    except Exception as e:
        print("lag8 test failed",k9,lag8exp,repr(e)[:120]); untest+=1; cm8=True
    ci=bool(bool(r.contam_mid1) or bool(r.contam_mid2) or cm3 or cm4 or cm5 or cm6 or cm7 or cm8)
    # lag-9 successor test + crowding (positions fetched for every needed det-image)
    tr=tree4(r.prog,sexp,sfilt,det); dist=np.full(3,np.nan); dens16=0.0; cs=False
    if tr is not None:
        for si,(dx,dy) in enumerate(SHIFTS):
            d,_=tr.query([cx+dx,cy+dy],k=1); dist[si]=d
        dens16=float(len(tr.query_ball_point([cx,cy],16.0)))
        if np.isfinite(dist[0]) and dist[0]<=2.5:
            cs=flux_test(r.prog,sexp,sfilt,det,cx,cy,kron,2.5)
    rows.append(dict(orig_tid=int(r.orig_tid),lag=9,sample=r.sample,item_id=r.item_id,prog=int(r.prog),det=det,
                     filt=r.filt,x=cx,y=cy,ra=float(r.ra),dec=float(r.dec),kron=kron,ab=float(r.ab),ab_bin=r.ab_bin,sat=bool(r.sat),
                     succ_exp=sexp,succ_filt=sfilt,exptime_pred=float(r.exptime_pred),
                     contam_succ=bool(cs),contam_interv=bool(ci),contam_mid3=bool(cm3),contam_mid4=bool(cm4),contam_mid5=bool(cm5),contam_mid6=bool(cm6),contam_mid7=bool(cm7),contam_mid8=bool(cm8),excluded=bool(cs or ci),
                     succ_dist_centre=float(dist[0]),succ_dist_shiftA=float(dist[1]),succ_dist_shiftB=float(dist[2]),
                     succ_dens16=dens16,symclean3=bool(np.isfinite(dist).all() and (dist>3.0).all()),
                     samplelabel=r.mapsample))
A2=pd.DataFrame(rows); A2["tid"]=np.arange(len(A2))
A2.to_csv(W+"targets_by_lag.csv",index=False)
print("\nrows by sample/mapsample (all):"); print(A2.groupby(["sample","samplelabel"]).size().to_string())
print("\nexcluded by sample:"); print(A2.groupby("sample")["excluded"].agg(["sum","count"]).to_string())
print("contam_succ:",int(A2["contam_succ"].sum())," contam_interv:",int(A2["contam_interv"].sum())," contam_mid3:",int(A2["contam_mid3"].sum())," contam_mid4:",int(A2["contam_mid4"].sum())," contam_mid5:",int(A2["contam_mid5"].sum())," contam_mid6:",int(A2["contam_mid6"].sum())," contam_mid7:",int(A2["contam_mid7"].sum())," contam_mid8:",int(A2["contam_mid8"].sum())," untestable interv failures:",untest)
print("\nkept by sample/mapsample:"); print(A2[~A2.excluded].groupby(["sample","samplelabel"]).size().to_string())
print("\nunique succ det-images:")
sub=A2.drop_duplicates(["prog","succ_exp","succ_filt","det"]); print(sub.shape[0]); print(sub.groupby("sample").size().to_string())
print("total rows",len(A2),"kept",int((~A2.excluded).sum()),"catalogues fetched",len(_cache))
print("symclean fraction kept:\n",A2[~A2.excluded].groupby(["sample","samplelabel"])["symclean3"].mean().to_string())
