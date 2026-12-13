import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0,"code/muse_icl")
import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Z=pd.read_csv("work/muse_intrastars/results/zone_sources.csv").sort_values("m158")
S=pd.read_csv("work/muse_intrastars/results/cluster_summary.csv")
pool=pd.read_csv("work/muse_intrastars/results/pooled.csv")
nsig={r.control:r.nsig for r in pool.itertuples()}
cand = (nsig.get("all",0)>=3 and nsig.get("rot",0)>=2 and nsig.get("off",0)>=2)
if cand:
    pos=set(S[S.E>0].cluster_id.astype(str))
    samp=Z[Z.cluster_id.astype(str).isin(pos)].head(20).copy()
else:
    samp=Z.head(12).copy()
print("candidate",cand,"sample",len(samp),flush=True)
def world2pix(ra,dec,W):
    ra0,dec0,xr,yr,ps,a,b,c,d=W
    pc=np.array([[a,b],[c,d]]); d0=np.radians(dec0); cd=np.radians(ps)
    r=np.radians(ra); dd=np.radians(dec)
    dra=(r-np.radians(ra0)+np.pi)%(2*np.pi)-np.pi
    den=np.sin(dd)*np.sin(d0)+np.cos(dd)*np.cos(d0)*np.cos(dra)
    xi=np.cos(dd)*np.sin(dra)/den
    eta=(np.sin(dd)*np.cos(d0)-np.cos(dd)*np.sin(d0)*np.cos(dra))/den
    u=np.linalg.inv(pc)@np.array([xi/cd,eta/cd])
    return u[0]+xr,u[1]+yr
tiles={}
for prog in [1049,1061,1062,1084]:
    tiles[prog]=pd.read_csv(f"work/muse_icl/results/tiles_{prog}.csv")
def locate(prog,ra,dec):
    T=tiles[prog]; cosd=np.cos(np.radians(dec))
    dist=np.hypot((T.ra_c.values-ra)*cosd*3600,(T.dec_c.values-dec)*3600)
    for j in np.argsort(dist)[:8]:
        t=T.iloc[j]
        W=(t.ra_ref,t.dec_ref,t.x_ref,t.y_ref,t.ps,t.pc00,t.pc01,t.pc10,t.pc11)
        x,y=world2pix(ra,dec,W)
        if 150<=x<4850 and 150<=y<4850: return str(t.key),float(x),float(y),str(t.cell)
    return None,np.nan,np.nan,""
rows=[]; panels=[]
cache={}
for _,r in samp.iterrows():
    prog=int(r.prog); key,x,y,cell=locate(prog,r.ra,r.dec)
    base=dict(cluster_id=r.cluster_id,prog=prog,ra=r.ra,dec=r.dec,m158=r.m158,cell=cell,x=x,y=y,key=key)
    if key is None:
        rows.append({**base,"verdict_quant":"NO_TILE","peak_offset_px":np.nan,"aperture_snr":np.nan}); continue
    if key not in cache:
        try: cache[key]=l3io.decode(l3io.fetch_raw(key,"data"))
        except Exception as e: cache[key]=str(e)
    arr=cache[key]
    if isinstance(arr,str):
        rows.append({**base,"verdict_quant":"FETCH_FAIL","peak_offset_px":np.nan,"aperture_snr":np.nan,"note":arr[:80]}); continue
    xi,yi=int(round(x)),int(round(y)); H=201
    s=arr[max(yi-H//2,0):yi+H//2+1, max(xi-H//2,0):xi+H//2+1].astype(float)
    cy,cx=np.array(s.shape)//2
    sub=s[max(cy-15,0):cy+16,max(cx-15,0):cx+16]
    if np.isfinite(sub).any():
        iy,ix=np.unravel_index(np.nanargmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-15,0)-cy,ix+max(cx-15,0)-cx))
    else: off=np.nan
    yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; rr=np.hypot(yy-cy,xx-cx)
    bg=float(np.nanmedian(s[(rr>60)&(rr<=95)])) if s.size>800 else 0.0
    noise=float(1.4826*np.nanmedian(np.abs(s[(rr>30)&(rr<=95)]-bg))) if s.size>800 else np.nan
    ap=float(np.nansum(s[rr<=10])); n_ap=int(np.sum(rr<=10))
    apsnr=(ap-bg*n_ap)/(noise*np.sqrt(n_ap)) if noise and np.isfinite(noise) and noise>0 else np.nan
    verdict="PASS" if (np.isfinite(off) and off<=6 and np.isfinite(apsnr) and apsnr>=5) else "FAIL"
    rows.append({**base,"verdict_quant":verdict,"peak_offset_px":off,"aperture_snr":float(apsnr) if np.isfinite(apsnr) else np.nan})
    panels.append((f"{r.cluster_id} m{r.m158:.1f}",s))
R=pd.DataFrame(rows); R.to_csv("work/muse_intrastars/results/pixel_quant.csv",index=False)
print(R.to_string(),flush=True)
n=len(panels); ncol=4; nrow=int(np.ceil(n/ncol)) if n else 1
fig,axes=plt.subplots(nrow,ncol,figsize=(3*ncol,3*nrow)); axes=np.atleast_1d(axes).ravel()
for ax,(lab,s) in zip(axes,panels):
    v=np.nanpercentile(s,[1,99.5]); ax.imshow(s,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
    ax.plot([s.shape[1]/2],[s.shape[0]/2],"r+",ms=10); ax.set_title(lab,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[n:]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_intrastars/figs/pixel_montage.png",dpi=110); plt.close(fig)
print("montage",n,flush=True)
