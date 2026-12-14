import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_1007persistencemap/"
BW=ROOT+"/work/muse_1007persistence/"
os.makedirs(W,exist_ok=True)
# --- repeat audit (catalogue/headers only, read-only) ---
S=pd.read_csv(BW+"seqs.csv",dtype={"pred_exp":str,"succ1_exp":str})
print("SEQS by batch x filt:\n",S.groupby(["sample","filt"]).size().to_string())
print("A shifts arcsec min/med/max",float(S[S["sample"]=="A"].shift1_as.min()),float(S[S["sample"]=="A"].shift1_as.median()),float(S[S["sample"]=="A"].shift1_as.max()))
print("C shifts arcsec min/med/max",float(S[S["sample"]=="C"].shift1_as.min()),float(S[S["sample"]=="C"].shift1_as.median()),float(S[S["sample"]=="C"].shift1_as.max()))
print("A dt1 min/med/max",float(S[S["sample"]=="A"].dt1_min.min()),float(S[S["sample"]=="A"].dt1_min.median()),float(S[S["sample"]=="A"].dt1_min.max()))
print("C dt1 min/med/max",float(S[S["sample"]=="C"].dt1_min.min()),float(S[S["sample"]=="C"].dt1_min.median()),float(S[S["sample"]=="C"].dt1_min.max()))
T=pd.read_csv(BW+"targets.csv",dtype={"succ1_exp":str,"succ1_filt":str,"pred_exp":str,"pred_filt":str})
T=T[(~T["contam1_25"].astype(bool))].copy()
def lab_vec(df):
    ms=np.full(len(df),"",dtype=object)
    sat=df["sat"].astype(bool).to_numpy(); ab=df["ab"].to_numpy(float)
    ms[sat&(ab>=16)&(ab<18)]="primary"
    ms[sat&(ab<16)]="bright"
    ms[(~sat)&(ab>=19)&(ab<21)]="nullpop"
    return ms
T["mapsample"]=lab_vec(T)
T=T[T["mapsample"]!=""].reset_index(drop=True)
print("targets by batch x sample:\n",T.groupby(["sample","mapsample"]).size().to_string())
print("by batch x sample x filt (succ):\n",T.groupby(["sample","mapsample","succ1_filt"]).size().to_string())
trees={}
def tree(exp,filt,det):
    k=(str(exp),str(filt),int(det))
    if k not in trees:
        f="%scatxy/1007_%s_%s_wfi%02d.npy"%(BW,str(exp),str(filt),int(det))
        a=np.load(f).astype(float) if os.path.exists(f) else np.empty((0,2))
        trees[k]=cKDTree(a) if len(a) else None
    return trees[k]
SHIFTS=[(0,0),(37,-29),(-29,41)]
dist=np.full((len(T),3),np.nan); dens16=np.zeros(len(T))
for i,r in enumerate(T.itertuples()):
    tr=tree(r.succ1_exp,r.succ1_filt,int(r.det))
    if tr is None: continue
    cx,cy=float(r.x),float(r.y)
    for si,(dx,dy) in enumerate(SHIFTS):
        d,_=tr.query([cx+dx,cy+dy],k=1); dist[i,si]=d
    dens16[i]=len(tr.query_ball_point([cx,cy],16.0))
T["succ_dist_centre"]=dist[:,0]; T["succ_dist_shiftA"]=dist[:,1]; T["succ_dist_shiftB"]=dist[:,2]
T["succ_dens16"]=dens16
T["symclean3"]=(dist>3.0).all(axis=1)
T=T.rename(columns={"sample":"batch"})
cols=["batch","mapsample","quad_id","det","x","y","ra","dec","kron","ab","sat","pred_exp","pred_filt",
      "succ1_exp","succ1_filt","dt1_min","exptime_pred","pred_pointing","pred_nneigh12","pred_nndist",
      "succ_dist_centre","succ_dist_shiftA","succ_dist_shiftB","succ_dens16","symclean3"]
O=T[cols].copy()
O=O.rename(columns={"succ1_exp":"succ_exp","succ1_filt":"succ_filt"})
O.to_csv(W+"targets_all.csv",index=False)
print("TOTAL",len(O))
print(O.groupby(["batch","mapsample"]).size().to_string())
print("symclean fraction:\n",O.groupby(["batch","mapsample"])["symclean3"].mean().to_string())
print("unique succ det-images",O.drop_duplicates(["succ_exp","succ_filt","det"]).shape[0])
print("primary A per-det min/max",O[(O.batch=="A")&(O.mapsample=="primary")].groupby("det").size().min(),O[(O.batch=="A")&(O.mapsample=="primary")].groupby("det").size().max())
miss=[k for k in set(zip(O.succ_exp.astype(str),O.succ_filt.astype(str),O.det.astype(int))) if trees.get(k) is None]
print("images with no catxy tree:",len(miss),miss[:5])
with open(W+"audit.txt","w") as f:
    f.write("SEQS by batch x filt:\n"+S.groupby(["sample","filt"]).size().to_string()+"\n")
    f.write("A shifts %s C shifts %s\n"%(S[S["sample"]=="A"].shift1_as.describe().to_dict(),S[S["sample"]=="C"].shift1_as.describe().to_dict()))
    f.write(O.groupby(["batch","mapsample"]).size().to_string()+"\n")
    f.write("unique succ det-images %d\n"%O.drop_duplicates(["succ_exp","succ_filt","det"]).shape[0])
