import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from sd_lib import BLOCKS
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_smoothdwarfs/figs",exist_ok=True)
counts=pd.read_csv("work/muse_smoothdwarfs/results/counts.csv",dtype={"prog":str})  # prog-as-int bug fix 2026-12-12 send-back
ded=counts[counts.kernel=="dedup"]
fig,ax=plt.subplots(1,2,figsize=(10,4),sharey=True)
for a in ax: a.set_yscale("log")
for i,prog in enumerate(("1062","1084")):
    for mode,col in (("real","k"),("rot180","b"),("invert","r")):
        d=ded[(ded["prog"]==prog)&(ded["mode"]==mode)].groupby("thresh")["n"].sum()  # bracket access: ded.mode is the DataFrame method
        assert len(d)>0 and (d.values>0).all(), (prog,mode,"empty counts series")
        print("PLOT",prog,mode,"x=",list(d.index),"y=",list(d.values),flush=True)
        ax[i].plot(d.index,d.values,"o-",label=mode,color=col)
    ax[i].set_title(f"{prog} deduped peaks"); ax[i].set_xlabel("S/N threshold"); ax[i].set_ylabel("count (16 cells)"); ax[i].legend(); ax[i].grid(alpha=0.3)
fig.tight_layout(); fig.savefig("work/muse_smoothdwarfs/figs/counts_real_vs_control.png",dpi=130); plt.close(fig)
inj=pd.read_csv("work/muse_smoothdwarfs/results/injections.csv")
piv=inj.pivot_table(index="Re",columns="mu_e",values="rec5",aggfunc="mean")
fig,ax=plt.subplots(figsize=(7,4))
im=ax.imshow((1-piv.values)*100,vmin=0,vmax=100,cmap="viridis_r")
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]): ax.text(j,i,f"{piv.values[i,j]:.2f}",ha="center",va="center",color="w",fontsize=11)
ax.set_xticks(range(len(piv.columns)),piv.columns); ax.set_xlabel("mu_e F158 mag/arcsec2"); ax.set_yticks(range(len(piv.index)),piv.index); ax.set_ylabel("Re arcsec")
ax.set_title("Injection recovery at S/N>=5 (fraction, 10 per cell pooled)"); fig.colorbar(im,label="missed %")
fig.tight_layout(); fig.savefig("work/muse_smoothdwarfs/figs/recovery_grid.png",dpi=130); plt.close(fig)
for prog,B in BLOCKS.items():
    _sn0=f"work/muse_smoothdwarfs/binned/{prog}_f158_{B['cells'][0]}_sn.npz"
    if not os.path.exists(_sn0):
        print("SKIP maps",prog,"(_sn.npz deleted after first fig run; existing maps PNG kept)",flush=True); continue
    fig,axes=plt.subplots(4,4,figsize=(12,12))
    for ax,cell in zip(axes.ravel(),B["cells"]):
        p=f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}_sn.npz"
        if os.path.exists(p):
            z=np.load(p); m=np.maximum(np.maximum(z["sn_1.5"],z["sn_3.0"]),z["sn_6.0"])
            ax.imshow(m,origin="lower",vmin=0,vmax=8,cmap="viridis"); ax.set_title(cell,fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{prog} F158 max-kernel S/N per cell (vmax 8)")
    fig.tight_layout(); fig.savefig(f"work/muse_smoothdwarfs/figs/maps_{prog}.png",dpi=110); plt.close(fig)
print("figs done")
