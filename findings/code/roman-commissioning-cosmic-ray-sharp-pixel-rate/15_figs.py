import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
os.makedirs("work/muse_cosmicrate/figs",exist_ok=True)
os.makedirs("skydex/muse_cosmicrate/roman-commissioning-cosmic-ray-sharp-pixel-rate",exist_ok=True)
t=pd.read_csv("work/muse_cosmicrate/per_detector_program.csv")
fig,ax=plt.subplots(figsize=(9,4.2))
for prog,color,mk in [(1049,"tab:blue","o"),(1084,"tab:orange","s")]:
    g=t[t.prog==prog].sort_values("det")
    ax.errorbar(g.det+ (0.15 if prog==1049 else -0.15), g.rate_net_per1e6, yerr=g.rate_err, fmt=mk, color=color, ecolor=color, capsize=2, ms=4, label=f"program {prog} net (real-inv)")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("WFI detector"); ax.set_ylabel("net sharp events per 10^6 pixel-s\n(= per cm$^2$ s at nominal 10 um pitch)")
ax.set_title("Clean single-pixel sharp excesses in L2 SCI, net of inverted control, by detector")
ax.set_xticks(range(1,19)); ax.legend(); ax.grid(alpha=0.3); fig.tight_layout()
fig.savefig("work/muse_cosmicrate/figs/per_detector.png",dpi=160); plt.close(fig)
df=pd.read_csv("work/muse_cosmicrate/per_detexp.csv")
fig,axes=plt.subplots(1,2,figsize=(9,4.2),sharey=True)
bins=["12-20","20-40","40-100",">100"]
for ax,prog in zip(axes,[1049,1084]):
    g=df[df.prog==prog]; sb=np.zeros(4,int); ib=np.zeros(4,int)
    for s,tt in zip(g.sig_bins,g.inv_sig_bins):
        sb+=np.array([int(x) for x in str(s).split(";")]); ib+=np.array([int(x) for x in str(tt).split(";")])
    x=np.arange(4)
    ax.bar(x-0.2,sb,0.4,label="real clean"); ax.bar(x+0.2,ib,0.4,label="inverted clean")
    ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(bins); ax.set_title(f"program {prog}"); ax.set_xlabel("peak sigN bin"); ax.grid(alpha=0.3,which="both")
axes[0].set_ylabel("kept clusters (36 det-exp)"); axes[0].legend()
fig.suptitle("Kept sharp events by peak significance: real vs inverted control")
fig.tight_layout(); fig.savefig("work/muse_cosmicrate/figs/sig_bins.png",dpi=160); plt.close(fig)
for name in ["per_detector","sig_bins"]:
    im=Image.open(f"work/muse_cosmicrate/figs/{name}.png").convert("RGB")
    im.save(f"skydex/muse_cosmicrate/roman-commissioning-cosmic-ray-sharp-pixel-rate/{name}.webp","WEBP",quality=82)
    print(name, os.path.getsize(f"skydex/muse_cosmicrate/roman-commissioning-cosmic-ray-sharp-pixel-rate/{name}.webp"))
