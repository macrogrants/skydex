import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_cirrus")
from cir_lib import BLOCKS
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_cirrus/figs",exist_ok=True)
counts=pd.read_csv("work/muse_cirrus/results/counts.csv")
counts["prog"]=counts["prog"].astype(str)  # fix 2026-12-12: csv prog is int64; str selection was silently empty
ded=counts[counts["kernel"]=="dedup"]  # bracket access: counts.mode is the DataFrame method, not the column
assert len(ded)>0, "dedup counts empty"
fig,ax=plt.subplots(1,2,figsize=(11,4))
_series={}
for i,prog in enumerate(("1062","1084")):
    for mode,col in (("real","k"),("invert","r"),("rot180","b"),("roll","g")):
        d=ded[(ded["prog"]==prog)&(ded["mode"]==mode)].groupby("thresh")["n"].sum().sort_index()
        print(f"COUNTS-SERIES prog={prog} mode={mode} thresh={list(d.index)} n={list(d.values)}")
        assert len(d)==6 and set(d.index)=={4,5,6,7,8,10}, f"series {prog}/{mode} has {len(d)} points, expected 6 thresholds"
        assert (d.values>0).all(), f"series {prog}/{mode} has non-positive counts: {list(d.values)}"
        _series[(prog,mode)]=d
        ax[i].plot(d.index,d.values,"o-",label=mode,color=col)
    ax[i].set_title(f"{prog} deduped peaks (16 cells)"); ax[i].set_xlabel("S/N threshold"); ax[i].set_ylabel("count"); ax[i].set_yscale("log"); ax[i].legend(); ax[i].grid(alpha=0.3)
# spot-checks vs counts tables (frozen report values; no science change)
assert int(_series[("1062","real")].loc[6])+int(_series[("1084","real")].loc[6])==354, "pooled real >=6 != 354"
assert int(_series[("1062","real")].loc[6])==201 and int(_series[("1084","real")].loc[6])==153
assert int(_series[("1062","invert")].loc[6])==5 and int(_series[("1084","invert")].loc[6])==5
print("COUNTS spot-checks PASS: pooled real>=6 354 (201+153), invert>=6 5+5")
fig.tight_layout(); fig.savefig("work/muse_cirrus/figs/counts_real_vs_control.png",dpi=130); plt.close(fig)
inj=pd.read_csv("work/muse_cirrus/results/injections.csv")
piv=inj.pivot_table(index=["sigw","L"],columns="mu_peak",values="rec5",aggfunc="mean")
print("RECOVERY piv shape",piv.shape); print(piv.round(2).to_string())
assert piv.shape==(9,5) and np.isfinite(piv.values).all() and piv.values.std()>0.05, "recovery grid empty/degenerate"
_pooled=inj.groupby("mu_peak")["rec5"].mean()
print("RECOVERY pooled rec5 by mu_peak",[round(float(v),3) for v in _pooled.values])
assert np.allclose(_pooled.values,[0.981,1.0,0.889,0.648,0.593],atol=0.02), "pooled recovery drifted from report values"
print("RECOVERY spot-check PASS: pooled 0.981/1.000/0.889/0.648/0.593 for mu 25-29")
fig,ax=plt.subplots(figsize=(8,5))
labels=[f"w{s:g} L{l:g}" for s,l in piv.index]
im=ax.imshow((1-piv.values)*100,vmin=0,vmax=100,cmap="viridis_r")
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]): ax.text(j,i,f"{piv.values[i,j]:.2f}",ha="center",va="center",color="w",fontsize=10)
ax.set_xticks(range(len(piv.columns))); ax.set_xlabel("mu_peak F158 mag/arcsec2"); ax.set_yticks(range(len(labels))); ax.set_ylabel("width sigma / length (arcsec)"); ax.set_yticklabels(labels)
ax.set_title("Filament injection recovery at S/N>=5 (pooled 6/config)"); fig.colorbar(im,label="missed %")
fig.tight_layout(); fig.savefig("work/muse_cirrus/figs/recovery_grid.png",dpi=130); plt.close(fig)
for prog,B in BLOCKS.items():
    fig,axes=plt.subplots(4,4,figsize=(12,12))
    for ax,cell in zip(axes.ravel(),B["cells"]):
        p=f"work/muse_cirrus/maps/{prog}_f158_{cell}_sn.npz"
        if os.path.exists(p):
            z=np.load(p); m=np.maximum(np.maximum(z["sn_6.0"],z["sn_12.0"]),z["sn_24.0"])
            ax.imshow(m,origin="lower",vmin=0,vmax=8,cmap="viridis"); ax.set_title(cell,fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{prog} F158 max(SN6,12,24) per cell (vmax 8)")
    fig.tight_layout(); fig.savefig(f"work/muse_cirrus/figs/maps_{prog}.png",dpi=110); plt.close(fig)
# survivor morphology scatter if any
p="work/muse_cirrus/results/pixel_classifications.csv"
if os.path.exists(p):
    pix=pd.read_csv(p)
    if len(pix):
        fig,ax=plt.subplots(figsize=(7,4))
        for cls,g in pix.groupby("class_op"):
            ax.scatter(g.sn_dedup,g.major_as,label=f"{cls} n={len(g)}",s=40)
        ax.axhline(60,color="k",ls="--"); ax.set_xlabel("deduped S/N"); ax.set_ylabel("major axis length (arcsec)"); ax.legend(); ax.grid(alpha=0.3)
        fig.tight_layout(); fig.savefig("work/muse_cirrus/figs/survivor_morphology.png",dpi=130); plt.close(fig)
print("figs done")
