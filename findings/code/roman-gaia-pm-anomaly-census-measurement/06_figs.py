import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="the project root/work/muse_astrompm"
fig,axes=plt.subplots(1,3,figsize=(15,4.6))
for ax,field,lab in [(axes[0],"1049_cosmos","1049 COSMOS"),(axes[1],"1062_edfs","1062 EDFS")]:
    d=pd.read_parquet(OUT+"/matched_"+field+".parquet")
    ax.scatter(d.G,d.Aabs,s=4,alpha=0.5)
    ax.axhline(2,color="red",lw=1); ax.axhline(5,color="red",lw=1,ls="--")
    ax.set_yscale("log"); ax.set_xlabel("Gaia G"); ax.set_ylabel("|anomaly A| (mas/yr)"); ax.set_title(lab+" Method A (Gaia->Roman)"); ax.set_ylim(0.05,80)
d=pd.read_parquet(OUT+"/matched_1049_cosmos.parquet")
m=d[np.isfinite(d.get("Bx",np.nan))]
axes[2].scatter(m.Ax,m.Bx,s=5,alpha=0.6,label="RA: A vs B")
axes[2].scatter(m.Ay,m.By,s=5,alpha=0.6,label="Dec: A vs B")
lim=[-8,8]; axes[2].plot(lim,lim,"k-",lw=0.8); axes[2].set_xlim(lim); axes[2].set_ylim(lim)
axes[2].set_xlabel("Method A anomaly (mas/yr)"); axes[2].set_ylabel("Method B anomaly (mas/yr)"); axes[2].set_title("1049 A vs B (galaxy-tied pm_all)"); axes[2].legend(markerscale=2,fontsize=8)
fig.tight_layout(); fig.savefig(OUT+"/fig_anomaly.png",dpi=110)
# rate by G bin figure from splits
sp=pd.read_csv(OUT+"/splits.csv")
fig2,ax=plt.subplots(figsize=(7,4.2))
sub=sp[(sp.split=="G")]
for field,col in [("1049_cosmos","tab:blue"),("1062_edfs","tab:orange")]:
    s=sub[sub.field==field]; ax.errorbar(s.bin,s.rate_per1000,marker="o",color=col,label=field)
ax.set_xlabel("Gaia G bin (CLEAN)"); ax.set_ylabel("headline tail rate per 1000"); ax.set_title("Method-A tail rate vs Gaia magnitude"); ax.legend()
fig2.tight_layout(); fig2.savefig(OUT+"/fig_rate_by_G.png",dpi=110)
print("figs done")
