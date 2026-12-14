import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Predecessor-exposure latent test (RULES, frozen): for each finalist
# detection, previous F146 exposure on same detector; bright (mag<=18.5)
# source within 2.5px of same pixel -> SUSPECT. Detections from parent cache.
import numpy as np, pandas as pd
OUT="work/muse_1007orphan"
SRC=None
for cand in ("work/muse_1007pmroman/det_1007.parquet", f"{OUT}/det_1007.parquet"):
    if os.path.exists(cand): SRC=cand; break
if SRC is None: raise SystemExit("no det cache")
D=pd.read_parquet(SRC); print("dets",len(D),"src",SRC,flush=True)
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
E=D.groupby(["exp","det"]).mjd.median().reset_index().sort_values(["det","mjd"])
E["prev_exp"]=E.groupby("det").exp.shift(1)
prevmap={(r.exp,int(r.det)):r.prev_exp for r in E.itertuples()}
byexp={(e,int(d)):g for (e,d),g in D.groupby(["exp","det"])}
from scipy.spatial import cKDTree
def unit(ra,dec):
    ra,dec=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
tree=cKDTree(unit(D.ra.values,D.dec.values)); uarr=unit(D.ra.values,D.dec.values)
rows=[]
for _,r in F.iterrows():
    q=unit([r.ra],[r.dec])[0]
    idx=tree.query_ball_point(q,2*np.sin(np.radians(1.0/3600)/2))
    sub=D.iloc[idx].copy() if idx else D.iloc[0:0]
    if len(sub):
        sep=2*np.arcsin(np.clip(np.linalg.norm(uarr[idx]-q,axis=1)/2,0,1))*206264.80624709636
        sub=sub[sep<=1.0]
    hits=0; nprev=0; exps=set(); dets=set()
    for _,d in sub.iterrows():
        exps.add(d.exp); dets.add(int(d.det))
        pe=prevmap.get((d.exp,int(d.det)))
        if pe is None or (isinstance(pe,float) and np.isnan(pe)): continue
        nprev+=1
        g=byexp.get((pe,int(d.det)))
        if g is None: continue
        # exclude the finalist's own detection in the predecessor exposure
        # (same sky source within 1arcsec; see RULES Amendment A2 self-match fix)
        dra=(g.ra.values-d.ra)*np.cos(np.radians(d.dec))*3600.0; ddec=(g.dec.values-d.dec)*3600.0
        selfm=np.hypot(dra,ddec)<1.0
        near=g[(np.abs(g.x.values-d.x)<=2.5)&(np.abs(g.y.values-d.y)<=2.5)&(g.mag.values<=18.5)&(~selfm)]
        if len(near): hits+=1
    rows.append(dict(rid=int(r.rid),n_det_cat=int(len(sub)),n_exp=len(exps),n_detectors=len(dets),
                     n_with_prev=nprev,prev_bright_hits=int(hits),latent="PASS" if hits==0 else "SUSPECT"))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/latent_check.csv",index=False)
print("DONE")
