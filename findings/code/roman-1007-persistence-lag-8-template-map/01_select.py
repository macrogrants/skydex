import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_lag8maps1007/"; BW=ROOT+"/work/muse_1007persistence/"
os.makedirs(W+"catxy",exist_ok=True); os.makedirs(W,exist_ok=True)
_sess=requests.Session(); _sess.headers.update({"User-Agent":"python-requests"})
def gate():
    while float(open("/proc/loadavg").read().split()[0])>=40:
        print("GATE WAIT",flush=True); time.sleep(15)
def loadcat(exp,filt,det):
    fn="%scatxy/1007_%s_%s_wfi%02d.npy"%(W,exp,filt,det)
    cols=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
    from catread import read_remote_parquet_columns
    key="roman/public/1007/L4/%s_wfi%02d_%s_cat.parquet"%(exp,det,filt)
    size=int(_sess.head("https://stpubdata.s3.amazonaws.com/"+key,timeout=60).headers["Content-Length"])
    out,meta,nb=read_remote_parquet_columns(key,size,cols)
    x=out["x_psf"].astype(float); y=out["y_psf"].astype(float); ok=np.isfinite(x)&np.isfinite(y)
    np.save(fn,np.c_[x[ok],y[ok]].astype("f4"))
    return out
def lab_vec(df):
    ms=np.full(len(df),"",dtype=object); sat=df["sat"].astype(bool).to_numpy(); ab=df["ab"].to_numpy(float)
    ms[sat&(ab>=16)&(ab<18)]="primary"; ms[sat&(ab<16)]="bright"; ms[(~sat)&(ab>=19)&(ab<21)]="nullpop"; return ms
def nearest_flags(px,py,kron,cat,rad):
    x=cat["x_psf"].astype(float); y=cat["y_psf"].astype(float); ok=np.isfinite(x)&np.isfinite(y)
    flag=np.zeros(len(px),bool)
    if ok.sum():
        tree=cKDTree(np.c_[x[ok],y[ok]]); d,j=tree.query(np.c_[px,py],distance_upper_bound=rad); hit=np.isfinite(d)
        if hit.any():
            idx=np.where(ok)[0][j[hit]]; ap04=cat["aper04_flux"][idx].astype(float); er=cat["aper04_flux_err"][idx].astype(float)
            bad=(ap04>0.005*kron[hit])&(ap04>10*np.maximum(er,0)); ii=np.nonzero(hit)[0]; flag[ii[bad]]=True
    return flag
PA=pd.read_csv(W+"pair_audit.csv",dtype=str)
T=pd.read_csv(BW+"targets.csv",dtype={"succ1_exp":str,"succ1_filt":str,"pred_exp":str,"pred_filt":str,"succ2_exp":str,"succ3_exp":str,"succ4_exp":str,"succ4_filt":str})
T["mapsample"]=lab_vec(T); T=T[T["mapsample"]!=""].reset_index(drop=True)
# Successors per quad from the lag-8 pair audit (pred+1..pred+8, exposures order)
cmap8={(r.quad_id,8):(r.succ_exp,r.succ_filt,float(r.dt_min)) for r in PA.itertuples()}
csucc={}
for r in PA.itertuples():
    csucc[r.quad_id]={1:(r.succ1_exp,r.succ1_filt),2:(r.succ2_exp,r.succ2_filt),3:(r.succ3_exp,r.succ3_filt),4:(r.succ4_exp,r.succ4_filt),5:(r.succ5_exp,r.succ5_filt),6:(r.succ6_exp,r.succ6_filt),7:(r.succ7_exp,r.succ7_filt),8:(r.succ_exp,r.succ_filt)}
# Sample C intervening lags 1-4 at 3 px, computed from L4 (cat only); lag 5 enters as an intervening lag computed for all rows below.
for lag in (1,2,3,4):
    T["contam%d_3_c"%lag]=False
Cmask=(T["sample"]=="C")
print("C mapsample rows",int(Cmask.sum()),flush=True)
keys=sorted(set((str(T.loc[i,"quad_id"]),int(T.loc[i,"det"])) for i in T.index[Cmask]))
for quad,det in keys:
    idx=T.index[Cmask&(T.quad_id==quad)&(T.det==det)].to_numpy()
    if len(idx)==0: continue
    px=T.loc[idx,"x"].to_numpy(float); py=T.loc[idx,"y"].to_numpy(float); pk=T.loc[idx,"kron"].to_numpy(float)
    for lag in (1,2,3,4):
        exp,filt=csucc[quad][lag]; gate()
        cat=loadcat(exp,filt,int(det))
        T.loc[idx,"contam%d_3_c"%lag]=nearest_flags(px,py,pk,cat,3.0)
    print("C contam",quad,det,"n",len(idx),"c1_3",int(T.loc[idx,"contam1_3_c"].sum()),"c2_3",int(T.loc[idx,"contam2_3_c"].sum()),"c3_3",int(T.loc[idx,"contam3_3_c"].sum()),"c4_3",int(T.loc[idx,"contam4_3_c"].sum()),flush=True)
