import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Figures: slice fractions/D and aperture ratios. Reads slice_counts.csv etc."""
import warnings, os
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
os.makedirs("work/muse_voidpz/figs",exist_ok=True)
def tow(png):
    im=Image.open(png).convert("RGB"); out=png[:-4]+".webp"; im.save(out,quality=82); print(out,os.path.getsize(out),flush=True)
S=pd.read_csv("work/muse_voidpz/slice_counts.csv"); A=pd.read_csv("work/muse_voidpz/aperture_counts.csv")
prim=S[S["sample"]=="photoz_primary"]
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
v=prim[prim["set"]=="void_union"].sort_values("slice")
x=np.arange(3)
axes[0].bar(x-0.18,v["f_field"].values,width=0.36,label="field (all primary photoz)")
axes[0].bar(x+0.18,v["f_slice"].values,width=0.36,label="pooled void union")
axes[0].set_xticks(x); axes[0].set_xticklabels(["0.0-0.2","0.2-0.4","0.4-0.6*"])
axes[0].set_ylabel("fraction of galaxies in slice"); axes[0].legend(fontsize=8); axes[0].grid(alpha=0.3,axis="y")
axes[0].set_title("1084 photoz slice fractions: void union vs field\n(*0.4-0.6 truncated at photoz<0.5)")
regs=prim[prim["set"].str.startswith("region_")]
for k in range(3):
    r=regs[regs["slice"]==k]
    axes[1].scatter(np.full(len(r),k)+np.linspace(-0.12,0.12,len(r)),r["D"].values,label="slice %d"%k,s=45)
axes[1].axhline(1.0,color="k",ls="--",lw=1); axes[1].set_xticks([0,1,2]); axes[1].set_xticklabels(["0.0-0.2","0.2-0.4","0.4-0.6*"])
axes[1].set_ylabel("D = f_void/f_field (1 = no slice deficit)"); axes[1].legend(fontsize=8); axes[1].grid(alpha=0.3)
axes[1].set_title("Per-region D (descriptive, uncorrected)")
fig.suptitle("PR851 1084 voids x wave-3 photoz slices (randomised-z is the null)")
fig.tight_layout(); fig.savefig("work/muse_voidpz/figs/fig_slices.png",dpi=130); plt.close(fig); tow("work/muse_voidpz/figs/fig_slices.png")
fig,ax=plt.subplots(figsize=(8,4.2))
SA=pd.read_csv("work/muse_voidpz/spec_aperture_counts.csv")
for nm,df,col in [("photoz_primary",A,"tab:blue"),("spec_primary",SA,"tab:orange")]:
    d=df[df["sample"]==nm].reset_index(drop=True)
    ax.plot([0,1,2,3],d["ratio"].values,marker="o",color=col,label=nm+" void/control aperture ratio")
ax.axhline(1.0,color="k",ls="--",lw=1); ax.set_xticks([0,1,2,3]); ax.set_xticklabels(["all","0.0-0.2","0.2-0.4","0.4-0.6*"])
ax.set_ylabel("mean count per void aperture / per control aperture"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax.set_title("Aperture-level ratios (overlapping apertures; descriptive)")
fig.tight_layout(); fig.savefig("work/muse_voidpz/figs/fig_apertures.png",dpi=130); plt.close(fig); tow("work/muse_voidpz/figs/fig_apertures.png")
print("DONE figs",flush=True)
