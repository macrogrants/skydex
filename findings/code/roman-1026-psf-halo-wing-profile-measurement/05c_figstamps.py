import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_1026halo"; SKY="skydex/muse_1026halo/roman-1026-psf-halo-wing-profile-measurement"
def main():
    files=sorted(glob.glob(f"{OUT}/example_stamp_*.npz"))
    print("stamp files",files)
    n=max(1,len(files)); ncol=min(4,n); nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=((10,2.4*nrow) if n>1 else (3.4,3.0)))
    axes=np.atleast_1d(axes).ravel()
    for ax in axes: ax.axis("off")
    for ax,f in zip(axes,files):
        z=np.load(f,allow_pickle=True); im=z["stamp"].astype(float)
        # 10x10 block mean (display smoothing) for a <150 KB PNG; profiles use full stamps
        B=10; h,w=im.shape; im=im[:h//B*B,:w//B*B].reshape(h//B,B,w//B,B)
        im=np.nanmean(im,axis=(1,3))
        c=im.shape[0]//2
        lo,hi=np.percentile(im[np.isfinite(im)],[1,99.9]) if np.isfinite(im).any() else (0,1)
        disp=np.log10(np.clip(im,1e-4,None))
        ax.imshow(disp,origin="lower",vmin=np.log10(max(lo,1e-4)),vmax=np.log10(max(hi,1e-3)),cmap="inferno")
        for rr,lab in [(4,"4.4\""),(16,"17.6\""),(40,"44\"")]:
            ax.add_patch(plt.Circle((c,c),rr,fill=False,color="cyan",lw=.7))
            ax.text(c+rr,c,lab,color="cyan",fontsize=6)
        lab=f.split('/')[-1].replace('example_stamp_','').replace('.npz','')
        ax.set_title(f"{lab} det{int(z['det'])} AB{float(z['mag']):.1f}",fontsize=9)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); p=f"{SKY}/fig_stamps.png"; fig.savefig(p,dpi=85); plt.close(fig)
    from PIL import Image
    im=Image.open(p).convert("RGB").quantize(colors=128,method=Image.MEDIANCUT)
    im.save(p,optimize=True); print(p,os.path.getsize(p))
if __name__=="__main__": main()