# A contam1_3..contam4_3 are published targets.csv columns; C use _c
T["c1_3"]=np.where(Cmask,T["contam1_3_c"],T["contam1_3"].astype(bool))
T["c2_3"]=np.where(Cmask,T["contam2_3_c"],T["contam2_3"].astype(bool))
T["c3_3"]=np.where(Cmask,T["contam3_3_c"],T["contam3_3"].astype(bool))
T["c4_3"]=np.where(Cmask,T["contam4_3_c"],T["contam4_3"].astype(bool))
# Lag-5, lag-6 and lag-7 intervening (3 px headline here, 2.5 px diagnostic) and lag-8 successor contamination (2.5 px headline, 3 px diagnostic) computed for ALL (A and C) from L4, cat only
for _lg in (5,6,7,8):
    T["contam%d_25"%_lg]=False; T["contam%d_3"%_lg]=False
keys56=sorted(set((str(T.loc[i,"quad_id"]),int(T.loc[i,"det"])) for i in T.index))
for quad,det in keys56:
    idx=T.index[(T.quad_id==quad)&(T.det==det)].to_numpy()
    if len(idx)==0: continue
    px=T.loc[idx,"x"].to_numpy(float); py=T.loc[idx,"y"].to_numpy(float); pk=T.loc[idx,"kron"].to_numpy(float)
    for _lg in (5,6,7,8):
        exp,filt=csucc[quad][_lg]; gate()
        cat=loadcat(exp,filt,int(det))
        T.loc[idx,"contam%d_25"%_lg]=nearest_flags(px,py,pk,cat,2.5)
        T.loc[idx,"contam%d_3"%_lg]=nearest_flags(px,py,pk,cat,3.0)
    print("lag5/6/7/8 contam",quad,det,"n",len(idx),"c5_3",int(T.loc[idx,"contam5_3"].sum()),"c6_3",int(T.loc[idx,"contam6_3"].sum()),"c7_3",int(T.loc[idx,"contam7_3"].sum()),"c8_25",int(T.loc[idx,"contam8_25"].sum()),"c8_3",int(T.loc[idx,"contam8_3"].sum()),flush=True)
T["c5_3"]=T["contam5_3"].astype(bool); T["c6_3"]=T["contam6_3"].astype(bool); T["c7_3"]=T["contam7_3"].astype(bool)
# base pool: lag-1 maps pool (contam1_25 False)
base=T[~T["contam1_25"].astype(bool)].copy()
print("base pool",len(base)); print(base.groupby(["sample","mapsample"]).size().to_string())
out=[]; excl=[]
lag=8
bad=base["c1_3"].astype(bool)|base["c2_3"].astype(bool)|base["c3_3"].astype(bool)|base["c4_3"].astype(bool)|base["c5_3"].astype(bool)|base["c6_3"].astype(bool)|base["c7_3"].astype(bool)|base["contam8_25"].astype(bool)
excl.append("lag8 excluded %d of %d (A %d, C %d); C newlycomputed contam flags among C base rows: lag1_3 %d lag2_3 %d lag3_3 %d lag4_3 %d; published A flags among A base rows: lag1_3 %d lag2_3 %d lag3_3 %d lag4_3 %d; lag5 intervening flags computed for all base rows: lag5_3 A %d C %d, lag5_25 A %d C %d; lag6 intervening flags computed for all base rows: lag6_3 A %d C %d, lag6_25 A %d C %d; lag7 intervening flags computed for all base rows: lag7_3 A %d C %d, lag7_25 A %d C %d; lag8 successor flags computed for all base rows: lag8_25 A %d C %d, lag8_3 A %d C %d"%(
    int(bad.sum()),len(base),int(bad[base["sample"]=="A"].sum()),int(bad[base["sample"]=="C"].sum()),
    int(base.loc[base["sample"]=="C","contam1_3_c"].sum()),int(base.loc[base["sample"]=="C","contam2_3_c"].sum()),
    int(base.loc[base["sample"]=="C","contam3_3_c"].sum()),int(base.loc[base["sample"]=="C","contam4_3_c"].sum()),
    int(base.loc[base["sample"]=="A","contam1_3"].sum()),int(base.loc[base["sample"]=="A","contam2_3"].sum()),
    int(base.loc[base["sample"]=="A","contam3_3"].sum()),int(base.loc[base["sample"]=="A","contam4_3"].sum()),
    int(base.loc[base["sample"]=="A","contam5_3"].sum()),int(base.loc[base["sample"]=="C","contam5_3"].sum()),
    int(base.loc[base["sample"]=="A","contam5_25"].sum()),int(base.loc[base["sample"]=="C","contam5_25"].sum()),
    int(base.loc[base["sample"]=="A","contam6_3"].sum()),int(base.loc[base["sample"]=="C","contam6_3"].sum()),
    int(base.loc[base["sample"]=="A","contam6_25"].sum()),int(base.loc[base["sample"]=="C","contam6_25"].sum()),
    int(base.loc[base["sample"]=="A","contam7_3"].sum()),int(base.loc[base["sample"]=="C","contam7_3"].sum()),
    int(base.loc[base["sample"]=="A","contam7_25"].sum()),int(base.loc[base["sample"]=="C","contam7_25"].sum()),
    int(base.loc[base["sample"]=="A","contam8_25"].sum()),int(base.loc[base["sample"]=="C","contam8_25"].sum()),
    int(base.loc[base["sample"]=="A","contam8_3"].sum()),int(base.loc[base["sample"]=="C","contam8_3"].sum())))
