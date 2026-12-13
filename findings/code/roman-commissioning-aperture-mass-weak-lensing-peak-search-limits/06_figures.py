import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
ct=pd.read_csv("work/muse_weakpeak/results/peak_counts.csv")
pk=pd.read_csv("work/muse_weakpeak/results/peaks_ge4.csv") if os.path.exists("work/muse_weakpeak/results/peaks_ge4.csv") else pd.DataFrame(columns=["prog","sigma","ix","iy","SNR_E"])
kc=pd.read_csv("work/muse_weakpeak/results/known_clusters.csv")
def saveq(fig,path,rect=None):
    fig.tight_layout(rect=rect) if rect else fig.tight_layout()
    fig.savefig(path,dpi=110); plt.close(fig)
    im=Image.open(path).convert("RGB")
    if os.path.getsize(path)>145000:
        im=im.quantize(colors=128).convert("RGB"); im.save(path,optimize=True)
    a=np.asarray(Image.open(path).convert("L"))
    print(path,os.path.getsize(path),"nonwhite_frac",float((a<250).mean()))
# Fig1: SNR maps 3 fields x 3 scales
fig,axes=plt.subplots(3,3,figsize=(12,9))
for i,prog in enumerate(["1049","1062","1084"]):
    for j,sigma in enumerate([60,120,240]):
        ax=axes[i,j]
        z=np.load(f"work/muse_weakpeak/results/maps_{prog}_{sigma}.npz")
        snr=np.where(z["kept"],z["snr"],np.nan)
        im=ax.imshow(np.clip(snr,-2,6),origin="lower",extent=[z["xs"].min(),z["xs"].max(),z["ys"].min(),z["ys"].max()],cmap="viridis",vmin=-1,vmax=5,aspect="auto")
        sub=pk[(pk.prog.astype(str)==prog)&(pk.sigma==sigma)] if len(pk) else pk
        if len(sub):
            ax.scatter(sub.x_arcsec,sub.y_arcsec,s=22,marker="x",color="white",linewidths=0.8)
            s5=sub[sub.SNR_E>=5]
            if len(s5): ax.scatter(s5.x_arcsec,s5.y_arcsec,s=70,facecolors="none",edgecolors="red",linewidths=1.2)
        subk=kc[kc.prog.astype(str)==prog]
        if len(subk) and len(z["xs"]):
            ra0=float(z["ra0"]); dec0=float(z["dec0"])
            kx=(subk.ra_used.values-ra0)*np.cos(np.radians(dec0))*3600; ky=(subk.dec_used.values-dec0)*3600
            m=(kx>=z["xs"].min())&(kx<=z["xs"].max())&(ky>=z["ys"].min())&(ky<=z["ys"].max())
            if m.any(): ax.scatter(kx[m],ky[m],marker="+",s=70,color="cyan",linewidths=1.2)
        ax.set_title(f"{prog} sigma={sigma} arcsec",fontsize=9)
        if i==2: ax.set_xlabel("x offset (arcsec)")
        if j==0: ax.set_ylabel("y offset (arcsec)\nfield "+prog,fontsize=9)
cax=fig.add_axes([0.918,0.18,0.016,0.64]); fig.colorbar(im,cax=cax,label="SNR_E (clipped)")
fig.suptitle("Aperture-mass SNR_E maps: white x = peaks >=4, red circle >=5, cyan + = known clusters (disposition only)")
saveq(fig,"work/muse_weakpeak/figs/snr_maps.png",rect=[0,0,0.905,0.97])
# Fig2: counts real vs rotations + planted
pl=pd.read_csv("work/muse_weakpeak/results/planted.csv")
fig,axes=plt.subplots(1,2,figsize=(12,4.5))
ax=axes[0]; x=np.arange(len(ct)); w=0.35
ax.bar(x-w/2,ct.n_peaks_ge4,width=w,label="real >=4")
ax.bar(x+w/2,ct.rot_ge4_mean,width=w,label="rotation mean >=4")
ax.errorbar(x+w/2,ct.rot_ge4_mean,yerr=np.maximum(ct.rot_ge4_p95-ct.rot_ge4_mean,0.1),fmt="none",color="black",capsize=2)
ax.set_xticks(x); ax.set_xticklabels([f"{r.prog}-{int(r.sigma)}" for r in ct.itertuples()],rotation=45,fontsize=8)
ax.set_ylabel("peak count >=4"); ax.legend(fontsize=8); ax.set_title("Real vs rotation peak counts (error to p95)")
ax=axes[1]
for prog in ["1049","1062","1084"]:
    r=pl[pl.prog.astype(str)==prog]
    if len(r):
        ax.plot([0,1],[r.snr_orig.iloc[0],r.snr_planted.iloc[0]],marker="o",label=prog)
ax.set_ylim(-3.5,5.5); ax.axhline(3,color="gray",ls="--",lw=0.8); ax.set_xticks([0,1]); ax.set_xticklabels(["original centre cell","planted centre cell"])
ax.set_ylabel("SNR at plant cell (sigma=120)"); ax.legend(fontsize=8); ax.set_title("Catalogue-level planted tangential pattern")
saveq(fig,"work/muse_weakpeak/figs/counts_planted.png")
print("FIGS done")
