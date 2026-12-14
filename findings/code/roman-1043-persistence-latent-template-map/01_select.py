import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"
W=ROOT+"/work/muse_1043persistencemap/"
PW=ROOT+"/work/muse_1043persistence/"
os.makedirs(W,exist_ok=True)
T=pd.read_csv(PW+"targets.csv",dtype={"pred_exp":str,"succ1_exp":str,"pred_filt":str,"succ1_filt":str,"pair_id":str})
print("all PR1412 targets",len(T))
T["disp_px"]=pd.to_numeric(T["disp_px"],errors="coerce")
c=T[(T["contam1"]==False)&(T["disp_px"]>=20)].copy()
print("clean (contam1 False, disp>=20 finite):",len(c))
def lab(r):
    ab=float(r.ab)
    if bool(r.sat) and ab<16: return "primary"
    if bool(r.sat) and 16<=ab<18: return "sat1618"
    if (not bool(r.sat)) and 19<=ab<21: return "nullpop"
    return None
c["mapsample"]=c.apply(lab,axis=1)
c=c[c.mapsample.notna()].copy()
c["absub_lt15"]=(c["ab"].astype(float)<15)
print("by samp x sample:\n",c.groupby(["samp","mapsample"]).size().to_string())
print("by samp x sample x pair:\n",c.groupby(["samp","mapsample","pair_id"]).size().to_string())
# successor-catalogue covariates from PR1412 catxy cache (read-only)
trees={}
def tree(exp,filt,det):
    k=(str(exp),str(filt),int(det))
    if k not in trees:
        f="%scatxy/%s_%s_wfi%02d.npy"%(PW,str(exp),str(filt),int(det))
        a=np.load(f).astype(float) if os.path.exists(f) else np.empty((0,2))
        trees[k]=cKDTree(a) if len(a) else None
    return trees[k]
SHIFTS=[(0,0),(37,-29),(-29,41)]
dist=np.full((len(c),3),np.nan)
for i,r in enumerate(c.itertuples()):
    tr=tree(r.succ1_exp,r.succ1_filt,int(r.det))
    if tr is None: continue
    cx,cy=float(r.x),float(r.y)
    for si,(dx,dy) in enumerate(SHIFTS):
        d,_=tr.query([cx+dx,cy+dy],k=1); dist[i,si]=d
c["succ_dist_centre"]=dist[:,0]; c["succ_dist_shiftA"]=dist[:,1]; c["succ_dist_shiftB"]=dist[:,2]
c["symclean3"]=(dist>3.0).all(axis=1)
cols=["samp","pair_id","epoch_block","det","pred_exp","pred_filt","succ1_exp","succ1_filt",
      "x","y","ra","dec","psf_flux","ab","absub_lt15","sat","image_flags","disp_px","dt1_min",
      "succ_dist_centre","succ_dist_shiftA","succ_dist_shiftB","symclean3","mapsample"]
O=c[cols].copy()
O=O.rename(columns={"psf_flux":"normflux","samp":"tilesamp"})
O.to_csv(W+"targets_all.csv",index=False)
print("TOTAL",len(O))
print(O.groupby(["tilesamp","mapsample"]).size().to_string())
print("symclean fraction:\n",O.groupby(["tilesamp","mapsample"])["symclean3"].mean().to_string())
print("unique succ det-images",O.drop_duplicates(["succ1_exp","succ1_filt","det"]).shape[0])
print("unique succ det-images by tilesamp:\n",O.groupby("tilesamp").apply(lambda g: g.drop_duplicates(["succ1_exp","succ1_filt","det"]).shape[0]).to_string())
miss=[k for k in set(zip(O.succ1_exp.astype(str),O.succ1_filt.astype(str),O.det.astype(int))) if trees.get(k) is None]
print("images with no catxy tree:",miss[:10],"n=",len(miss))
print("primary A per det min/max", O[(O.tilesamp=="A")&(O.mapsample=="primary")].groupby("det").size().min(), O[(O.tilesamp=="A")&(O.mapsample=="primary")].groupby("det").size().max())
