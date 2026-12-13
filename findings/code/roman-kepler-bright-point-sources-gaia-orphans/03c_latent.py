import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Catalogue-level persistence (latent) check for pixel finalists, from
# keppmroman detections cache (read-only): for each finalist detection,
# is there a bright (mag<=18.5) detection within 2.5px at the same
# detector pixel in the preceding exposure on that detector?
# Finalists all have >=2 dates (frozen G5), so no verdict rests on a
# single date; this is the corroborating predecessor-exposure test.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_keporphanx"
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
D=pd.read_parquet("work/muse_keppmroman/detections.parquet")
print("detections",len(D),list(D.columns))
# exposure order per detector: distinct (exp,det) with median mjd
E=D.groupby(["exp","det"]).mjd.median().reset_index().sort_values(["det","mjd"])
E["prev_exp"]=E.groupby("det").exp.shift(1)
prevmap={(r.exp,r.det):r.prev_exp for r in E.itertuples()}

def unit(ra,dec):
    ra,dec=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
tree=cKDTree(unit(D.ra.values,D.dec.values))
rows=[]
for _,r in F.iterrows():
    idx=tree.query_ball_point(unit([r.ra],[r.dec])[0], 2*np.sin(np.radians(1.0/3600)/2))
    idx=[i for i in idx if i < len(D)]
    # keep within 1 arcsec properly
    sub=D.iloc[idx].copy() if idx else D.iloc[0:0]
    if len(sub):
        sep=2*np.arcsin(np.clip(np.linalg.norm(unit(sub.ra,sub.dec)-unit([r.ra],[r.dec])[0],axis=1)/2,0,1))*206264.80624709636
        sub=sub[sep<=1.0]
    hits=0; nprev=0; exps=set(); dets=set(); dates=set()
    byexp={(e,d):g for (e,d),g in D.groupby(["exp","det"])}
    for _,d in sub.iterrows():
        exps.add(d.exp); dets.add(int(d.det)); dates.add(int(d.mjd))
        pe=prevmap.get((d.exp,int(d.det)))
        if pe is None or (isinstance(pe,float) and np.isnan(pe)): continue
        nprev+=1
        g=byexp.get((pe,int(d.det)))
        if g is None: continue
        near=g[(np.abs(g.x.values-d.x)<=2.5)&(np.abs(g.y.values-d.y)<=2.5)&(g.mag.values<=18.5)]
        if len(near): hits+=1
    rows.append(dict(rid=int(r.rid),n_det_cat=int(len(sub)),n_exp=len(exps),n_detectors=len(dets),
                     n_dates_cat=len(dates),n_with_prev=nprev,prev_bright_hits=int(hits),
                     latent="PASS" if hits==0 else "SUSPECT"))
    print(rows[-1])
pd.DataFrame(rows).to_csv(f"{OUT}/latent_check.csv",index=False)
print("DONE")
