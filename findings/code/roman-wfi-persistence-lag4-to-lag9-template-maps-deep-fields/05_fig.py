import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapsdeep/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
LAGS=sorted(T.lag.unique().astype(int))
def save(fig,name):
    for dpi in (170,140,115,95,80,70,60,50,42):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def getmap(store,key):
    return store[key] if key in store else None
# common colour scale from positive peaks of pooled primary mean maps
# common colour scale fixed at 3 nJy/pixel (mechanics amendment, see RULES.md): mean-stack
# outlier pixels reach 15-73 nJy/pixel and would hide the few-nJy templates at a data-driven scale
vmax=3.0
fig,axs=plt.subplots(len(LAGS),3,figsize=(11,2.2*len(LAGS)),squeeze=False)
for ri,lag in enumerate(LAGS):
    specs=[(M,"lag%d|overall|all|primary|signal_raw"%lag,"lag-%d primary pooled MEAN (headline)"%lag),
           (MM,"lag%d|overall|all|primary|signal_median"%lag,"lag-%d primary pooled MEDIAN (diagnostic)"%lag),
           (M,"lag%d|overall|all|nullpop|signal_raw"%lag,"lag-%d null pooled MEAN"%lag)]
    for ci,(store,key,lab) in enumerate(specs):
        ax=axs[ri][ci]; mp=getmap(store,key)
        if mp is None or not np.isfinite(mp).any():
            ax.axis("off"); ax.set_title(lab+"\nunmeasured",fontsize=9); continue
        im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
        ax.set_title(lab,fontsize=9)
        if ci==0: ax.set_ylabel("dy (px)")
        ax.set_xlabel("dx (px)")
cax=fig.add_axes([0.93,0.15,0.015,0.7]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Lag-4 to lag-9 latent template maps (centre stack minus shifted-control stack), saturated AB16-18",fontsize=11)
fig.tight_layout(rect=[0,0,0.92,0.97]); save(fig,"fig1_maps.png")
# FIG2 per-detector by lag
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[T.level=="det_pooled"].copy(); dp["detn"]=[int(g[3:]) for g in dp.group]
x=np.arange(1,19); cmap=plt.get_cmap("tab10")
for li,lag in enumerate(LAGS):
    col=cmap(li%10)
    q=dp[(dp.lag==lag)&(dp["sample"]=="primary")]
    qq=pd.DataFrame({"detn":x}).merge(q,on="detn",how="left")
    axs[0].errorbar(x,qq.A02_norm_frac*1e5,yerr=qq.A02_norm_sigma*1e5,fmt="o-",color=col,capsize=2,ms=4,label="primary lag-%d"%lag)
    axs[1].errorbar(x,qq.A02_raw_nJy,yerr=qq.A02_raw_sigma,fmt="o-",color=col,capsize=2,ms=4,label="primary lag-%d"%lag)
    qn=dp[(dp.lag==lag)&(dp["sample"]=="nullpop")]
    qqn=pd.DataFrame({"detn":x}).merge(qn,on="detn",how="left")
    axs[1].errorbar(x,qqn.A02_raw_nJy,yerr=qqn.A02_raw_sigma,fmt="s--",color=col,capsize=2,ms=3,label="null lag-%d"%lag)
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend(fontsize=7,ncol=2); axs[0].set_title("Per-detector lag>=4 latent template amplitude (pooled over program/filter within lag)")
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector (wfi06 has no lag>=4 rows: 1049/1084 rotation plus 1062 audit gap)"); axs[1].set_xticks(range(1,19)); axs[1].legend(fontsize=7,ncol=3)
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial by lag
fig,ax=plt.subplots(figsize=(8.5,4.8))
rr=RAD[RAD.level=="overall"]
for li,lag in enumerate(LAGS):
    col=cmap(li%10)
    q=rr[(rr.lag==lag)&(rr["sample"]=="primary")].sort_values("rlo")
    if len(q): ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",label="primary signal lag-%d"%lag,color=col)
    q=rr[(rr.lag==lag)&(rr["sample"]=="nullpop")].sort_values("rlo")
    if len(q): ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="s",ls=":",label="null signal lag-%d"%lag,color=col)
q=rr[(rr.lag==LAGS[0])&(rr["sample"]=="primary")].sort_values("rlo")
if len(q): ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="x",ls="--",label="lag-%d primary control stack"%LAGS[0],color="#888888")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profiles of lag-4..9 template maps"); ax.legend(fontsize=8); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done lags",LAGS,"vmax",vmax)
