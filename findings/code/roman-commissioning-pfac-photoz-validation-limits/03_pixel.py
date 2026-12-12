import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_photoz/stamps",exist_ok=True)
O=pd.read_csv("work/muse_photoz/outliers_all.csv").head(20).reset_index(drop=True)
meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob("work/highz/cat/1084/meta_*.csv")],ignore_index=True)
meta["mjd"]=pd.to_datetime(meta.t_mean).map(lambda t:t.to_julian_date()-2400000.5)
def l3key(cell,t0):
    m=meta[(meta.cell==cell)&(meta.filt=="f158")]
    if not len(m): return None,None
    i=int(np.argmin(np.abs(m.mjd.values-t0))) if np.isfinite(t0) else int(np.argmax(m.exptime.values))
    row=m.iloc[i]; key=row.key.replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf")
    return key,row.visit
rows=[]; panels=[]
cache={}
for k,r in enumerate(O.itertuples()):
    key,visit=l3key(r.cell,r.t0_f158)
    print(k,r.sid,r.cell,"key",key,flush=True)
    if key is None:
        rows.append(dict(sid=r.sid,verdict="AMBIGUOUS",note="no L3 F158 meta row")); continue
    if key not in cache:
        try:
            d=l3io.fetch_raw(key,"data"); a=l3io.decode(d); cache[key]=a; print(" fetched",key,a.shape,a.dtype,flush=True)
        except Exception as e:
            print(" FETCH FAIL",e,flush=True); rows.append(dict(sid=r.sid,verdict="AMBIGUOUS",note=f"fetch failed: {e}")); continue
    a=cache[key]; x,y=int(round(r.x)),int(round(r.y)); H=61
    def stamp(arr,cy,cx):
        return arr[max(cy-H//2,0):cy+H//2+1, max(cx-H//2,0):cx+H//2+1]
    s_yx=stamp(a,y,x); s_xy=stamp(a,x,y)
    # orientation: peak closer to centre in correct orientation; choose by centre-aperture flux
    def stats(s):
        if s.size==0 or not np.isfinite(s).any(): return (np.nan,np.nan,np.nan)
        cy,cx=np.array(s.shape)//2; sub=s[max(cy-3,0):cy+4,max(cx-3,0):cx+4]
        if not np.isfinite(sub).any(): return (np.nan,np.nan,np.nan)
        iy,ix=np.unravel_index(np.nanargmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-3,0)-cy,ix+max(cx-3,0)-cx))
        yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; rr=np.hypot(yy-cy,xx-cx)
        ap=float(np.nansum(s[rr<=5])); bg=float(np.nanmedian(s[(rr>15)&(rr<=25)])) if s.size>800 else 0.0
        noise=float(1.4826*np.nanmedian(np.abs(s[(rr>10)&(rr<=25)]-bg))) if s.size>800 else np.nan
        apsnr=(ap-bg*np.sum(rr<=5))/ (noise*np.sqrt(np.sum(rr<=5))) if noise and np.isfinite(noise) and noise>0 else np.nan
        return off,ap,apsnr
    oyx=stats(s_yx); oxy=stats(s_xy)
    # correct orientation expected y=row, x=col (catalogue x_centroid col, y_centroid row)
    off,ap,apsnr=oyx; orient="yx"
    s=s_yx
    # brightest pixel in stamp and its offset
    if np.isfinite(s).any():
        iy,ix=np.unravel_index(np.nanargmax(s),s.shape); pky,pkx=np.array(s.shape)//2; poff=float(np.hypot(iy-pky,ix-pkx))
    else: poff=np.nan
    verdict="PASS-CREDIBLE" if (off<=3 and np.isfinite(apsnr) and apsnr>=5) else "FAIL-ARTEFACT"
    if not np.isfinite(ap): verdict="AMBIGUOUS"
    rows.append(dict(sid=int(r.sid),ra=r.ra,dec=r.dec,cell=r.cell,x=r.x,y=r.y,d1=r.d1,m_f158=r.m_f158,
                     l3key=key,visit=visit,peak_offset_px=round(off,2),stamp_peak_offset_px=round(poff,2),aperture_snr_r5=round(float(apsnr),2) if np.isfinite(apsnr) else np.nan,
                     orient_check_xy_offset=round(oxy[0],2) if np.isfinite(oxy[0]) else np.nan,verdict_quant=verdict))
    panels.append((r,s))
    fn=f"work/muse_photoz/stamps/stamp_{int(r.sid)}.png"
    fig,ax=plt.subplots(figsize=(3,3)); v=np.nanpercentile(s,[1,99.5]); ax.imshow(s,vmin=v[0]*0.5 if v[0]>0 else v[0],vmax=v[1],cmap="viridis",origin="lower")
    ax.plot([s.shape[1]/2],[s.shape[0]/2],"r+",ms=12); ax.set_title(f"sid {int(r.sid)} d1={r.d1:.1f} m158={r.m_f158:.1f}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(fn,dpi=110); plt.close(fig)
    del cache[key]  # keep memory bounded; refetch if cell repeats (few repeats)
R=pd.DataFrame(rows); R.to_csv("work/muse_photoz/pixel_quant.csv",index=False); print(R.to_string(index=False))
# montage of all stamps viewed for visual class
n=len(panels); fig,axes=plt.subplots(4,5,figsize=(15,12)); axes=axes.ravel()
for ax,(r,s) in zip(axes,panels):
    v=np.nanpercentile(s,[1,99.5]); ax.imshow(s,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
    ax.plot([s.shape[1]/2],[s.shape[0]/2],"r+",ms=10); ax.set_title(f"{int(r.sid)} d1={r.d1:.0f}",fontsize=9); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(panels):]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_photoz/pixel_montage_top20.png",dpi=110); plt.close(fig)
print("montage saved",n)
