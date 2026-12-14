import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"
W=ROOT+"/work/muse_eclipticpersistencemap/"
EW=ROOT+"/work/muse_eclipticpersistence/"
os.makedirs(W,exist_ok=True)
T=pd.read_csv(EW+"targets.csv",dtype={"succ1_exp":str,"succ1_filt":str})
T=T[~T["contam1"].astype(bool)].copy()
def lab(r):
    if bool(r.sat) and 16<=float(r.ab)<18: return "primary"
    if bool(r.sat) and float(r.ab)<16: return "bright"
    if (not bool(r.sat)) and 19<=float(r.ab)<21: return "nullpop"
    return None
T["mapsample"]=T.apply(lab,axis=1)
T=T[T.mapsample.notna()].reset_index(drop=True)
print("targets by sample x mapsample:\n",T.groupby(["sample","mapsample"]).size().to_string())
print("by sample x filt (mapsamples):\n",T.groupby(["sample","mapsample","filt"]).size().to_string())
trees={}
def tree(prog,exp,filt,det):
    k=(int(prog),str(exp),str(filt),int(det))
    if k not in trees:
        f="%scatxy/%d_%s_%s_wfi%02d.npy"%(EW,int(prog),str(exp),str(filt),int(det))
        a=np.load(f).astype(float) if os.path.exists(f) else np.empty((0,2))
        trees[k]=cKDTree(a) if len(a) else None
    return trees[k]
SHIFTS=[(0,0),(37,-29),(-29,41)]
dist=np.full((len(T),3),np.nan); dens16=np.zeros(len(T))
for i,r in enumerate(T.itertuples()):
    tr=tree(r.prog,r.succ1_exp,r.succ1_filt,int(r.det))
    if tr is None: continue
    cx,cy=float(r.x),float(r.y)
    for si,(dx,dy) in enumerate(SHIFTS):
        d,_=tr.query([cx+dx,cy+dy],k=1); dist[i,si]=d
    dens16[i]=len(tr.query_ball_point([cx,cy],16.0))
T["succ_dist_centre"]=dist[:,0]; T["succ_dist_shiftA"]=dist[:,1]; T["succ_dist_shiftB"]=dist[:,2]
T["succ_dens16"]=dens16
T["symclean3"]=(dist>3.0).all(axis=1)
T["samplelabel"]=T["mapsample"]
cols=["sample","item_id","prog","det","x","y","ra","dec","kron","ab","ab_bin","sat","filt",
      "succ1_exp","succ1_filt","exptime_pred","succ_dist_centre","succ_dist_shiftA","succ_dist_shiftB",
      "succ_dens16","symclean3","samplelabel","contam1"]
T[cols].to_csv(W+"targets_all.csv",index=False)
print("TOTAL",len(T))
print(T.groupby(["sample","samplelabel"]).size().to_string())
print("symclean fraction:\n",T.groupby(["sample","samplelabel"])["symclean3"].mean().to_string())
print("unique succ det-images",T.drop_duplicates(["prog","succ1_exp","succ1_filt","det"]).shape[0])
print("unique succ det-images per sample:\n",T.groupby("sample").apply(lambda g: g.drop_duplicates(["prog","succ1_exp","succ1_filt","det"]).shape[0],include_groups=False).to_string())
miss=[k for k in set(zip(T.prog.astype(int),T.succ1_exp.astype(str),T.succ1_filt.astype(str),T.det.astype(int))) if trees.get(k) is None]
print("images with no catxy tree (treated no sources):",miss[:10],"n=",len(miss))
