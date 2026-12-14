import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsbulge/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95,80,65):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi,flush=True); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def get(key):
    return M[key] if key in M else np.full((41,41),np.nan)
def ov(lag,smp,kind):
    return get("lag%d|overall|all_bulge1054|%s|%s"%(lag,smp,kind))
def cr(lag,grp,smp):
    return get("lag%d|crowd_primary|%s|%s|signal_mean"%(lag,grp,smp))
LAG=9
panels=[
 (ov(LAG,"primary","signal_mean"),"lag-9 primary MEAN\nsat AB16-18"),
 (ov(LAG,"primary","signal_med"),"lag-9 primary MEDIAN\n(diagnostic)"),
 (ov(LAG,"nullpop","signal_mean"),"lag-9 nullpop MEAN\nunsat AB19-21"),
 (cr(LAG,"symclean3","primary"),"lag-9 primary symclean MEAN"),
]
base=np.abs(crop(panels[0][0])); vmax=float(np.nanmax(base)) if np.isfinite(base).any() else 1.0
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,3,width_ratios=[1,1,0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//2,i%2])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%2==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,2]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Bulge 1054 lag-9 latent template maps (centre stack minus shifted controls)",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector + crowding
fig,axs=plt.subplots(1,2,figsize=(11,5.2))
ax=axs[0]
dp=T[(T.level=="det_pooled")&(T.lag==LAG)]
for smp,lab,mk in (("primary","primary sat AB16-18","o"),("bright","bright sat AB<16","^"),("nullpop","nullpop unsat AB19-21","s")):
    qq=dp[dp["sample"]==smp].sort_values("group")
    if len(qq):
        x=np.array([int(g[3:]) for g in qq.group])
        meas=qq.measured.to_numpy(bool)
        ax.errorbar(x[meas],qq.A02_mean_nJy.to_numpy(float)[meas],yerr=qq.A02_mean_sigma.to_numpy(float)[meas],fmt=mk+"-",label=lab+" measured",capsize=2,ms=4)
        if (~meas).any():
            ax.plot(x[~meas],qq.A02_mean_nJy.to_numpy(float)[~meas],marker="x",ls="none",ms=5,label=lab+" unmeasured (n<15)")
ax.axhline(0,color="k",lw=0.8); ax.set_ylabel("mean A02 (nJy)"); ax.set_xlabel("detector"); ax.set_xticks(range(1,19))
ax.set_title("Lag-9 per-detector template A02 (blocks confounded)",fontsize=10); ax.legend(fontsize=7)
ax2=axs[1]
cp=T[(T.level.isin(["crowd_primary","crowd_bright"]))&(T.lag==LAG)].copy()
y=np.arange(len(cp))
ax2.errorbar(cp.A02_mean_nJy.to_numpy(float),y,xerr=cp.A02_mean_sigma.to_numpy(float),fmt="o",capsize=3,ms=4,color="#257de0")
ax2.set_yticks(y); ax2.set_yticklabels([("%s:%s"%(r.level.replace("crowd_",""),r.group)) for r in cp.itertuples()],fontsize=8)
ax2.axvline(0,color="k",lw=0.8); ax2.set_xlabel("mean A02 (nJy)")
ax2.set_title("Lag-9 crowding splits: A02 mean +/- bootstrap sigma",fontsize=10)
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial
fig,ax=plt.subplots(figsize=(7.5,4.8))
rr=RAD[(RAD.level=="overall")&(RAD.lag==LAG)]
for smp,lab,col in (("primary","primary signal mean","#257de0"),("bright","bright signal mean","#c0392b"),("nullpop","nullpop signal mean","#888888")):
    q=rr[rr["sample"]==smp].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_mean,marker="o",label=lab,color=col)
q=rr[rr["sample"]=="primary"].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_mean,marker="s",ls="--",label="primary control stack",color="#e07b39")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_title("Bulge 1054 lag-9 pooled radial profiles",fontsize=10); ax.legend(fontsize=8); ax.set_xlim(0,17)
ax.set_ylabel("mean nJy / pixel")
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
