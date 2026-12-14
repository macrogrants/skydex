import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_eclipticpersistencemap/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz")
SAMP=["S120","S294","S307","S307Q"]
def save(fig,name):
    for dpi in (170,140,115,95,80):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def get(key):
    return M[key] if key in M else np.full((41,41),np.nan)
def key(es,smp,kind,level="overall",group=None):
    g=group or ("all_%s"%es)
    return "%s|%s|%s|%s|%s"%(level,g,es,smp,kind)
panels=[]
for es in SAMP:
    panels.append((get(key(es,"primary","signal_mean")),"primary MEAN\nsat AB16-18"))
    panels.append((get(key(es,"primary","signal_med")),"primary MEDIAN (diag.)"))
    panels.append((get(key(es,"nullpop","signal_mean")),"nullpop MEAN\nunsat AB19-21"))
base=np.abs(np.concatenate([crop(get(key(es,"primary","signal_med"))).ravel() for es in SAMP]))
vmax=float(np.nanmax(base)) if np.isfinite(base).any() else 1.0
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
fig=plt.figure(figsize=(11,9.5)); gs=fig.add_gridspec(4,4,width_ratios=[1,1,1,0.06])
for ri,es in enumerate(SAMP):
    for ci in range(3):
        mp,lab=panels[ri*3+ci]
        ax=fig.add_subplot(gs[ri,ci])
        im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
        ax.set_title("%s %s"%(es,lab),fontsize=9); ax.set_xlabel("dx (px)")
        if ci==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,3]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Ecliptic 1020/1083 lag-1 latent template maps by sample (never pooled across samples); 1083 stare excluded",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector primary per sample + crowding
fig,axs=plt.subplots(2,2,figsize=(11,7),sharex=True)
for axi,es in enumerate(SAMP):
    ax=axs[axi//2,axi%2]
    qq=T[(T.level=="det_pooled")&(T.esample==es)&(T["sample"]=="primary")].sort_values("group")
    if len(qq):
        x=np.array([int(g[3:]) for g in qq.group])
        y=qq.A02_mean_nJy.to_numpy(float); e=qq.A02_mean_sigma.to_numpy(float)
        ax.errorbar(x,y,yerr=e,fmt="o-",capsize=2,ms=4,label="%s primary"%es)
    ax.axhline(0,color="k",lw=0.8); ax.set_title("%s primary per-detector A02 (within sample)"%es,fontsize=10)
    ax.set_xlabel("detector"); ax.set_ylabel("mean A02 (nJy)"); ax.set_xticks(range(1,19)); ax.legend(fontsize=8)
fig.suptitle("Per-detector lag-1 template amplitudes, ecliptic by exposure-time class/sample (never pooled)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.94])
# save as fig2a then crowding as fig2? Keep fig2_detectors as crowding+det combined small: use second figure
save(fig,"fig2_detectors.png")
fig,ax=plt.subplots(figsize=(10,5.2))
cp=T[T.level.str.startswith("crowd_primary")].copy()
cp["lab"]=[("%s:%s"%(r.esample,r.group)) for r in cp.itertuples()]
y=np.arange(len(cp))
ax.errorbar(cp.A02_mean_nJy.to_numpy(float),y,xerr=cp.A02_mean_sigma.to_numpy(float),fmt="o",capsize=3,ms=4,color="#257de0")
ax.set_yticks(y); ax.set_yticklabels(cp.lab,fontsize=8)
ax.axvline(0,color="k",lw=0.8); ax.set_xlabel("primary mean A02 (nJy, +/- bootstrap sigma)")
ax.set_title("Crowding splits by sample (symclean / not, density <=median / >median): A02 mean",fontsize=11)
fig.tight_layout(); save(fig,"fig2b_crowding.png")
# FIG3 radial
fig,axes=plt.subplots(2,2,figsize=(10,7),sharex=True,sharey=True)
cols={"S120":"#257de0","S294":"#c0392b","S307":"#229954","S307Q":"#7d3c98"}
for axi,es in enumerate(SAMP):
    ax=axes[axi//2,axi%2]
    rr=RAD[RAD.level=="overall"]
    for smp,lab,ls in (("primary","primary signal mean","-"),("nullpop","nullpop signal mean","-")):
        q=rr[(rr.esample==es)&(rr["sample"]==smp)].sort_values("rlo")
        if len(q): ax.plot((q.rlo+q.rhi)/2,q.signal_mean,marker="o",ls=ls,label=lab,color=cols[es] if smp=="primary" else "#888888")
    q=rr[(rr.esample==es)&(rr["sample"]=="primary")].sort_values("rlo")
    if len(q): ax.plot((q.rlo+q.rhi)/2,q.ctrl_mean,marker="s",ls="--",label="primary control stack",color="#e07b39")
    ax.axhline(0,color="k",lw=0.8); ax.set_title("%s radial profile"%es,fontsize=10); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.legend(fontsize=8); ax.set_xlim(0,17)
fig.suptitle("Radial profiles of ecliptic lag-1 template maps, per sample (mean stack)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.94]); save(fig,"fig3_radial.png")
print("done")
