import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_clusterpairs"); import photlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Q=pd.read_csv("work/muse_clusterpairs/pixel_quant.csv")
fig,axes=plt.subplots(6,7,figsize=(21,18)); axes=axes.ravel()
for ax,r in zip(axes,Q.itertuples()):
    try:
        cut,x0,y0=photlib.cutout(r.l3key,float(r.x),float(r.y),30)
        v=np.nanpercentile(cut,[1,99.5]); ax.imshow(cut,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
        ax.plot([30],[30],"r+",ms=10)
    except Exception as e:
        ax.text(0.5,0.5,f"FAIL {e}",ha="center")
    ax.set_title(f"s{int(r.sysidx)} sid{int(r.sid)} off{r.peak_offset_px:.1f}px",fontsize=7); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(Q):]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_clusterpairs/member_zooms.png",dpi=90); plt.close(fig)
print("zooms saved",len(Q))