keep=base[~bad].copy(); keep["lag"]=lag
keep["succ_exp"]=keep["quad_id"].map(lambda q:cmap8.get((q,8),("","",float("nan")))[0]).astype(str)
keep["succ_filt"]=keep["quad_id"].map(lambda q:cmap8.get((q,8),("","",float("nan")))[1]).astype(str)
keep["dt_min"]=keep["quad_id"].map(lambda q:cmap8.get((q,8),("","",float("nan")))[2]).astype(float)
out.append(keep)
O=pd.concat(out,ignore_index=True)
O=O.rename(columns={"sample":"batch"})
# lag-8 successor catalogues (positions) for crowding, catalogue only (cached by contam8 step where present)
_lag6keys=sorted(set((str(r.succ_exp),str(r.succ_filt),int(r.det)) for r in O.itertuples()))
print("lag8 succ catalogue images to cache",len(_lag6keys),flush=True)
for _exp,_filt,_det in _lag6keys:
    _fn="%scatxy/1007_%s_%s_wfi%02d.npy"%(W,_exp,_filt,_det)
    _bw="%scatxy/1007_%s_%s_wfi%02d.npy"%(BW,_exp,_filt,_det)
    if os.path.exists(_fn) or os.path.exists(_bw): continue
    gate(); loadcat(_exp,_filt,_det)
trees={}
def tree(exp,filt,det):
    k=(str(exp),str(filt),int(det))
    if k not in trees:
        a=None
        for pre in (W+"catxy/",BW+"catxy/"):
            fn="%s1007_%s_%s_wfi%02d.npy"%(pre,exp,filt,det)
            if os.path.exists(fn): a=np.load(fn).astype(float); break
        if a is None: a=np.empty((0,2))
        trees[k]=cKDTree(a) if len(a) else None
    return trees[k]
SHIFTS=[(0,0),(37,-29),(-29,41)]
dist=np.full((len(O),3),np.nan); dens16=np.zeros(len(O))
for i,r in enumerate(O.itertuples()):
    tr=tree(r.succ_exp,r.succ_filt,int(r.det))
    if tr is None: continue
    cx,cy=float(r.x),float(r.y)
    for si,(dx,dy) in enumerate(SHIFTS):
        d,_=tr.query([cx+dx,cy+dy],k=1); dist[i,si]=d
    dens16[i]=len(tr.query_ball_point([cx,cy],16.0))
O["succ_dist_centre"]=dist[:,0]; O["succ_dist_shiftA"]=dist[:,1]; O["succ_dist_shiftB"]=dist[:,2]
O["succ_dens16"]=dens16; O["symclean3"]=(dist>3.0).all(axis=1)
cols=["lag","batch","mapsample","quad_id","det","x","y","ra","dec","kron","ab","sat","pred_exp","pred_filt","succ_exp","succ_filt","dt_min","exptime_pred","pred_pointing","pred_nneigh12","pred_nndist","succ_dist_centre","succ_dist_shiftA","succ_dist_shiftB","succ_dens16","symclean3"]
O[cols].to_csv(W+"targets_all.csv",index=False)
print("TOTAL rows-lags",len(O)); print(O.groupby(["lag","batch","mapsample"]).size().to_string())
print("unique succ det-images",O.drop_duplicates(["lag","succ_exp","succ_filt","det"]).shape[0])
miss=[k for k,v in trees.items() if v is None]; print("images no tree",len(miss),miss[:5])
with open(W+"audit.txt","w") as f:
    f.write(open(W+"pair_audit.txt").read()+"\n")
    for e in excl: f.write(e+"\n")
    f.write(O.groupby(["lag","batch","mapsample"]).size().to_string()+"\n")
    f.write("unique succ det-images (per lag) %d\n"%O.drop_duplicates(["lag","succ_exp","succ_filt","det"]).shape[0])
    f.write("symclean fraction:\n"+O.groupby(["lag","batch","mapsample"])["symclean3"].mean().to_string()+"\n")
print("\n".join(excl))
