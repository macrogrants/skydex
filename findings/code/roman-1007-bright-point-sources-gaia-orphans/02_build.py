import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Cluster 1007 F146 detections (RULES frozen): 1arcsec cells merged <1arcsec,
# medians, n_exp/n_visits/n_first, nn_arcsec, best + best-_0001 detections.
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_1007orphan"; os.makedirs(OUT,exist_ok=True)
SRC=None
for cand in ("work/muse_1007pmroman/det_1007.parquet", f"{OUT}/det_1007.parquet"):
    if os.path.exists(cand): SRC=cand; break
if SRC is None: raise SystemExit("no det_1007 cache found (run 01_fetch.py first)")
print("detection source:",SRC,flush=True)
P=pd.read_parquet(SRC)
print("dets",len(P),"cols",list(P.columns),"mjd %.4f..%.4f"%(P.mjd.min(),P.mjd.max()),"exps",P.exp.nunique(),flush=True)
COSD=np.cos(np.radians(46.39))
P["X"]=(P.ra.values-294.32)*COSD*3600.0; P["Y"]=(P.dec.values-46.39)*3600.0
ix=np.floor(P.X.values).astype(np.int64); iy=np.floor(P.Y.values).astype(np.int64)
P["cell"]=(ix+100000)*1000000+(iy+100000)
cs=P.groupby("cell",sort=False).agg(cx=("X","median"),cy=("Y","median"),n=("X","size")).reset_index()
pts=cs[["cx","cy"]].values
pairs=cKDTree(pts).query_pairs(1.0,output_type="ndarray")
parent=np.arange(len(pts))
def find(a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]]; a=parent[a]
    return a
for a,b in pairs:
    ra_,rb_=find(int(a)),find(int(b))
    if ra_!=rb_: parent[rb_]=ra_
roots=np.array([find(i) for i in range(len(pts))])
_,inv=np.unique(roots,return_inverse=True)
cs["cl"]=inv
cellmap=dict(zip(cs.cell.values.tolist(),cs.cl.values.tolist()))
P["cluster"]=P.cell.map(cellmap).astype(np.int32)
print("cells %d clusters %d pairs %d"%(len(cs),cs.cl.nunique(),len(pairs)),flush=True)
P["visit"]=P.exp.str.rsplit("_",n=1).str[0]
P["is_first"]=P.exp.str.endswith("_0001").astype(float)
# best (max snr) and best-first detections per cluster
bi=P.groupby("cluster").snr.idxmax()
best=P.loc[bi,["cluster","exp","det","x","y"]].rename(columns={"exp":"best_exp","det":"best_det","x":"best_x","y":"best_y"})
Pf=P[P.is_first>0]
fi=Pf.groupby("cluster").snr.idxmax() if len(Pf) else pd.Index([])
first=P.loc[fi,["cluster","exp","det","x","y"]].rename(columns={"exp":"first_exp","det":"first_det","x":"first_x","y":"first_y"}) if len(fi) else pd.DataFrame(columns=["cluster","first_exp","first_det","first_x","first_y"])
st=P.groupby("cluster",sort=False).agg(
    ra=("ra","median"),dec=("dec","median"),mag=("mag","median"),sharp_med=("sharp","median"),
    epoch_mjd=("mjd","median"),n_det=("cluster","size"),n_exp=("exp","nunique"),
    n_visits=("visit","nunique"),n_first=("is_first","sum")).reset_index()
st=st.rename(columns={"cluster":"rid"})
st=st.merge(best,left_on="rid",right_on="cluster",how="left").drop(columns=["cluster"])
st=st.merge(first,left_on="rid",right_on="cluster",how="left").drop(columns=["cluster"])
# nn_arcsec among clusters with n_det>=3
sub=st[st.n_det>=3].reset_index(drop=True)
xy=np.column_stack([(sub.ra.values-294.32)*COSD*3600.0,(sub.dec.values-46.39)*3600.0])
d,_=cKDTree(xy).query(xy,k=2,workers=1)
sub["nn_arcsec"]=d[:,1]
sub.to_parquet(f"{OUT}/sample_1007.parquet",index=False)
st.to_parquet(f"{OUT}/clusters_all.parquet",index=False)
info=dict(source=SRC,det_rows=int(len(P)),mjd_min=float(P.mjd.min()),mjd_max=float(P.mjd.max()),
          span_d=float(P.mjd.max()-P.mjd.min()),cells=int(len(cs)),clusters=int(len(st)),
          n_det_ge3=int((st.n_det>=3).sum()),
          bright_le20_n3=int(((st.mag<=20)&(st.n_det>=3)).sum()),
          faint_20_21p5_n3=int(((st.mag>20)&(st.mag<=21.5)&(st.n_det>=3)).sum()),
          epoch_med_mjd=float(st.epoch_mjd.median()))
for a,b in [(0,17),(17,18),(18,19),(19,19.5),(19.5,20),(20,21.5)]:
    m=(st.n_det>=3)
    info[f"n3_mag_{a}-{b}"]=int((m&(st.mag>a)&(st.mag<=b)).sum()) if a>0 else int((m&(st.mag<=b)).sum())
json.dump(info,open(f"{OUT}/build_log.json","w"),indent=2)
print(json.dumps(info,indent=2))
