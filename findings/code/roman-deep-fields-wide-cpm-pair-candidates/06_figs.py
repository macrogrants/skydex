import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
import io
os.makedirs("work/muse_deepwidebin/figs",exist_ok=True)
summ=pd.read_csv("work/muse_deepwidebin/summary_counts.csv")
fig,axes=plt.subplots(1,3,figsize=(10,3.4),sharey=False)
for ax,(_,r) in zip(axes,summ.iterrows()):
    labs=["A","B","C"]; real=[r.real_A,r.real_B,r.real_C]; sh=[r.shift_A_mean,r.shift_B_mean,r.shift_C_mean]
    x=np.arange(3)
    ax.bar(x-0.2,real,0.4,label="real"); ax.bar(x+0.2,sh,0.4,label="shifted mean")
    ax.set_xticks(x); ax.set_xticklabels(labs); ax.set_title(f"prog {int(r.prog)} pool {int(r.pool)}"); ax.set_yscale("log"); ax.legend(fontsize=7)
fig.suptitle("Frozen-gate pair counts: real vs 20 shifted catalogues (log scale)")
fig.tight_layout(); fig.savefig("work/muse_deepwidebin/figs/counts_real_vs_shifted.png",dpi=110); plt.close(fig)
p=pd.read_parquet("work/muse_deepwidebin/pairs_all.parquet")
h=pd.read_csv("work/muse_deepwidebin/headline_candidates.csv")
fig,ax=plt.subplots(figsize=(7,4.2))
ta=p[p.tier=="A"]; ax.scatter(ta.sep,ta.dmu,s=6,alpha=0.5,label=f"Tier A ({len(ta)})")
ax.scatter(h.sep,h.dmu,s=45,marker="x",color="red",label="headline top-30")
ax.set_xscale("log"); ax.set_xlabel("separation (arcsec)"); ax.set_ylabel("dmu (mas/yr)"); ax.legend(fontsize=8)
ax.set_title("Tier A pairs: separation vs PM difference"); fig.tight_layout()
fig.savefig("work/muse_deepwidebin/figs/sep_vs_dmu.png",dpi=110); plt.close(fig)
# montage of 6 stamps (1049_1 both, 1062_3 both, 1084_4 both)
names=["1049_1_comp1","1049_1_comp2","1062_3_comp1","1062_3_comp2","1084_4_comp1","1084_4_comp2"]
imgs=[]
for n in names:
    im=Image.open(f"work/muse_deepwidebin/pixel/{n}.png").convert("RGB")
    im.thumbnail((340,340)); imgs.append(im)
W=max(i.width for i in imgs)*3; H=max(i.height for i in imgs)*2
mont=Image.new("RGB",(W,H),"white")
for k,im in enumerate(imgs): mont.paste(im,((k%3)*max(i.width for i in imgs),(k//3)*max(i.height for i in imgs)))
buf=io.BytesIO(); mont.save(buf,format="JPEG",quality=82)
open("work/muse_deepwidebin/figs/pixel_montage.jpg","wb").write(buf.getvalue())
print("figs done", os.path.getsize("work/muse_deepwidebin/figs/pixel_montage.jpg"))
