import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json, sys; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io, cellwcs
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
# Pixel spot-checks (RULES v1 + Amendment A2 bins read from pixel_bins.json,
# frozen after counts, before stamps). F158: 8 star-sample sources per bin.
# Stamps deleted after montage written (montage + quant table retained).
TH=json.load(open("work/muse_starcounts/thresholds.json"))
PB=json.load(open("work/muse_starcounts/pixel_bins.json"))
BINS={k:[tuple(x) for x in v] for k,v in PB["f158_bins"].items()}
rng=np.random.RandomState(20261212)
os.makedirs("work/muse_starcounts/figs",exist_ok=True); os.makedirs("work/muse_starcounts/stamps",exist_ok=True)
samples=[]
for prog,bins in BINS.items():
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=["ra","dec","m158","sn158","pf158","r50158","fwhm158"])
    q=d[np.isfinite(d.m158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)&(d.r50158<TH["r50_max"])&(d.fwhm158<TH["fwhm_max"])].reset_index(drop=True)
    q["sid"]=np.arange(len(q))
    for lo,hi in bins:
        b=q[(q.m158>=lo)&(q.m158<hi)]
        pick=rng.choice(b.sid.to_numpy(),size=min(8,len(b)),replace=False) if len(b) else []
        s=b[b.sid.isin(pick)].copy(); s["prog"]=prog; s["bin_lo"]=lo; s["bin_hi"]=hi
        samples.append(s); print(prog,lo,hi,"pool",len(b),"picked",len(s),flush=True)
    del d,q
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
rows=[]; panels=[]
S["cell"]=""; S["x"]=np.nan; S["y"]=np.nan
for i,r in enumerate(S.itertuples()):
    cell,x,y=locate(str(r.prog),r.ra,r.dec); S.loc[r.Index,"cell"]=cell or ""; S.loc[r.Index,"x"]=x; S.loc[r.Index,"y"]=y
S.to_csv("work/muse_starcounts/results/pixel_sample.csv",index=False)
S["key"]=""; S["visit"]=""
for i,r in S.iterrows():
    if isinstance(r.cell,str) and r.cell:
        k,v=l3key_for(str(r.prog),r.cell); S.loc[i,"key"]=k or ""; S.loc[i,"visit"]=v or ""
for (prog,cell,key),g in S.groupby(["prog","cell","key"],sort=False):
    arr=None; ferr=""
    if isinstance(key,str) and key:
        try: arr=l3io.decode(l3io.fetch_raw(key,"data")); print("fetched",prog,cell,arr.shape,flush=True)
        except Exception as e: ferr=str(e); print("FETCH FAIL",prog,cell,e,flush=True)
    for i,r in g.iterrows():
        base=dict(prog=str(r.prog),bin_lo=r.bin_lo,bin_hi=r.bin_hi,ra=r.ra,dec=r.dec,m158=r.m158,sn158=r.sn158,cell=r.cell,x=r.x,y=r.y,l3key=r.key,visit=r.visit)
        if arr is None:
            rows.append({**base,"verdict_quant":"RENDER_FAIL","note":ferr or "no cell/key"}); continue
        xi,yi=int(round(r.x)),int(round(r.y)); H=61
        s=arr[max(yi-H//2,0):yi+H//2+1, max(xi-H//2,0):xi+H//2+1]
        off,apsnr=stats(s)
        verdict="PASS" if (np.isfinite(off) and off<=3 and np.isfinite(apsnr) and apsnr>=5) else "FAIL-ARTEFACT"
        if not np.isfinite(apsnr): verdict="AMBIGUOUS"
        rows.append({**base,"peak_offset_px":round(float(off),2) if np.isfinite(off) else np.nan,"aperture_snr_r5":round(float(apsnr),2) if np.isfinite(apsnr) else np.nan,"verdict_quant":verdict,"note":""})
        panels.append((f"{r.prog} m{r.m158:.2f}",s))
    del arr
# delete individual stamp files if any were written by fetch cache in stamps dir: keep only montage
for f in glob.glob("work/muse_starcounts/stamps/stamp_*.png"): os.remove(f)
R=pd.DataFrame(rows); R.to_csv("work/muse_starcounts/results/pixel_quant.csv",index=False)
print(R.groupby(["prog","bin_lo","bin_hi","verdict_quant"]).size().to_string() if len(R) else "empty",flush=True)
n=len(panels); ncol=8; nrow=int(np.ceil(n/ncol)) if n else 1
fig,axes=plt.subplots(nrow,ncol,figsize=(2.2*ncol,2.2*nrow)); axes=np.atleast_1d(axes).ravel()
for ax,(lab,s) in zip(axes,panels):
    v=np.nanpercentile(s,[1,99.5]); ax.imshow(s,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
    ax.plot([s.shape[1]/2],[s.shape[0]/2],"r+",ms=9); ax.set_title(lab,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(panels):]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_starcounts/figs/pixel_montage.png",dpi=100); plt.close(fig)
print("montage panels",n,"rows",len(R),flush=True)
