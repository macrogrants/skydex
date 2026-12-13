"""Central zooms (bright + faint stretch, F158 and second filter) for prelim bar_clear/bar_weak codes.
usage: 04_zoom.py <file with one code per line>   outputs: work/muse_barredgalaxies/zoom/zoom_<code>.png"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_barredgalaxies/zoom",exist_ok=True)
codes=[l.strip() for l in open(sys.argv[1]) if l.strip()]
HALF=90; C=50  # crop +-50px = +-2.75 arcsec
def panel(ax,arr,title,vmax_sig):
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
    crop=arr[HALF-C:HALF+C+1,HALF-C:HALF+C+1]
    ax.imshow(crop,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=vmax_sig*sg,interpolation="nearest")
    ax.add_patch(plt.Circle((C,C),0.4/0.055,fill=False,color="tab:red",lw=0.8))
    # 1-arcsec scale bar (18.2 px) bottom-left of crop
    ax.plot([4,4+18.18],[4,4],color="tab:red",lw=2)
    ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
for code in codes:
    z=np.load("work/muse_barredgalaxies/stamps/%s.npz"%code)
    sec="f106" if "s_f106" in z else ("f062" if "s_f062" in z else None)
    fig,axes=plt.subplots(2,4,figsize=(14,6.4))
    panel(axes[0,0],z["s_f158"],"%s F158 bright"%code,10); panel(axes[0,1],z["s_f158"],"%s F158 faint"%code,3)
    if sec: panel(axes[0,2],z["s_"+sec],"%s %s bright"%(code,sec.upper()),10); panel(axes[0,3],z["s_"+sec],"%s %s faint"%(code,sec.upper()),3)
    else:
        for ax in axes[0,2:]: ax.axis("off"); ax.set_title("%s second none"%code,fontsize=9)
    # full stamp context bottom row: F158 full, second full
    for ax,arr,lab in [(axes[1,0],z["s_f158"],"F158 full"),(axes[1,1],z["s_f158"],"F158 full faint")]:
        sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr))); vm=10*sg if "bright" not in lab and "faint" not in lab else sg
        ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=(10 if lab.endswith("full") else 3)*sg,interpolation="nearest")
        ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=0.8))
        ax.set_title("%s %s"%(code,lab),fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    if sec:
        arr=z["s_"+sec]; sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
        for ax,mult in [(axes[1,2],10),(axes[1,3],3)]:
            ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=mult*sg,interpolation="nearest")
            ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=0.8))
            ax.set_title("%s %s full"%(code,sec.upper()),fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    else:
        for ax in axes[1,2:]: ax.axis("off")
    fig.suptitle("muse_barredgalaxies zoom %s (crop +-2.75 arcsec, red bar=1 arcsec, N up E left)"%code,fontsize=10)
    fig.tight_layout(); fig.savefig("work/muse_barredgalaxies/zoom/zoom_%s.png"%code,dpi=110); plt.close(fig)
    print("zoom",code,flush=True)
print("done",len(codes))
