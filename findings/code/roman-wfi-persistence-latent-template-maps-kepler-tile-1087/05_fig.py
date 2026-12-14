import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_keppersistencemap/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def k_mean(smp): return "overall|all_%s|%s|signal_raw"%(smp,smp)
def k_med(smp): return "overall|all_%s|%s|signal_median"%(smp,smp)
primd=T[(T.level=="det_pooled")&(T["sample"]=="primary")&(T.measured)].sort_values("n_centre_valid",ascending=False).head(4)
panels=[(M[k_mean("primary")],"primary pooled MEAN\nsat AB15-17 (headline)"),
        (MM[k_med("primary")],"primary pooled MEDIAN\n(diagnostic)"),
        (M[k_mean("nullpop")],"null pooled MEAN\nunsat AB19-21"),
        (M[k_mean("bright")],"bright pooled MEAN\nsat AB<15")]
for r in primd.itertuples():
    k="det_pooled|%s|primary|signal_median"%r.group
    if k in MM: panels.append((MM[k],"%s median map\nn=%d"%(r.group,int(r.n_centre_valid))))
vmax=float(np.nanmax(crop(MM[k_med("primary")])))
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
vmax*=1.3  # scale set by pooled median map; mean panels saturate where single outlier stamps dominate (see entry)
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
for j in range(len(panels),8):
    ax=fig.add_subplot(gs[j//4,j%4]); ax.axis("off")
fig.suptitle("Lag-1 latent template maps, Kepler tile 1087 F146 (centre stack minus shifted-control stack), saturated AB15-17 primary",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[T.level=="det_pooled"].copy()
xp=np.array([int(g[3:]) for g in dp[dp["sample"]=="primary"].sort_values("group").group])
q=dp[dp["sample"]=="primary"].sort_values("group")
axs[0].errorbar(xp,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt="o-",color="#257de0",capsize=2,ms=4,label="primary sat AB15-17")
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend(); axs[0].set_title("Per-detector lag-1 latent template amplitude, Kepler tile 1087 F146 (pooled over quads)")
for smp,lab,col,mk,off in (("primary","primary sat AB15-17","#257de0","o",0.18),("bright","bright sat AB<15","#d95f02","D",0.0),("nullpop","null unsat AB19-21","#888888","s",-0.18)):
    qq=dp[dp["sample"]==smp].sort_values("group")
    xs=np.array([int(g[3:]) for g in qq.group])+off
    axs[1].errorbar(xs,qq.A02_raw_nJy,yerr=qq.A02_raw_sigma,fmt=mk+"-",label=lab,color=col,capsize=2,ms=4)
MD=pd.read_csv(W+"median_table.csv")
qqm=MD[(MD.level=="det_pooled")&(MD["sample"]=="primary")].sort_values("group")
axs[1].plot(np.array([int(g[3:]) for g in qqm.group])+0.18,qqm.median_stack_A02_raw,marker="x",ls="none",color="#257de0",ms=7,mew=1.6,label="primary median-stack diagnostic")
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend()
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial
fig,ax=plt.subplots(figsize=(10,5.2))
def rad(level,group,smp,col,lab,ls="-"):
    q=RAD[(RAD.level==level)&(RAD.group==group)&(RAD["sample"]==smp)].sort_values("rlo")
    if len(q): ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",color=col,label=lab,ls=ls,ms=4)
rad("overall","all_primary","primary","#257de0","primary signal sat AB15-17")
rad("overall","all_bright","bright","#d95f02","bright signal sat AB<15")
rad("overall","all_nullpop","nullpop","#888888","null signal unsat AB19-21")
q=RAD[(RAD.level=="overall")&(RAD.group=="all_primary")&(RAD["sample"]=="primary")].sort_values("rlo")
if len(q): ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="s",color="#257de0",label="primary control stack",ls="--",ms=4)
yy,xx=np.mgrid[-20:21,-20:21]; RRm=np.hypot(xx,yy)
for smp,col,lab in (("primary","#257de0","primary median-stack profile"),("bright","#d95f02","bright median-stack profile"),("nullpop","#888888","null median-stack profile")):
    mp=MM[k_med(smp)]; prof=[]; cen=[]
    for lo,hi in [(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]:
        m=(RRm>=lo)&(RRm<hi); prof.append(float(np.nanmean(mp[m]))); cen.append((lo+hi)/2)
    ax.plot(cen,prof,marker="^",color=col,label=lab,ls=":",ms=5)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.legend(fontsize=8); ax.set_title("Pooled radial profiles, Kepler tile 1087 lag-1 templates\n(solid/dashed = mean stack, dotted triangles = median stack)")
fig.tight_layout(); save(fig,"fig3_radial.png")
print("figs done")
