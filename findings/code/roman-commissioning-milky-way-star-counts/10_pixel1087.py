import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json, io; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests, asdf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
# 1087 pixel spot-check (RULES v1 + A2): faintest reliable F146 bin from
# counts_1087.csv; first exposure-detector (sorted scan) holding >=3
# STAR-sample sources in that bin; one L2 _cal.asdf fetch, deleted after
# stamps are measured. If no group >=3, largest group found is used.
TH=json.load(open("work/muse_starcounts/thresholds.json")); THR=TH["thr1087"]
PB=json.load(open("work/muse_starcounts/pixel_bins.json")); lo,hi=PB["1087_bin"]
print("1087 faintest reliable bin",lo,hi,flush=True)
files=sorted(glob.glob("work/pm/kepler1087/roman/*_f146.parquet"))
cols=["ra_psf","dec_psf","x_psf","y_psf","fwhm","psf_flux","psf_flux_err","psf_flags","det"]
best=None  # (n, exp, det, df)
chosen=None
for f in files:
    exp=os.path.basename(f).replace("_f146.parquet","")
    d=pd.read_parquet(f,columns=cols)
    m=np.where(d.psf_flux.values>0,31.4-2.5*np.log10(np.where(d.psf_flux.values>0,d.psf_flux.values,np.nan)),np.nan)
    sn=np.where(d.psf_flux_err.values>0,d.psf_flux.values/np.where(d.psf_flux_err.values>0,d.psf_flux_err.values,np.nan),np.nan)
    q=np.isfinite(m)&(sn>=5)&(m>=17)&(m<=27.5)&(d.psf_flags.values==0)&(d.fwhm.values<THR)&(m>=lo)&(m<hi)&np.isfinite(d.x_psf.values)
    if q.sum()==0: continue
    sub=d[q].copy(); sub["m146"]=m[q]; sub["sn"]=sn[q]; sub["exp"]=exp
    for det,g in sub.groupby("det"):
        if best is None or len(g)>best[0]: best=(len(g),exp,int(det),g.copy())
        if len(g)>=3 and chosen is None: chosen=(len(g),exp,int(det),g.copy())
    if chosen is not None: break
    del d,sub
sel=chosen if chosen is not None else best
if sel is None:
    pd.DataFrame([dict(note="1087 pixel: no STAR source in faintest reliable bin in any exposure")]).to_csv("work/muse_starcounts/results/pixel1087_quant.csv",index=False)
    print("no sources",flush=True); raise SystemExit(0)
n,exp,det,g=sel; print("chosen",exp,"det",det,"n",n,"group>=3",chosen is not None,flush=True)
g=g.head(8)
key=f"roman/public/1087/L2/{exp}_wfi{det:02d}_f146_cal.asdf"
print("fetch",key,flush=True)
UA={"User-Agent":"sky-starcounts-research/1.0 (public-data measurement)"}
r=requests.get("https://stpubdata.s3.amazonaws.com/"+key,headers=UA,timeout=900); r.raise_for_status()
with asdf.open(io.BytesIO(r.content)) as af:
    im=np.asarray(af["roman"]["data"],dtype=float)
del r
print("image",im.shape,flush=True)
def stats(s):
    if s.size==0 or not np.isfinite(s).any(): return (np.nan,np.nan)
    cy,cx=np.array(s.shape)//2; sub=s[max(cy-3,0):cy+4,max(cx-3,0):cx+4]
    if not np.isfinite(sub).any(): return (np.nan,np.nan)
    iy,ix=np.unravel_index(np.nanargmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-3,0)-cy,ix+max(cx-3,0)-cx))
    yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; rr=np.hypot(yy-cy,xx-cx)
    ap=float(np.nansum(s[rr<=5])); bg=float(np.nanmedian(s[(rr>15)&(rr<=25)]))
    noise=float(1.4826*np.nanmedian(np.abs(s[(rr>10)&(rr<=25)]-bg)))
    apsnr=(ap-bg*np.sum(rr<=5))/(noise*np.sqrt(np.sum(rr<=5))) if noise and np.isfinite(noise) and noise>0 else np.nan
    return off,apsnr
rows=[]; panels=[]
for r0 in g.itertuples():
    xi,yi=int(round(r0.x_psf)),int(round(r0.y_psf)); H=61
    s=im[max(yi-H//2,0):yi+H//2+1, max(xi-H//2,0):xi+H//2+1]
    off,apsnr=stats(s)
    verdict="PASS" if (np.isfinite(off) and off<=3 and np.isfinite(apsnr) and apsnr>=5) else "FAIL-ARTEFACT"
    if not np.isfinite(apsnr): verdict="AMBIGUOUS"
    rows.append(dict(prog="1087",exp=exp,det=det,ra=r0.ra_psf,dec=r0.dec_psf,m146=r0.m146,sn=r0.sn,x=r0.x_psf,y=r0.y_psf,
                     peak_offset_px=round(float(off),2) if np.isfinite(off) else np.nan,aperture_snr_r5=round(float(apsnr),2) if np.isfinite(apsnr) else np.nan,verdict_quant=verdict,l2key=key,group_ge3=bool(chosen is not None)))
    panels.append((f"1087 m{r0.m146:.2f}",s))
del im
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/pixel1087_quant.csv",index=False)
print(pd.DataFrame(rows).to_string(index=False),flush=True)
ncol=4; nrow=int(np.ceil(len(panels)/ncol)) or 1
fig,axes=plt.subplots(nrow,ncol,figsize=(2.2*ncol,2.2*nrow)); axes=np.atleast_1d(axes).ravel()
for ax,(lab,s) in zip(axes,panels):
    v=np.nanpercentile(s,[1,99.5]); ax.imshow(s,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
    ax.plot([s.shape[1]/2],[s.shape[0]/2],"r+",ms=9); ax.set_title(lab,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(panels):]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_starcounts/figs/pixel1087_montage.png",dpi=100); plt.close(fig)
print("1087 montage panels",len(panels),flush=True)
