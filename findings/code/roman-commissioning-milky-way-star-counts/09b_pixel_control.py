import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json, sys; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io, cellwcs
from scipy.spatial import cKDTree
# Positive control for the pixel recipe (diagnostic after faint-bin
# failures were seen; disclosed in HANDOFF/entry): bright STAR sample
# sources (m158 20.5-21.0, 4 per F158 field, same RandomState draw
# scheme) through the identical stamp/quant path as 09_pixel.py.
TH=json.load(open("work/muse_starcounts/thresholds.json"))
rng=np.random.RandomState(20261212); samples=[]
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=["ra","dec","m158","sn158","pf158","r50158","fwhm158"])
    q=d[np.isfinite(d.m158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)&(d.r50158<TH["r50_max"])&(d.fwhm158<TH["fwhm_max"])&(d.m158>=20.5)&(d.m158<21.0)].reset_index(drop=True)
    q["sid"]=np.arange(len(q)); pick=rng.choice(q.sid.to_numpy(),size=min(4,len(q)),replace=False)
    s=q[q.sid.isin(pick)].copy(); s["prog"]=prog; samples.append(s); print(prog,"pool",len(q),"picked",len(s),flush=True); del d,q
S=pd.concat(samples,ignore_index=True)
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
    if m is None or "cell" not in m.columns: return None,None
    mm=m[(m.cell==cell)&(m.filt.astype(str).str.lower()=="f158")]
    if not len(mm): return None,None
    row=mm.loc[mm.exptime.idxmax()] if "exptime" in mm.columns else mm.iloc[0]
    return str(row.key).replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf"), str(row.visit)
def stats(s):
    if s.size==0 or not np.isfinite(s).any(): return (np.nan,np.nan)
    cy,cx=np.array(s.shape)//2; sub=s[max(cy-3,0):cy+4,max(cx-3,0):cx+4]
    if not np.isfinite(sub).any(): return (np.nan,np.nan)
    iy,ix=np.unravel_index(np.nanargmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-3,0)-cy,ix+max(cx-3,0)-cx))
    yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; rr=np.hypot(yy-cy,xx-cx)
    ap=float(np.nansum(s[rr<=5])); bg=float(np.nanmedian(s[(rr>15)&(rr<=25)])) if s.size>800 else 0.0
    noise=float(1.4826*np.nanmedian(np.abs(s[(rr>10)&(rr<=25)]-bg))) if s.size>800 else np.nan
    apsnr=(ap-bg*np.sum(rr<=5))/(noise*np.sqrt(np.sum(rr<=5))) if noise and np.isfinite(noise) and noise>0 else np.nan
    return off,apsnr
rows=[]
S["cell"]=""; S["x"]=np.nan; S["y"]=np.nan
for r in S.itertuples():
    cell,x,y=locate(str(r.prog),r.ra,r.dec); S.loc[r.Index,"cell"]=cell or ""; S.loc[r.Index,"x"]=x; S.loc[r.Index,"y"]=y
S["key"]=""
for i,r in S.iterrows():
    if isinstance(r.cell,str) and r.cell:
        k,v=l3key_for(str(r.prog),r.cell); S.loc[i,"key"]=k or ""
for (prog,cell,key),g in S.groupby(["prog","cell","key"],sort=False):
    arr=None
    if isinstance(key,str) and key:
        try: arr=l3io.decode(l3io.fetch_raw(key,"data")); print("fetched",prog,cell,flush=True)
        except Exception as e: print("FETCH FAIL",prog,cell,e,flush=True)
    for i,r in g.iterrows():
        if arr is None: rows.append(dict(prog=str(r.prog),m158=r.m158,verdict_quant="RENDER_FAIL")); continue
        xi,yi=int(round(r.x)),int(round(r.y)); s=arr[max(yi-30,0):yi+31, max(xi-30,0):xi+31]
        off,apsnr=stats(s)
        verdict="PASS" if (np.isfinite(off) and off<=3 and np.isfinite(apsnr) and apsnr>=5) else "FAIL-ARTEFACT"
        if not np.isfinite(apsnr): verdict="AMBIGUOUS"
        rows.append(dict(prog=str(r.prog),m158=r.m158,sn158=r.sn158,peak_offset_px=off,aperture_snr_r5=apsnr,verdict_quant=verdict))
    del arr
R=pd.DataFrame(rows); R.to_csv("work/muse_starcounts/results/pixel_control_bright.csv",index=False)
print(R.to_string(index=False),flush=True)
