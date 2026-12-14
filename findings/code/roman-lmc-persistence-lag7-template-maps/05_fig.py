import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag7mapslmc/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
panels=[(M["lag7|overall|all|primary|signal_raw"],"lag-7 primary pooled MEAN\nprogram 1006 (headline)"),
        (MM["lag7|overall|all|primary|signal_median"],"lag-7 primary pooled MEDIAN\n(diagnostic)"),
        (M["lag7|overall|all|nullpop|signal_raw"],"lag-7 null pooled MEAN\nunsat AB19-21")]
prim=T[(T.lag==7)&(T.level=="prog_filt_det")&(T["sample"]=="primary")&(T.measured)].sort_values("n_centre_valid",ascending=False)
for r in prim.head(5).itertuples():
    k="lag7|prog_filt_det|%s|primary|signal_median"%r.group
    if k in MM: panels.append((MM[k],"lag-7 %s median\nn=%d"%(r.group,int(r.n_centre_valid))))
vmax=float(np.nanmax(np.abs(crop(panels[0][0]))))
if not np.isfinite(vmax) or vmax<=0: vmax=10.0
ncol=4; nrow=int(np.ceil(len(panels)/ncol))
fig=plt.figure(figsize=(11,3.4*nrow)); gs=fig.add_gridspec(nrow,ncol,width_ratios=[1]*3+[0.06]) if False else fig.add_gridspec(nrow,ncol+1,width_ratios=[1]*ncol+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//ncol,i%ncol])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%ncol==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,ncol]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Lag-7 latent template maps (centre stack minus shifted-control stack), program 1006, saturated AB16-18",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector lag7
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[(T.level=="det_pooled")&(T.lag==7)].copy()
full=pd.DataFrame({"det":range(1,19)})
def series(smp):
    q=dp[dp["sample"]==smp].copy(); q["det"]=[int(g[3:]) for g in q.group]; return full.merge(q,on="det",how="left")
x=np.arange(1,19); q=series("primary")
axs[0].errorbar(x,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt="o-",color="#257de0",capsize=2,ms=4,label="primary lag-7")
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend(); axs[0].set_title("Per-detector lag-7 latent template amplitude (program 1006 pooled over filter)")
for smp,col,mk,off in (("primary","#257de0","o",0.12),("nullpop","#888888","s",-0.12)):
    q=series(smp); axs[1].errorbar(x+off,q.A02_raw_nJy,yerr=q.A02_raw_sigma,fmt=mk+"-",label="%s lag-7"%smp,color=col,capsize=2,ms=4)
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend()
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial lag7
fig,ax=plt.subplots(figsize=(8.5,4.8))
rr=RAD[(RAD.level=="overall")&(RAD.lag==7)]
q=rr[rr["sample"]=="primary"].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",label="primary signal lag-7",color="#257de0")
q=rr[rr["sample"]=="nullpop"].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="s",ls=":",label="null signal lag-7",color="#257de0")
q=rr[rr["sample"]=="primary"].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="x",ls="--",label="lag-7 primary control stack",color="#888888")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profile of the lag-7 template map, program 1006"); ax.legend(fontsize=8); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
