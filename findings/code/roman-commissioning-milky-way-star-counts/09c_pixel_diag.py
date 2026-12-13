import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json, sys; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io, cellwcs
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
# Diagnostic recomputation of pixel quant (RULES Amendment A3, to be
# written from this output): the frozen quant recipe fails its bright
# positive control (0/12 PASS, large-negative aperture S/N). This script
# re-stamps the SAME faint sample (pixel_sample.csv) and the SAME bright
# control selection as 09b_pixel_control.py, records stamp value
# diagnostics (sentinel/masked pixels), and recomputes aperture S/N
# excluding non-finite and sentinel (< -100) pixels. No frozen count,
# threshold or bin is changed by this diagnostic.
TH=json.load(open("work/muse_starcounts/thresholds.json"))
# faint sample
S=pd.read_csv("work/muse_starcounts/results/pixel_sample.csv",dtype={"prog":str})
S["kind"]="faint"; S["m"]=S.m158
# bright control: replicate 09b selection exactly
rng=np.random.RandomState(20261212); cs=[]
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=["ra","dec","m158","sn158","pf158","r50158","fwhm158"])
    q=d[np.isfinite(d.m158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)&(d.r50158<TH["r50_max"])&(d.fwhm158<TH["fwhm_max"])&(d.m158>=20.5)&(d.m158<21.0)].reset_index(drop=True)
    q["sid"]=np.arange(len(q)); pick=rng.choice(q.sid.to_numpy(),size=min(4,len(q)),replace=False)
    s=q[q.sid.isin(pick)].copy(); s["prog"]=prog; cs.append(s); del d,q
Cb=pd.concat(cs,ignore_index=True); Cb["kind"]="bright_control"; Cb["m"]=Cb.m158; Cb["bin_lo"]=20.5; Cb["bin_hi"]=21.0
cols=["prog","ra","dec","m","kind","bin_lo","bin_hi","cell","x","y"]
Fb=S[cols].copy()
# locate bright control cells
def locate(prog,ra,dec):
    C=cellwcs.cells(prog); decmed=float(C.dec_c.median())
    tree=cKDTree(np.c_[C.ra_c.to_numpy()*np.cos(np.radians(decmed)),C.dec_c.to_numpy()])
    cand=tree.query_ball_point([ra*np.cos(np.radians(decmed)),dec],0.25)
    for j in cand:
        cell=C.index[j]; x,y=cellwcs.sky2pix(prog,cell,np.array([ra]),np.array([dec]))
        x=float(np.atleast_1d(x)[0]); y=float(np.atleast_1d(y)[0])
        if 100<=x<4900 and 100<=y<4900: return cell,x,y
    return None,np.nan,np.nan
Cb["cell"]=""; Cb["x"]=np.nan; Cb["y"]=np.nan
for r in Cb.itertuples():
    cell,x,y=locate(str(r.prog),r.ra,r.dec); Cb.loc[r.Index,"cell"]=cell or ""; Cb.loc[r.Index,"x"]=x; Cb.loc[r.Index,"y"]=y
ALL=pd.concat([Fb,Cb[cols]],ignore_index=True)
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
def stats_v2(s):
    valid=np.isfinite(s)&(s>-100)
    if valid.sum()<50 or not valid.any(): return (np.nan,np.nan,0,float(valid.mean()) if s.size else np.nan)
    cy,cx=np.array(s.shape)//2
    sub=np.where(valid[max(cy-3,0):cy+4,max(cx-3,0):cx+4],s[max(cy-3,0):cy+4,max(cx-3,0):cx+4],-np.inf)
    if not np.isfinite(sub).any() or np.all(sub==-np.inf): return (np.nan,np.nan,int(valid.sum()),float(valid.mean()))
    iy,ix=np.unravel_index(np.argmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-3,0)-cy,ix+max(cx-3,0)-cx))
    yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; rr=np.hypot(yy-cy,xx-cx)
    apmask=(rr<=5)&valid; ann=(rr>10)&(rr<=25)&valid
    ap=float(np.nansum(np.where(apmask,s,0))); bg=float(np.median(s[ann])) if ann.sum() else 0.0
    noise=float(1.4826*np.median(np.abs(s[ann]-bg))) if ann.sum() else np.nan
    apsnr=(ap-bg*apmask.sum())/(noise*np.sqrt(apmask.sum())) if noise and np.isfinite(noise) and noise>0 and apmask.sum() else np.nan
    return off,apsnr,int(valid.sum()),float(valid.mean())
