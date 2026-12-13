import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json, sys; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io, cellwcs
from scipy.spatial import cKDTree
# Coordinate diagnostic: for bright control sources, search a 401x401
# neighbourhood around the catalogue (x,y) in the L3 coadd for the
# brightest pixel, and repeat around transposed/flipped positions.
# Purpose: establish whether stamps are mis-centred (method fault) or
# the sources are absent in the deepest-visit coadd.
TH=json.load(open("work/muse_starcounts/thresholds.json"))
rng=np.random.RandomState(20261212); cs=[]
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=["ra","dec","m158","sn158","pf158","r50158","fwhm158"])
    q=d[np.isfinite(d.m158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)&(d.r50158<TH["r50_max"])&(d.fwhm158<TH["fwhm_max"])&(d.m158>=20.5)&(d.m158<21.0)].reset_index(drop=True)
    q["sid"]=np.arange(len(q)); pick=rng.choice(q.sid.to_numpy(),size=min(4,len(q)),replace=False)
    s=q[q.sid.isin(pick)].copy(); s["prog"]=prog; cs.append(s); del d,q
Cb=pd.concat(cs,ignore_index=True)
def locate(prog,ra,dec):
    C=cellwcs.cells(prog); decmed=float(C.dec_c.median())
    tree=cKDTree(np.c_[C.ra_c.to_numpy()*np.cos(np.radians(decmed)),C.dec_c.to_numpy()])
    cand=tree.query_ball_point([ra*np.cos(np.radians(decmed)),dec],0.25)
    for j in cand:
        cell=C.index[j]; x,y=cellwcs.sky2pix(prog,cell,np.array([ra]),np.array([dec]))
        x=float(np.atleast_1d(x)[0]); y=float(np.atleast_1d(y)[0])
        if 100<=x<4900 and 100<=y<4900: return cell,x,y
    return None,np.nan,np.nan
meta_cache={}
def l3key_for(prog,cell):
    if prog not in meta_cache:
        fs=glob.glob(f"work/highz/cat/{prog}/meta_*.csv")
        meta_cache[prog]=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in fs],ignore_index=True) if fs else None
    m=meta_cache[prog]
    if m is None or "cell" not in m.columns: return None
    mm=m[(m.cell==cell)&(m.filt.astype(str).str.lower()=="f158")]
    if not len(mm): return None
    row=mm.loc[mm.exptime.idxmax()] if "exptime" in mm.columns else mm.iloc[0]
    return str(row.key).replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf")
Cb["cell"]=""; Cb["x"]=np.nan; Cb["y"]=np.nan
for r in Cb.itertuples():
    cell,x,y=locate(str(r.prog),r.ra,r.dec); Cb.loc[r.Index,"cell"]=cell or ""; Cb.loc[r.Index,"x"]=x; Cb.loc[r.Index,"y"]=y
rows=[]
for r in Cb.itertuples():
    key=l3key_for(str(r.prog),r.cell)
    try: arr=l3io.decode(l3io.fetch_raw(key,"data"))
    except Exception as e: print("fetch fail",r.prog,e,flush=True); continue
    print(r.prog,"m",round(float(r.m158),2),"cell",r.cell,"x,y",round(float(r.x),1),round(float(r.y),1),"arr",arr.shape,flush=True)
    H,W=arr.shape
    def probe(cx,cy,label):
        xi,yi=int(round(cx)),int(round(cy)); R=200
        s=arr[max(yi-R,0):min(yi+R+1,H), max(xi-R,0):min(xi+R+1,W)]
        if s.size==0 or not np.isfinite(s).any(): return dict(label=label,peak=np.nan,offx=np.nan,offy=np.nan,centre=np.nan)
        iy,ix=np.unravel_index(np.nanargmax(s),s.shape)
        return dict(label=label,peak=float(s[iy,ix]),offx=int(ix-(xi-max(xi-R,0))),offy=int(iy-(yi-max(yi-R,0))),centre=float(arr[yi,xi]) if 0<=yi<H and 0<=xi<W else np.nan)
    med=float(np.nanmedian(arr)); print("  arr median",round(med,3),"p999",round(float(np.nanpercentile(arr,99.9)),2),flush=True)
    for label,cx,cy in [("xy",r.x,r.y),("swap_yx",r.y,r.x),("flipx",W-1-r.x,r.y),("flipy",r.x,H-1-r.y),("flipboth",W-1-r.x,H-1-r.y)]:
        pr=probe(cx,cy,label); pr.update(prog=str(r.prog),m158=float(r.m158),cell=r.cell,x=float(r.x),y=float(r.y),arr_median=med)
        rows.append(pr); print("  ",pr,flush=True)
    del arr
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/coord_test.csv",index=False)
print("done",flush=True)
