import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figure-size fix (see RULES amendment 2026-12-14): stamps block-averaged 10x10 and
# printed at dpi 85; all figures quantized; profiles themselves use full stamps.
import glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
OUT="work/muse_1043halo"; ID="roman-1043-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_1043halo/{ID}"
FILTERS=["F062","F087","F106","F129","F146","F158","F184","F213"]
def quantize(path, colors=192):
    im=Image.open(path).convert("RGB")
    im=im.quantize(colors=colors,method=Image.MEDIANCUT)
    im.save(path,optimize=True)
    print(path,os.path.getsize(path))
def main():
    files=[]
    for ep in (0,1,2):
        for filt in FILTERS:
            f=f"{OUT}/example_stamp_E{ep}_{filt}.npz"
            if os.path.exists(f): files.append(f)
    n=max(1,len(files)); ncol=4; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(10,1.8*nrow))
    axes=np.atleast_1d(axes).ravel()
    for ax in axes: ax.axis("off")
    for ax,f in zip(axes,files):
        z=np.load(f,allow_pickle=True); im=z["stamp"].astype(float)
        B=20; h,w=im.shape; im=im[:h//B*B,:w//B*B].reshape(h//B,B,w//B,B)
        im=np.nanmean(im,axis=(1,3))
        c=im.shape[0]//2
        lo,hi=np.percentile(im[np.isfinite(im)],[1,99.9]) if np.isfinite(im).any() else (0,1)
        disp=np.log10(np.clip(im,1e-4,None))
        ax.imshow(disp,origin="lower",vmin=np.log10(max(lo,1e-4)),vmax=np.log10(max(hi,1e-3)),cmap="inferno")
        for rr,lab in [(2,"4.4"),(8,"17.6"),(20,"44")]:
            ax.add_patch(plt.Circle((c,c),rr,fill=False,color="cyan",lw=.7))
            ax.text(c+rr,c,lab,color="cyan",fontsize=6)
        ax.set_title(f"E{int(z['epoch'])} det{int(z['det'])} AB{float(z['mag']):.1f}",fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); p=f"{SKY}/fig_stamps.png"; fig.savefig(p,dpi=80); plt.close(fig)
    quantize(p,128)
    while os.path.getsize(p)>145000:
        im=Image.open(p).convert("RGB"); w,h=im.size
        im=im.resize((int(w*0.75),int(h*0.75))).quantize(colors=96,method=Image.MEDIANCUT)
        im.save(p,optimize=True); print("stamp resized",p,os.path.getsize(p))
    for name in ("fig_profile_epoch_filter.png","fig_profile_detector.png","fig_controls.png"):
        p=f"{SKY}/{name}"
        if os.path.exists(p):
            quantize(p,192)
            if os.path.getsize(p)>150000:
                im=Image.open(p).convert("RGB"); w,h=im.size
                im=im.resize((int(w*0.8),int(h*0.8)))
                im.save(p,optimize=True); print("resized",p,os.path.getsize(p))
if __name__=="__main__": main()
