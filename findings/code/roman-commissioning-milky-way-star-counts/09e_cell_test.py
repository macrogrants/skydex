import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json, sys; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io, cellwcs
from scipy.spatial import cKDTree
# For two bright control sources, try EVERY candidate cell within 0.25 deg
# (locate() in 09_pixel takes the first with x,y in range): fetch each
# cell's deepest-visit F158 coadd and report centre value + peak in 61x61.
TH=json.load(open("work/muse_starcounts/thresholds.json"))
rng=np.random.RandomState(20261212); cs=[]
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=["ra","dec","m158","sn158","pf158","r50158","fwhm158"])
    q=d[np.isfinite(d.m158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)&(d.r50158<TH["r50_max"])&(d.fwhm158<TH["fwhm_max"])&(d.m158>=20.5)&(d.m158<21.0)].reset_index(drop=True)
    q["sid"]=np.arange(len(q)); pick=rng.choice(q.sid.to_numpy(),size=min(4,len(q)),replace=False)
    s=q[q.sid.isin(pick)].copy(); s["prog"]=prog; cs.append(s); del d,q
Cb=pd.concat(cs,ignore_index=True)
# test sources: 1049 m20.82 (cell x28y44 in earlier logs) and 1084 m20.92
targets=[]
for prog,mlo,mhi in [("1049",20.80,20.84),("1084",20.90,20.94)]:
    s=Cb[(Cb.prog==prog)&(Cb.m158>=mlo)&(Cb.m158<mhi)]
    if len(s): targets.append(s.iloc[0])
print("targets",[(t.prog,round(float(t.m158),3)) for t in targets],flush=True)
meta_cache={}
def l3keys_for(prog,cell):
    if prog not in meta_cache:
        fs=glob.glob(f"work/highz/cat/{prog}/meta_*.csv")
        meta_cache[prog]=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in fs],ignore_index=True) if fs else None
    m=meta_cache[prog]
    if m is None or "cell" not in m.columns: return []
    mm=m[(m.cell==cell)&(m.filt.astype(str).str.lower()=="f158")].sort_values("exptime",ascending=False) if "exptime" in m.columns else m[(m.cell==cell)]
    return [str(k).replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf") for k in mm.key.values[:3]]
rows=[]
for t in targets:
    prog=str(t.prog); ra,dec=float(t.ra),float(t.dec)
    C=cellwcs.cells(prog); decmed=float(C.dec_c.median())
    tree=cKDTree(np.c_[C.ra_c.to_numpy()*np.cos(np.radians(decmed)),C.dec_c.to_numpy()])
    cand=tree.query_ball_point([ra*np.cos(np.radians(decmed)),dec],0.25)
    print(prog,"m",round(float(t.m158),2),"candidates",len(cand),flush=True)
    for j in cand:
        cell=C.index[j]; x,y=cellwcs.sky2pix(prog,cell,np.array([ra]),np.array([dec]))
        x=float(np.atleast_1d(x)[0]); y=float(np.atleast_1d(y)[0])
        if not(100<=x<4900 and 100<=y<4900): continue
        for key in l3keys_for(prog,cell):
            try: arr=l3io.decode(l3io.fetch_raw(key,"data"))
            except Exception as e: print(" fetchfail",cell,e,flush=True); continue
            xi,yi=int(round(x)),int(round(y)); s=arr[max(yi-30,0):yi+31,max(xi-30,0):xi+31]
            cen=float(arr[yi,xi]) if 0<=yi<arr.shape[0] and 0<=xi<arr.shape[1] else np.nan
            peak=float(np.nanmax(s)) if s.size and np.isfinite(s).any() else np.nan
            rows.append(dict(prog=prog,m158=float(t.m158),cell=cell,x=x,y=y,key=key,centre=cen,peak61=peak,frac_nan61=float(np.mean(~np.isfinite(s))) if s.size else np.nan))
            print(" ",cell,"x,y",round(x),round(y),"centre",cen,"peak61",round(peak,2) if np.isfinite(peak) else peak,flush=True)
            del arr
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/cell_test.csv",index=False)
print("done",flush=True)
