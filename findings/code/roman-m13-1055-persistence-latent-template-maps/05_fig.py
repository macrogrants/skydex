import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_m13persistencemap/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
prim=T[(T.level=="det_pooled")&(T["sample"]=="primary")&(T.measured)].sort_values("n_centre_valid",ascending=False).head(3)
panels=[(M["overall|all|primary|signal_raw"],"primary pooled MEAN\nall separated (headline)"),
        (MM["overall|all|primary|signal_median"],"primary pooled MEDIAN\n(diagnostic)"),
        (M["overall|all|nullpop|signal_raw"],"null pooled MEAN\nunsat AB19-21"),
        (MM["block|oct|primary|signal_median"],"primary oct MEDIAN\n(6 predecessors)"),
        (MM["block|nov|primary|signal_median"],"primary nov MEDIAN\n(4 predecessors)")]
for r in prim.itertuples():
    k="det_pooled|%s|primary|signal_median"%r.group
    if k in MM: panels.append((MM[k],"%s median map\nn=%d"%(r.group,int(r.n_centre_valid))))
vmax=float(np.nanmax(crop(M["overall|all|primary|signal_raw"])))
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4]);
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("M13 1055 lag-1 latent template maps (centre stack minus shifted-control stack), saturated AB16-18",fontsize=10)
fig.tight_layout(); save(fig,"fig1_maps.png")
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[T.level=="det_pooled"].copy()
q=dp[dp["sample"]=="primary"].sort_values("group")
x=np.array([int(g[3:]) for g in q.group])
axs[0].errorbar(x,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt="o-",color="#257de0",capsize=2,ms=4,label="primary sat AB16-18")
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend(); axs[0].set_title("Per-detector lag-1 latent template amplitude (pooled over blocks)")
axs[0].legend(loc="lower left")
axs[0].set_ylim(-35,28); axs[0].annotate("wfi18 off scale",xy=(17.8,-33),xytext=(14.8,-30),fontsize=8,arrowprops=dict(arrowstyle="->",color="#257de0"))
for smp,lab,col,mk,off in (("primary","primary sat AB16-18","#257de0","o",0.12),("nullpop","null unsat AB19-21","#888888","s",-0.12)):
    qq=dp[dp["sample"]==smp].sort_values("group")
    axs[1].errorbar(x+off,qq.A02_raw_nJy,yerr=qq.A02_raw_sigma,fmt=mk+"-",label=lab,color=col,capsize=2,ms=4)
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend()
fig.tight_layout(); save(fig,"fig2_detectors.png")
fig,ax=plt.subplots(figsize=(8,4.6))
rr=RAD[RAD.level=="overall"]
for smp,lab,col in (("primary","primary signal","#257de0"),("nullpop","null signal","#888888")):
    q=rr[rr["sample"]==smp].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",label=lab,color=col)
q=rr[rr["sample"]=="primary"].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="s",ls="--",label="primary control stack",color="#e07b39")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profiles of M13 lag-1 template maps"); ax.legend(); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
