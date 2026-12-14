import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1061/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def k_mean(lag,smp): return "lag%d|overall|all_%s|%s|signal_raw"%(lag,smp,smp)
def k_med(lag,smp): return "lag%d|overall|all_%s|%s|signal_median"%(lag,smp,smp)
panels=[(M[k_mean(2,"primary")],"lag2 primary pooled MEAN\nsat AB16-18 (headline)"),
        (MM[k_med(2,"primary")],"lag2 primary pooled MEDIAN\n(diagnostic)"),
        (M[k_mean(2,"nullpop")],"lag2 null pooled MEAN\nunsat AB19-21"),
        (M[k_mean(2,"bright")],"lag2 bright pooled MEAN\nsat AB<16"),
        (M[k_mean(3,"primary")],"lag3 primary pooled MEAN\nsat AB16-18 (headline)"),
        (MM[k_med(3,"primary")],"lag3 primary pooled MEDIAN\n(diagnostic)"),
        (M[k_mean(3,"nullpop")],"lag3 null pooled MEAN\nunsat AB19-21"),
        (M[k_mean(3,"bright")],"lag3 bright pooled MEAN\nsat AB<16")]
vmax=float(np.nanmax(crop(MM[k_med(2,"primary")])))
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
vmax*=1.3
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Lag-2 (top) and lag-3 (bottom) latent template maps, program 1061 Sample A (centre minus shifted-control stacks)",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector by lag
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[T.level=="det_pooled"].copy()
for lag,col,off in ((2,"#257de0",0.18),(3,"#d95f02",-0.18)):
    q=dp[(dp.lag==lag)&(dp["sample"]=="primary")&(dp.measured)].sort_values("group")
    if len(q):
        xs=np.array([int(g[3:]) for g in q.group])+off
        axs[0].errorbar(xs,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt="o-",color=col,capsize=2,ms=4,label="lag%d primary sat AB16-18"%lag)
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend()
axs[0].set_title("Per-detector lag-2/lag-3 latent template amplitude, program 1061 Sample A (measured groups only)")
for lag,smp,lab,col,mk,off in ((2,"primary","lag2 primary","#257de0","o",0.36),(2,"bright","lag2 bright sat AB<16","#1a9850","D",0.12),(2,"nullpop","lag2 null unsat AB19-21","#888888","s",-0.12),(3,"primary","lag3 primary","#d95f02","o",-0.36)):
    qq=dp[(dp.lag==lag)&(dp["sample"]==smp)&(dp.measured)].sort_values("group")
    if len(qq):
        xs=np.array([int(g[3:]) for g in qq.group])+off
        axs[1].errorbar(xs,qq.A02_raw_nJy,yerr=qq.A02_raw_sigma,fmt=mk+"-",label=lab,color=col,capsize=2,ms=4)
MD=pd.read_csv(W+"median_table.csv")
for lag,col in ((2,"#257de0"),(3,"#d95f02")):
    qqm=MD[(MD.lag==lag)&(MD.level=="det_pooled")&(MD["sample"]=="primary")].sort_values("group")
    if len(qqm):
        off=0.36 if lag==2 else -0.36
        axs[1].plot(np.array([int(g[3:]) for g in qqm.group])+off,qqm.median_stack_A02_raw,marker="x",ls="none",color=col,ms=7,mew=1.6,label="lag%d primary median-stack"%lag)
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend(fontsize=8)
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial pooled by lag
fig,ax=plt.subplots(figsize=(10,5.2))
def rad(lag,smp,col,lab,ls="-",mk="o"):
    q=RAD[(RAD.lag==lag)&(RAD.level=="overall")&(RAD.group=="all_%s"%smp)&(RAD["sample"]==smp)].sort_values("rlo")
    if len(q): ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker=mk,color=col,label=lab,ls=ls,ms=4)
rad(2,"primary","#257de0","lag2 primary mean sat AB16-18")
rad(3,"primary","#d95f02","lag3 primary mean sat AB16-18")
rad(2,"bright","#1a9850","lag2 bright mean sat AB<16")
rad(2,"nullpop","#888888","lag2 null mean unsat AB19-21")
rad(3,"nullpop","#888888","lag3 null mean unsat AB19-21",ls="--")
q=RAD[(RAD.lag==2)&(RAD.level=="overall")&(RAD.group=="all_primary")&(RAD["sample"]=="primary")].sort_values("rlo")
if len(q): ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="s",color="#257de0",label="lag2 primary control stack",ls="--",ms=4)
yy,xx=np.mgrid[-20:21,-20:21]; RRm=np.hypot(xx,yy)
for lag,col in ((2,"#257de0"),(3,"#d95f02")):
    if k_med(lag,"primary") in MM:
        mp=MM[k_med(lag,"primary")]; prof=[]; cen=[]
        for lo,hi in [(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]:
            m=(RRm>=lo)&(RRm<hi); prof.append(float(np.nanmean(mp[m]))); cen.append((lo+hi)/2)
        ax.plot(cen,prof,marker="^",color=col,label="lag%d primary median-stack profile"%lag,ls=":",ms=5)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.legend(fontsize=8)
ax.set_title("Pooled radial profiles, program 1061 lag-2 and lag-3 templates\n(solid = mean stack, dotted triangles = median stack)")
fig.tight_layout(); save(fig,"fig3_radial.png")
print("figs done")
