import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figure fix after first view (dated in HANDOFF): (1) stamps downsampled 4x and
# quantized to <=150 KB; (2) detector figure: visit02 F146 has zero primary
# stars, so the right panel shows the Tier-B per-detector stack computed from
# the same profiles_long.csv (reporting only, no new pixels), labelled as such.
import glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
OUT="work/muse_m13halo"; ID="roman-m13-1055-stare-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_m13halo/{ID}"
def mu_of(v): return 31.4-2.5*np.log10(np.maximum(np.asarray(v,float),1e-30)/0.0121)
def save(fig,name):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=110); plt.close(fig); print(name,os.path.getsize(p))
def main():
    # stamps fixed
    files=sorted(glob.glob(f"{OUT}/example_stamp_*.npz")); n=max(1,len(files)); ncol=4; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(10,2.2*nrow)); axes=np.atleast_1d(axes).ravel()
    for ax in axes: ax.axis("off")
    for ax,f in zip(axes,files):
        z=np.load(f,allow_pickle=True); im=z["stamp"].astype(float)[::4,::4]
        c=im.shape[0]//2
        v=np.percentile(im[np.isfinite(im)],[1,99.9]) if np.isfinite(im).any() else (0,1)
        lo=np.log10(max(v[1],1e-5))-4; hi=np.log10(max(v[1],1e-5))
        ax.imshow(np.log10(np.clip(im,1e-6,None)),origin="lower",vmin=lo,vmax=hi,cmap="inferno",interpolation="nearest")
        for rr,lab in [(10,"4.4"),(40,"17.6"),(100,"44")]:
            ax.add_patch(plt.Circle((c,c),rr,fill=False,color="cyan",lw=.7)); ax.text(c+rr,c,lab,color="cyan",fontsize=6)
        fn=os.path.basename(f).replace("example_stamp_1055_","").replace(".npz","")
        ax.set_title(f"{fn} det{int(z['det'])} AB{float(z['mag']):.1f}",fontsize=8); ax.axis("on"); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); p=f"{SKY}/fig_stamps.png"; fig.savefig(p,dpi=90); plt.close(fig)
    if os.path.getsize(p)>150000:
        im=Image.open(p).convert("P",palette=Image.ADAPTIVE,colors=128); im.save(p,optimize=True)
    print("fig_stamps.png",os.path.getsize(p))
    # detector figure fixed
    det=pd.read_csv(f"{OUT}/stack_det.csv")
    P=pd.read_csv(f"{OUT}/profiles_long.csv")
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    sub=det[(det.filt=="F146")&(det.visit=="visit01")]
    for b in bins:
        g=sub[sub.bin==b].sort_values("det")
        if len(g): axes[0].plot(g.det,mu_of(g.mean_njy_pix_med.values),"o-",ms=3,label=f"{labs[b]} as")
    axes[0].invert_yaxis(); axes[0].set_xlabel("detector WFI"); axes[0].set_ylabel("mu_AB"); axes[0].grid(alpha=.3); axes[0].legend(fontsize=7); axes[0].set_title("F146 visit01 per-detector wing mu (primary)")
    B=P[(P.kind=="brightB")&(P.filt=="F146")&(P.visit=="visit02")]
    for b in bins:
        g=B[B.bin==b].groupby("det").mean_njy_pix.median().sort_index()
        if len(g): axes[1].plot(g.index.values,mu_of(g.values),"o-",ms=3,label=f"{labs[b]} as")
    axes[1].invert_yaxis(); axes[1].set_xlabel("detector WFI"); axes[1].set_ylabel("mu_AB"); axes[1].grid(alpha=.3); axes[1].legend(fontsize=7); axes[1].set_title("F146 visit02 per-detector wing mu (Tier B; primary=0)")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
if __name__=="__main__": main()
