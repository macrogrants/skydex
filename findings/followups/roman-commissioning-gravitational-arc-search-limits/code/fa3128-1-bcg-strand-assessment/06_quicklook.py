import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
RA0,DEC0=52.7352,-52.4706
RES="work/muse_bcglens/results"
def sky_off(ra,dec): return (ra-RA0)*np.cos(np.radians(DEC0))*3600,(dec-DEC0)*3600
for filt in ["f158","f062"]:
    files=[f"work/muse_bcglens/stamps/stamp_{filt}.npz"]+[f"work/muse_bcglens/stamps/stamp_{filt}_{c}.npz" for c in ["054m53x62y39","054m53x62y40","054m53x63y39"]]
    # grid rel RA0, pix 0.055, +-40as
    n=int(80/0.055)+1; grid=np.full((n,n),np.nan); 
    for fn in files:
        z=np.load(fn); st=z["stamp"]; J=z["J"]; x0=int(z["x0"]); y0=int(z["y0"]); cx=float(z["cx_pix"]); cy=float(z["cy_pix"])
        ny,nx=st.shape; yy,xx=np.mgrid[0:ny,0:nx]
        E=J[0,0]*(xx+x0-cx)+J[0,1]*(yy+y0-cy); N=J[1,0]*(xx+x0-cx)+J[1,1]*(yy+y0-cy)
        ix=np.rint((E+40)/0.055).astype(int); iy=np.rint((N+40)/0.055).astype(int)
        ok=np.isfinite(st)&(ix>=0)&(ix<n)&(iy>=0)&(iy<n)
        cur=grid[iy[ok],ix[ok]]
        grid[iy[ok],ix[ok]]=np.where(np.isfinite(cur),np.nanmedian(np.vstack([cur,st[ok]]),axis=0),st[ok])
    med=np.nanmedian(grid); mad=1.4826*np.nanmedian(np.abs(grid-med))
    disp=np.arcsinh(np.clip((grid-med)/(6*mad),-2,15))
    fig,ax=plt.subplots(figsize=(8,8))
    ax.imshow(disp,origin="lower",extent=[-40,40,-40,40],cmap="gray_r",vmin=-0.5,vmax=3.2,interpolation="nearest")
    def mark(ra,dec,sym,col,lab):
        e,n=sky_off(ra,dec); ax.plot(e,n,sym,color=col,ms=9,mew=1.6); ax.annotate(lab,(e,n),color=col,fontsize=8,xytext=(3,3),textcoords="offset points")
    mark(52.737216,-52.470283,"+","red","SIMBAD BCG")
    mark(52.735917,-52.471431,"x","cyan","DES(1)/A")
    mark(52.734046,-52.469921,"x","cyan","DES(2)")
    mark(52.734526,-52.470770,"x","cyan","DES(3)")
    mark(52.736680,-52.471940,"x","cyan","OWD2")
    mark(52.735833,-52.471194,"s","lime","SMH z.437")
    mark(52.734634,-52.471075,"o","yellow","m18.83")
    mark(52.732957,-52.472399,"o","yellow","m19.12")
    mark(52.736834,-52.467729,"o","yellow","m19.61")
    ax.set_xlabel("east arcsec rel 52.7352"); ax.set_ylabel("north arcsec rel -52.4706")
    ax.set_title(f"{filt} pooled mosaic +-40as median {med:.4g} mad {mad:.4g}")
    fig.tight_layout(); fig.savefig(f"work/muse_bcglens/figs/quicklook_{filt}.png",dpi=110); plt.close(fig)
    print(filt,"done median",med,"mad",mad,"finite frac",float(np.mean(np.isfinite(grid))),flush=True)
print("DONE")