ALL["key"]=[l3key_for(str(r.prog),r.cell) if isinstance(r.cell,str) and r.cell else None for r in ALL.itertuples()]
rows=[]; panels=[]
for (prog,cell,key),g in ALL.groupby(["prog","cell","key"],sort=False):
    arr=None; ferr=""
    if isinstance(key,str) and key:
        try: arr=l3io.decode(l3io.fetch_raw(key,"data")); print("fetched",prog,cell,flush=True)
        except Exception as e: ferr=str(e); print("FETCH FAIL",prog,cell,e,flush=True)
    for i,r in g.iterrows():
        base=dict(kind=r.kind,prog=str(r.prog),bin_lo=r.bin_lo,m=float(r.m),ra=r.ra,dec=r.dec,cell=r.cell,x=r.x,y=r.y)
        if arr is None:
            rows.append({**base,"verdict_v2":"RENDER_FAIL","note":ferr}); continue
        xi,yi=int(round(r.x)),int(round(r.y)); s=arr[max(yi-30,0):yi+31, max(xi-30,0):xi+31]
        off,apsnr,nvalid,fracv=stats_v2(s)
        verdict="PASS" if (np.isfinite(off) and off<=3 and np.isfinite(apsnr) and apsnr>=5) else "FAIL-ARTEFACT"
        if not np.isfinite(apsnr): verdict="AMBIGUOUS"
        finite=s[np.isfinite(s)]
        rows.append({**base,"peak_offset_px":round(float(off),2) if np.isfinite(off) else np.nan,
            "aperture_snr_r5_v2":round(float(apsnr),2) if np.isfinite(apsnr) else np.nan,"verdict_v2":verdict,
            "stamp_min":float(np.min(finite)) if finite.size else np.nan,"stamp_max":float(np.max(finite)) if finite.size else np.nan,
            "frac_lt_minus100":float(np.mean(s<-100)) if s.size else np.nan,"frac_nonfinite":float(np.mean(~np.isfinite(s))) if s.size else np.nan,
            "frac_valid_aperture":float(fracv),"n_valid":nvalid,"stamp_shape":str(s.shape)})
        if r.kind=="bright_control": panels.append((f"{r.prog} m{r.m:.2f}",s))
    del arr
R=pd.DataFrame(rows); R.to_csv("work/muse_starcounts/results/pixel_diag_v2.csv",index=False)
print(R.groupby(["kind","prog","verdict_v2"]).size().to_string(),flush=True)
print(R[["kind","prog","m","stamp_min","frac_lt_minus100","frac_nonfinite","aperture_snr_r5_v2","verdict_v2"]].to_string(index=False),flush=True)
ncol=6; nrow=int(np.ceil(len(panels)/ncol)) or 1
fig,axes=plt.subplots(nrow,ncol,figsize=(2.2*ncol,2.2*nrow)); axes=np.atleast_1d(axes).ravel()
for ax,(lab,s) in zip(axes,panels):
    ss=np.where(np.isfinite(s)&(s>-100),s,np.nan); v=np.nanpercentile(ss,[1,99.5])
    ax.imshow(ss,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower"); ax.plot([s.shape[1]/2],[s.shape[0]/2],"r+",ms=9); ax.set_title(lab,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(panels):]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_starcounts/figs/pixel_control_montage.png",dpi=100); plt.close(fig)
print("control montage panels",len(panels),flush=True)
