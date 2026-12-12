"""Second-pass zooms for listed codes (one code per line in argv[1]): centre crop
+-2.2arcsec, bright (asinh-like via sheet stretch) + faint linear stretches, both filters.
usage: 05_zoom.py <codes.txt>"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings,sys; warnings.simplefilter("ignore")
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_spiral/zoom",exist_ok=True)
codes=[l.strip() for l in open(sys.argv[1]) if l.strip()]
H=90; C=42
def panel(ax,arr,title,faint=False):
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
    if faint:
        ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-1*sg,vmax=2.5*sg,interpolation="nearest")
    else:
        ax.imshow(np.arcsinh(arr/(2*sg)),origin="lower",cmap="gray_r",vmin=-1,vmax=2.2,interpolation="nearest")
    ax.set_title(title,fontsize=10); ax.set_xticks([]); ax.set_yticks([])
for si in range(0,len(codes),2):
    chunk=codes[si:si+2]
    fig,axes=plt.subplots(2,4,figsize=(16,8))
    for j,code in enumerate(chunk):
        z=np.load("work/muse_spiral/stamps/%s.npz"%code)
        crop=lambda a: a[H-C:H+C+1,H-C:H+C+1]
        panel(axes[j,0],crop(z["s_f158"]),"%s F158 bright"%code)
        panel(axes[j,1],crop(z["s_f158"]),"%s F158 faint"%code,faint=True)
        if "s_f106" in z: panel(axes[j,2],crop(z["s_f106"]),"F106 bright"); panel(axes[j,3],crop(z["s_f106"]),"F106 faint",faint=True)
        elif "s_f062" in z: panel(axes[j,2],crop(z["s_f062"]),"F062 bright"); panel(axes[j,3],crop(z["s_f062"]),"F062 faint",faint=True)
        else: axes[j,2].axis("off"); axes[j,3].axis("off")
    fig.suptitle("muse_spiral zoom sheet %d (+-2.31arcsec centre crop)"%(si//2+1),fontsize=11)
    fig.tight_layout(); fig.savefig("work/muse_spiral/zoom/zoom_%02d.png"%(si//2+1),dpi=110); plt.close(fig)
print("zooms done",len(codes))
