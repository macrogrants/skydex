import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# All-filter predecessor-exposure latent test (RULES latent section: cross-filter
# predecessors checked when the sibling all-filter 1007 detection cache is
# complete). Source: muse_1007varnative points_parts (read-only), expid order
# from work/diff1007/exposure_names_1007.csv (same encoding as varnative 01).
# For each finalist F146 detection: previous exposure overall (expid-1) on the
# same detector, bright (mag<=19, any filter) within 2.5px -> hit.
import glob, numpy as np, pandas as pd
OUT="work/muse_1007orphan"
SRC=None
for cand in ("work/muse_1007pmroman/det_1007.parquet", f"{OUT}/det_1007.parquet"):
    if os.path.exists(cand): SRC=cand; break
D=pd.read_parquet(SRC)
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
en=pd.read_csv("work/diff1007/exposure_names_1007.csv")
expname=[r.visit+"_"+str(r.expnum).zfill(4) for r in en.itertuples()]
expid_of={e:i for i,e in enumerate(expname)}
print("exposures",len(expname),"dets",len(D),flush=True)
# finalist detections per rid via 1arcsec sky match (reuse latent_check logic)
from scipy.spatial import cKDTree
def unit(ra,dec):
    ra,dec=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
tree=cKDTree(unit(D.ra.values,D.dec.values)); uarr=unit(D.ra.values,D.dec.values)
tasks=[]  # (rid, prev_expid, det, x, y)
for _,r in F.iterrows():
    q=unit([r.ra],[r.dec])[0]
    idx=tree.query_ball_point(q,2*np.sin(np.radians(1.0/3600)/2))
    sub=D.iloc[idx].copy() if idx else D.iloc[0:0]
    if len(sub):
        sep=2*np.arcsin(np.clip(np.linalg.norm(uarr[idx]-q,axis=1)/2,0,1))*206264.80624709636
        sub=sub[sep<=1.0]
    for _,d in sub.iterrows():
        ei=expid_of.get(str(d.exp))
        if ei is None or ei==0: continue
        tasks.append((int(r.rid),ei-1,int(d.det),float(d.x),float(d.y),float(r.ra),float(r.dec)))
T=pd.DataFrame(tasks,columns=["rid","prev_expid","det","x","y","fra","fdec"])
print("tasks",len(T),"unique prev expdet",T.groupby(["prev_expid","det"]).ngroups,flush=True)
need=set(T.prev_expid.unique().tolist())
partfiles=sorted(glob.glob("work/muse_1007varnative/points_parts/part*.parquet"))
print("parts",len(partfiles),flush=True)
hits={(int(a),int(b)):0 for a,b in zip(T.prev_expid,T.det)}
hitdetail={}
for fn in partfiles:
    try:
        P=pd.read_parquet(fn,columns=["expid","det","x","y","mag","ra","dec"])
    except Exception as e:
        print("skip",fn,repr(e)[:100],flush=True); continue
    P=P[(P.expid.isin(need))&(P.mag<=19.0)]
    if len(P)==0: continue
    for (ei,det),g in P.groupby(["expid","det"]):
        key=(int(ei),int(det))
        if key not in hits: continue
        tt=T[(T.prev_expid==ei)&(T.det==det)]
        for _,t in tt.iterrows():
            # exclude the finalist's own predecessor detection (same sky source <1as; RULES Amendment A2)
            dra=(g.ra.values-t.fra)*np.cos(np.radians(t.fdec))*3600.0; ddec=(g.dec.values-t.fdec)*3600.0
            selfm=np.hypot(dra,ddec)<1.0
            near=g[(np.abs(g.x.values-t.x)<=2.5)&(np.abs(g.y.values-t.y)<=2.5)&(~selfm)]
            if len(near):
                hits[key]+=1
                hitdetail.setdefault(int(t.rid),0); hitdetail[int(t.rid)]+=1
    if fn==partfiles[0]: print("first part scanned",flush=True)
rows=[]
for _,r in F.iterrows():
    rid=int(r.rid)
    rows.append(dict(rid=rid,n_tasks=int((T.rid==rid).sum()),allfilter_hits=int(hitdetail.get(rid,0)),
                     latent_allfilter="PASS" if hitdetail.get(rid,0)==0 else "SUSPECT"))
pd.DataFrame(rows).to_csv(f"{OUT}/latent_allfilter.csv",index=False)
print(pd.DataFrame(rows).to_string(index=False))
print("DONE")
