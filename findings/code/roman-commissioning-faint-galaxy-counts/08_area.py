import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0,"code/highz"); import cellwcs
# F158 area only, method of code/highz/14_area.py: 24x24 grid per family-L tile,
# a grid point covered if >=2 F158 catalogue sources within density radius,
# overlap-weighted by number of family-L cells containing the point.
prog=sys.argv[1]; NG=24; TILE=(4800*0.055/3600)**2
C=cellwcs.cells(prog); cells=sorted(C.index)
ctree=cKDTree(np.c_[C.ra_c*np.cos(np.radians(C.dec_c.median())),C.dec_c])
g1=100+(np.arange(NG)+0.5)*4800/NG; gx,gy=[a.ravel() for a in np.meshgrid(g1,g1)]
total_w=0.0; cov_w=0.0; nvol=0
for ic,cell in enumerate(cells):
    ra,dec=cellwcs.pix2sky(prog,cell,gx,gy); mult=np.ones(len(gx))
    c=C.loc[cell]; near=ctree.query_ball_point([c.ra_c*np.cos(np.radians(C.dec_c.median())),c.dec_c],0.12)
    for j in near:
        o=C.index[j]
        if o==cell: continue
        x,y=cellwcs.sky2pix(prog,o,ra,dec); mult+=(x>=100)&(x<4900)&(y>=100)&(y<4900)
    try: D=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet",columns=["x_centroid","y_centroid","visit","filt"])
    except Exception: continue
    D["visit"]=D.visit.astype(str); D["filt"]=D.filt.astype(str).str.lower(); D=D[(D.filt=="f158")&np.isfinite(D.x_centroid)]
    w=1.0/mult; total_w+=float(w.sum())
    cov=np.zeros(len(gx),bool)
    for visit,g in D.groupby("visit"):
        if len(g)<3: continue
        rcov=float(np.clip(np.sqrt(8*2.5e7/(np.pi*len(g))),6/0.055,20/0.055))
        cov|=cKDTree(g[["x_centroid","y_centroid"]].to_numpy("f8")).query_ball_point(np.c_[gx,gy],rcov,return_length=True)>=2
    cov_w+=float(w[cov].sum())
    if ic%100==0: print(prog,ic,len(cells),flush=True)
a1=TILE/NG**2; area=cov_w*a1
print(prog,"cells",len(cells),"f158_area_deg2",area,"tile_unweighted",len(cells)*TILE,flush=True)
pd.DataFrame([dict(prog=prog,item="f158 (08_area.py method)",area_deg2=round(float(area),4),ncells=len(cells))]).to_csv(f"work/muse_faintcounts/results/area_{prog}.csv",index=False)
