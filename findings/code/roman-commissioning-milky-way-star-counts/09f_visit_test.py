import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json, sys; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io, cellwcs
from scipy.spatial import cKDTree
# For bright control sources: find their actual F158 detection visit(s) in
# the original L3-cell L4 catalogue, then stamp THAT visit's coadd.
TH=json.load(open("work/muse_starcounts/thresholds.json"))
rng=np.random.RandomState(20261212); cs=[]
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=["ra","dec","m158","sn158","pf158","r50158","fwhm158"])
    q=d[np.isfinite(d.m158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)&(d.r50158<TH["r50_max"])&(d.fwhm158<TH["fwhm_max"])&(d.m158>=20.5)&(d.m158<21.0)].reset_index(drop=True)
    q["sid"]=np.arange(len(q)); pick=rng.choice(q.sid.to_numpy(),size=min(4,len(q)),replace=False)
    s=q[q.sid.isin(pick)].copy(); s["prog"]=prog; cs.append(s); del d,q
Cb=pd.concat(cs,ignore_index=True)
meta_cache={}
def meta_for(prog):
    if prog not in meta_cache:
        fs=glob.glob(f"work/highz/cat/{prog}/meta_*.csv")
        meta_cache[prog]=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in fs],ignore_index=True) if fs else None
    return meta_cache[prog]
def locate(prog,ra,dec):
    C=cellwcs.cells(prog); decmed=float(C.dec_c.median())
    tree=cKDTree(np.c_[C.ra_c.to_numpy()*np.cos(np.radians(decmed)),C.dec_c.to_numpy()])
    cand=tree.query_ball_point([ra*np.cos(np.radians(decmed)),dec],0.25)
    out=[]
    for j in cand:
        cell=C.index[j]; x,y=cellwcs.sky2pix(prog,cell,np.array([ra]),np.array([dec]))
        x=float(np.atleast_1d(x)[0]); y=float(np.atleast_1d(y)[0])
        if 100<=x<4900 and 100<=y<4900: out.append((cell,x,y))
    return out
rows=[]
for t in Cb.itertuples():
    prog=str(t.prog); ra,dec=float(t.ra),float(t.dec)
    cands=locate(prog,ra,dec)
    if not cands: continue
    cell,x,y=cands[0]
    # find detections near position in original cell catalogue
    try: D=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet")
    except Exception as e: print("no cell cat",prog,cell,e,flush=True); continue
    print(prog,"m",round(float(t.m158),2),"cell",cell,flush=True)
    if "ra" not in D.columns: print(" cols",D.columns.tolist()[:20],flush=True); continue
    dra=(D.ra.values-ra)*np.cos(np.radians(dec))*3600; ddec=(D.dec.values-dec)*3600
    sel=np.hypot(dra,ddec)<2.0
    print(" detections within 2arcsec:",int(sel.sum()),flush=True)
    if sel.sum():
        sub=D[sel]; print(sub[["filt","visit"]].value_counts().to_string() if "visit" in sub else sub.head().to_string(),flush=True)
        visits=[v for v in sub.visit.astype(str).unique()] if "visit" in sub else []
    else: visits=[]
    m=meta_for(prog)
    for v in visits:
        mm=m[(m.cell==cell)&(m.filt.astype(str).str.lower()=="f158")&(m.visit.astype(str)==str(v))] if m is not None and "visit" in m.columns else None
        if mm is None or not len(mm): print("  visit",v,"no meta row",flush=True); continue
        key=str(mm.key.iloc[0]).replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf")
        try: arr=l3io.decode(l3io.fetch_raw(key,"data"))
        except Exception as e: print("  fetchfail",key,e,flush=True); continue
        xi,yi=int(round(x)),int(round(y)); s=arr[max(yi-30,0):yi+31,max(xi-30,0):xi+31]
        cen=float(arr[yi,xi]); peak=float(np.nanmax(s)) if np.isfinite(s).any() else np.nan
        print("  visit",v,"centre",round(cen,3),"peak61",round(peak,3),"fracnan",round(float(np.mean(~np.isfinite(s))),3),flush=True)
        rows.append(dict(prog=prog,m158=float(t.m158),cell=cell,visit=str(v),centre=cen,peak61=peak,key=key))
        del arr
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/visit_test.csv",index=False)
print("done",flush=True)
