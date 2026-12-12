import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
RA0,DEC0=52.7352,-52.4706
BCG=(52.737216,-52.470283)
def sky_off(ra,dec): return (ra-RA0)*np.cos(np.radians(DEC0))*3600,(dec-DEC0)*3600
be,bn=sky_off(*BCG)
print("BCG offset rel RA0 E,N",be,bn)
for filt in ["f158","f062","f106"]:
    files=[f"work/muse_bcglens/stamps/stamp_{filt}.npz"]+[f"work/muse_bcglens/stamps/stamp_{filt}_{c}.npz" for c in ["054m53x62y39","054m53x62y40","054m53x63y39"]]
    n=int(80/0.055)+1; grid=np.full((n,n),np.nan)
    for fn in files:
        z=np.load(fn); st=z["stamp"]; J=z["J"]; x0=int(z["x0"]); y0=int(z["y0"]); cx=float(z["cx_pix"]); cy=float(z["cy_pix"])
        ny,nx=st.shape; yy,xx=np.mgrid[0:ny,0:nx]
        E=J[0,0]*(xx+x0-cx)+J[0,1]*(yy+y0-cy); N=J[1,0]*(xx+x0-cx)+J[1,1]*(yy+y0-cy)
        ix=np.rint((E+40)/0.055).astype(int); iy=np.rint((N+40)/0.055).astype(int)
        ok=np.isfinite(st)&(ix>=0)&(ix<n)&(iy>=0)&(iy<n)
        cur=grid[iy[ok],ix[ok]]
        grid[iy[ok],ix[ok]]=np.where(np.isfinite(cur),np.nanmedian(np.vstack([cur,st[ok]]),axis=0),st[ok])
    np.save(f"work/muse_bcglens/results/grid_{filt}.npy",grid)
    med=np.nanmedian(grid); mad=1.4826*np.nanmedian(np.abs(grid-med))
    # crop +-18as around BCG (E,N rel RA0 -> rel BCG subtract be,bn)
    for scale,tag in [(3,"s3"),(10,"s10")]:
        disp=np.arcsinh(np.clip((grid-med)/(scale*mad),-2,20))
        fig,ax=plt.subplots(figsize=(7,7))
        x0,x1,y0,y1=be-18,be+18,bn-18,bn+18
        ax.imshow(disp,origin="lower",extent=[-40,40,-40,40],cmap="gray_r",vmin=-0.5,vmax=3.4,interpolation="nearest")
        ax.set_xlim(x0,x1); ax.set_ylim(y0,y1)
        ax.plot(be,bn,"+",color="red",ms=14,mew=2)
        for ra,dec,lab in [(52.735917,-52.471431,"DES1"),(52.734046,-52.469921,"DES2"),(52.734526,-52.470770,"DES3"),(52.736680,-52.471940,"OWD2"),(52.735833,-52.471194,"SMH")]:
            e,n=sky_off(ra,dec); ax.plot(e,n,"x",color="cyan",ms=8,mew=1.5); ax.annotate(lab,(e,n),color="cyan",fontsize=8,xytext=(3,3),textcoords="offset points")
        for ra,dec,lab in [(52.734634,-52.471075,"m18.83"),(52.732957,-52.472399,"m19.12"),(52.736834,-52.467729,"m19.61"),(52.736789,-52.471981,"m19.73")]:
            e,n=sky_off(ra,dec); ax.plot(e,n,"o",color="yellow",ms=7,mfc="none"); ax.annotate(lab,(e,n),color="yellow",fontsize=8,xytext=(3,-9),textcoords="offset points")
        ax.set_xlabel("east as rel RA0"); ax.set_ylabel("north as rel DEC0")
        ax.set_title(f"{filt} +-18as around BCG (red +) stretch {scale}mad")
        fig.tight_layout(); fig.savefig(f"work/muse_bcglens/figs/crop_{filt}_{tag}.png",dpi=100); plt.close(fig)
    print(filt,"done",flush=True)
print("DONE")
