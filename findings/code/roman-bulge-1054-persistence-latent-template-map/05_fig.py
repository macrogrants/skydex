import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_bulgepersistencemap/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def get(key):
    return M[key] if key in M else np.full((41,41),np.nan)
panels=[
 (get("overall|all_bulge1054|primary|signal_mean"),"primary pooled MEAN\nsat AB16-18 lag-1"),
 (get("overall|all_bulge1054|primary|signal_med"),"primary pooled MEDIAN\n(diagnostic)"),
 (get("overall|all_bulge1054|bright|signal_mean"),"bright pooled MEAN\nsat AB<16 lag-1"),
 (get("overall|all_bulge1054|bright|signal_med"),"bright pooled MEDIAN\n(diagnostic)"),
 (get("overall|all_bulge1054|nullpop|signal_mean"),"nullpop pooled MEAN\nunsat AB19-21"),
 (get("overall|all_bulge1054|nullpop|signal_med"),"nullpop pooled MEDIAN\n(diagnostic)"),
 (get("crowd_primary|symclean3|primary|signal_mean"),"primary symclean MEAN\nno succ. source <3px"),
 (get("crowd_primary|not_symclean3|primary|signal_mean"),"primary NOT symclean MEAN"),
]
base=np.abs(crop(panels[0][0])); vmax=float(np.nanmax(base)) if np.isfinite(base).any() else 1.0
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Bulge 1054 lag-1 latent template maps (centre stack minus shifted controls)",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector + crowding
fig,axs=plt.subplots(2,1,figsize=(10,6.2),sharex=False)
dp=T[T.level=="det_pooled"].copy()
x=np.array([int(g[3:]) for g in dp[dp["sample"]=="primary"].sort_values("group").group])
for smp,lab,col,mk,off in (("bright","bright sat AB<16","#c0392b","^",0.12),("nullpop","nullpop unsat AB19-21","#888888","s",-0.12)):
    qq=dp[dp["sample"]==smp].sort_values("group")
    if len(qq)==len(x):
        axs[0].errorbar(x+off,qq.A02_mean_nJy,yerr=qq.A02_mean_sigma,fmt=mk+"-",label=lab,color=col,capsize=2,ms=4)
qp=dp[dp["sample"]=="primary"].sort_values("group")
if len(qp)==len(x):
    axs[0].plot(x-0.24,qp.A02_mean_nJy,marker="o",ls="none",mfc="none",mec="#257de0",ms=5,label="primary sat AB16-18 (all unmeasured, n<15)")
    lo=min(float(np.nanmin(dp[dp["sample"].isin(["bright","nullpop"])].A02_mean_nJy)),-3000.0); hi=max(float(np.nanmax(dp[dp["sample"].isin(["bright","nullpop"])].A02_mean_nJy)),3000.0)
    axs[0].set_ylim(lo-2500,hi+2500)
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("mean A02 (nJy)"); axs[0].set_xlabel("detector"); axs[0].set_xticks(range(1,19)); axs[0].legend(fontsize=8)
axs[0].set_title("Per-detector lag-1 template amplitude, bulge 1054 (pooled; blocks confounded)",fontsize=11)
cp=T[T.level.isin(["crowd_primary","crowd_bright"])].copy()
labels=list(cp.group); vals=cp.A02_mean_nJy.to_numpy(float); errs=cp.A02_mean_sigma.to_numpy(float)
y=np.arange(len(cp))
axs[1].errorbar(vals,y,xerr=errs,fmt="o",capsize=3,ms=4,color="#257de0")
axs[1].set_yticks(y); axs[1].set_yticklabels([("%s:%s"%(r.level.replace("crowd_",""),r.group)) for r in cp.itertuples()],fontsize=8)
axs[1].axvline(0,color="k",lw=0.8); axs[1].set_xlabel("mean A02 (nJy)"); axs[1].set_title("Crowding splits (primary, plus bright symclean pair): A02 mean +/- bootstrap sigma")
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial
fig,ax=plt.subplots(figsize=(8,4.6))
rr=RAD[RAD.level=="overall"]
for smp,lab,col in (("primary","primary signal mean","#257de0"),("bright","bright signal mean","#c0392b"),("nullpop","nullpop signal mean","#888888")):
    q=rr[rr["sample"]==smp].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_mean,marker="o",label=lab,color=col)
q=rr[rr["sample"]=="primary"].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_mean,marker="s",ls="--",label="primary control stack",color="#e07b39")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profiles of bulge 1054 lag-1 template maps"); ax.legend(fontsize=8); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
