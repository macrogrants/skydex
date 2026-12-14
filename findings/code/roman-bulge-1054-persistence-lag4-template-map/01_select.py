import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"
W=ROOT+"/work/muse_lag4mapsbulge/"
BW=ROOT+"/work/muse_bulgepersistence/"
os.makedirs(W,exist_ok=True)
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
def excl(r,lag):
    return bool(r.contam4_25) or bool(r.contam1_3) or bool(r.contam2_3) or bool(r.contam3_3)
trees={}
def tree(exp,filt,det):
    k=(str(exp),str(filt),int(det))
    if k not in trees:
        f="%scatxy/1054_%s_%s_wfi%02d.npy"%(BW,str(exp),str(filt),int(det))
        a=np.load(f).astype(float) if os.path.exists(f) else np.empty((0,2))
        trees[k]=cKDTree(a) if len(a) else None
    return trees[k]
SHIFTS=[(0,0),(37,-29),(-29,41)]
rows=[]
for lag in (4,):
    ecol="succ%d_exp"%lag; fcol="succ%d_filt"%lag
    sub=T[[not excl(r,lag) for r in T.itertuples()]].copy()
    print("lag",lag,"kept",len(sub),sub.groupby("mapsample").size().to_dict(),"excluded",len(T)-len(sub),flush=True)
    dist=np.full((len(sub),3),np.nan); dens16=np.zeros(len(sub))
    sub=sub.reset_index(drop=True)
    for i,r in enumerate(sub.itertuples()):
        tr=tree(getattr(r,ecol),getattr(r,fcol),int(r.det))
        if tr is None: continue
        cx,cy=float(r.x),float(r.y)
        for si,(dx,dy) in enumerate(SHIFTS):
            d,_=tr.query([cx+dx,cy+dy],k=1); dist[i,si]=d
        dens16[i]=len(tr.query_ball_point([cx,cy],16.0))
    sub["succ_dist_centre"]=dist[:,0]; sub["succ_dist_shiftA"]=dist[:,1]; sub["succ_dist_shiftB"]=dist[:,2]
    sub["succ_dens16"]=dens16
    sub["symclean3"]=(dist>3.0).all(axis=1)
    sub["lag"]=lag; sub["succ_exp"]=sub[ecol].astype(str); sub["succ_filt"]=sub[fcol].astype(str)
    sub["excluded_lag"]=False
    rows.append(sub)
K=pd.concat(rows,ignore_index=True)
cols=["lag","quad_id","det","x","y","ra","dec","kron","ab","sat","filt","pred_exp","pred_filt",
      "succ_exp","succ_filt","dt1_min","dt2_min","dt3_min","dt4_min","exptime_pred","date","pred_field",
      "pred_nneigh12","pred_nndist","succ_dist_centre","succ_dist_shiftA","succ_dist_shiftB",
      "succ_dens16","symclean3","mapsample","contam1_25","contam1_3","contam2_25","contam2_3","contam3_25","contam4_25","contam3_3"]
K[cols].to_csv(W+"targets_by_lag.csv",index=False)
print("TOTAL kept target-lag rows",len(K))
print(K.groupby(["lag","mapsample"]).size().to_string())
print("symclean fraction by lag x sample:\n",K.groupby(["lag","mapsample"])["symclean3"].mean().to_string())
print("unique lag succ det-images",K.drop_duplicates(["lag","succ_exp","succ_filt","det"]).shape[0])
miss=[k for k in set(zip(K.succ_exp.astype(str),K.succ_filt.astype(str),K.det.astype(int))) if trees.get(k) is None]
print("images with no catxy tree:",miss[:10],"n=",len(miss))
