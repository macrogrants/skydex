"""Zoom sheets for ring-like candidates: central crop, F158 asinh + faint linear, 2nd filter asinh.
usage: 04_zoom.py <codes...>
outputs: work/muse_ringgalaxies/zoom/zoom_NN.png (2 codes/sheet), and per-code zoom_<code>.png"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_ringgalaxies/zoom", exist_ok=True)
codes=sys.argv[1:]
HALF=90; CROP=65
def crop(a): return a[HALF-CROP:HALF+CROP+1, HALF-CROP:HALF+CROP+1]
def sg(a):
    return 1.4826*np.nanmedian(np.abs(a-np.nanmedian(a)))
def show_lin(ax,a,title,vmaxfac):
    s=sg(a); ax.imshow(crop(a),origin="lower",cmap="gray_r",vmin=-2*s,vmax=vmaxfac*s,interpolation="nearest")
    ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
def show_asinh(ax,a,title):
    s=sg(a); im=np.arcsinh(np.clip(crop(a),-5*s,None)/(3*s))
    ax.imshow(im,origin="lower",cmap="gray_r",vmin=-0.7,vmax=2.6,interpolation="nearest")
    ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
for si in range(0,len(codes),2):
    chunk=codes[si:si+2]
    fig,axes=plt.subplots(2,3,figsize=(13,8))
    for j,code in enumerate(chunk):
        z=np.load("work/muse_ringgalaxies/stamps/%s.npz"%code)
        f2="s_f106" if "s_f106" in z else ("s_f062" if "s_f062" in z else None)
        show_asinh(axes[j,0], z["s_f158"], "%s F158 asinh"%code)
        show_lin(axes[j,1], z["s_f158"], "%s F158 faint-lin"%code, 35)
        if f2: show_asinh(axes[j,2], z[f2], "%s %s asinh"%(code,f2[2:].upper()))
        else: axes[j,2].axis("off")
    fig.suptitle("muse_ringgalaxies zoom (7.2 arcsec crops)")
    fig.tight_layout(); fig.savefig("work/muse_ringgalaxies/zoom/zoom_%02d.png"%(si//2+1),dpi=110); plt.close(fig)
    # per-code figure for entry cutouts
    for code in chunk:
        z=np.load("work/muse_ringgalaxies/stamps/%s.npz"%code)
        f2="s_f106" if "s_f106" in z else ("s_f062" if "s_f062" in z else None)
        fig,axes=plt.subplots(1,3,figsize=(13,4.4))
        show_asinh(axes[0], z["s_f158"], "%s F158 asinh"%code)
        show_lin(axes[1], z["s_f158"], "%s F158 faint-lin"%code, 35)
        if f2: show_asinh(axes[2], z[f2], "%s %s asinh"%(code,f2[2:].upper()))
        else: axes[2].axis("off")
        fig.tight_layout(); fig.savefig("work/muse_ringgalaxies/zoom/%s.png"%code,dpi=130); plt.close(fig)
print("zoom sheets", (len(codes)+1)//2)
