import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag6mapsm13/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
panels=[(M["lag6|overall|all|primary|signal_raw"],"lag-6 primary pooled MEAN\nall separated (headline)"),
        (MM["lag6|overall|all|primary|signal_median"],"lag-6 primary pooled MEDIAN\n(diagnostic)"),
        (M["lag6|overall|all|nullpop|signal_raw"],"lag-6 null pooled MEAN\nunsat AB19-21")]
prim=T[(T.lag==6)&(T.level=="det_pooled")&(T["sample"]=="primary")&(T.measured)].sort_values("n_centre_valid",ascending=False).head(1)
for r in prim.itertuples():
    k="lag6|det_pooled|%s|primary|signal_median"%r.group
    if k in MM: panels.append((MM[k],"lag-6 %s median map\nn=%d"%(r.group,int(r.n_centre_valid))))
vmax=float(np.nanmax(crop(M["lag6|overall|all|primary|signal_raw"])))
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
for j in range(len(panels),8):
    ax=fig.add_subplot(gs[j//4,j%4]); ax.axis("off")
fig.suptitle("M13 1055 lag-6 latent template maps (centre stack minus shifted-control stack), saturated AB16-18",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[T.lag==6]
if len(dp) and (dp.level=="det_pooled").any():
    dp=dp[dp.level=="det_pooled"].copy()
    full=pd.DataFrame({"det":range(1,19)})
    def series(smp):
        q=dp[dp["sample"]==smp].copy()
        q["det"]=[int(g[3:]) for g in q.group]
        return full.merge(q,on="det",how="left")
    x=np.arange(1,19)
    q=series("primary")
    axs[0].errorbar(x,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt="o-",color="#257de0",capsize=2,ms=4,label="primary lag-6")
    axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend(); axs[0].set_title("Per-detector lag-6 latent template amplitude (pooled over blocks)")
    for smp,col,mk,off in (("primary","#257de0","o",0.12),("nullpop","#e07b39","s",-0.12)):
        q=series(smp)
        axs[1].errorbar(x+off,q.A02_raw_nJy,yerr=q.A02_raw_sigma,fmt=mk+"-",label="%s lag-6"%smp,color=col,capsize=2,ms=4)
    axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend()
else:
    axs[0].text(0.5,0.5,"no measured per-detector groups",ha="center"); axs[1].text(0.5,0.5,"no measured per-detector groups",ha="center")
fig.tight_layout(); save(fig,"fig2_detectors.png")
fig,ax=plt.subplots(figsize=(8.5,4.8))
rr=RAD[RAD.level=="overall"]
q=rr[(rr.lag==6)&(rr["sample"]=="primary")].sort_values("rlo")
ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",label="primary signal lag-6",color="#257de0")
q=rr[(rr.lag==6)&(rr["sample"]=="nullpop")].sort_values("rlo")
ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="s",ls=":",label="null signal lag-6",color="#257de0")
q=rr[(rr.lag==6)&(rr["sample"]=="primary")].sort_values("rlo")
ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="x",ls="--",label="lag-6 primary control stack",color="#888888")
try:
    R1=pd.read_csv(ROOT+"/work/muse_m13persistencemap/radial_table.csv")
    q1=R1[(R1.level=="overall")&(R1["sample"]=="primary")].sort_values("rlo")
    if len(q1):
        ax.plot((q1.rlo+q1.rhi)/2,q1.signal_raw,marker="^",ls="--",label="quoted lag-1 primary mean profile (published)",color="#666666")
except Exception as e:
    print("lag1 radial reference not plotted:",e)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profile of the M13 lag-6 template map"); ax.legend(fontsize=8); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
