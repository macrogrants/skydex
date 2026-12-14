import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapskep/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table_lag9.csv"); RAD=pd.read_csv(W+"radial_table_lag9.csv"); MD=pd.read_csv(W+"median_table_lag9.csv")
M=np.load(W+"template_maps_lag9.npz"); MM=np.load(W+"median_maps_lag9.npz")
# quoted lag-1..8 primary median profiles (read-only references, not re-measured);
# each is included only if its product is present on disk at figure time (stated in title/caption).
QUOTED=[(1,"muse_keppersistencemap/median_maps.npz"),
        (2,"muse_lag2mapskep/median_maps_lag2.npz"),
        (3,"muse_lag2mapskep/median_maps_lag3.npz"),
        (4,"muse_lag4mapskep/median_maps_lag4.npz"),
        (5,"muse_lag5mapskep/median_maps_lag5.npz"),
        (6,"muse_lag6mapskep/median_maps_lag6.npz"),
        (7,"muse_lag7mapskep/median_maps_lag7.npz"),
        (8,"muse_lag8mapskep/median_maps_lag8.npz")]
quoted_maps={}
for lag,rel in QUOTED:
    p=ROOT+"/work/"+rel
    if os.path.exists(p):
        try:
            z=np.load(p)
            if "overall|all_primary|primary|signal_median" in z: quoted_maps[lag]=z
        except Exception as e:
            print("quoted lag%d load failed"%lag, repr(e)[:120])
print("quoted lag median maps present:",sorted(quoted_maps))
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def k_mean(smp): return "overall|all_%s|%s|signal_raw"%(smp,smp)
def k_med(smp): return "overall|all_%s|%s|signal_median"%(smp,smp)
panels=[(M[k_mean("primary")],"lag9 primary MEAN\nsat AB15-17 (headline)"),
        (MM[k_med("primary")],"lag9 primary MEDIAN\n(diagnostic)"),
        (MM[k_med("nullpop")],"lag9 null MEDIAN\nunsat AB19-21"),
        (MM[k_med("bright")],"lag9 bright MEDIAN\nsat AB<15")]
vmax=float(np.nanmax(crop(MM[k_med("primary")])))
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
vmax*=1.3
fig=plt.figure(figsize=(11,3.4)); gs=fig.add_gridspec(1,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[0,i])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[0,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Lag-9 latent template maps, Kepler tile 1087 F146 (centre stack minus shifted-control stack), saturated AB15-17 primary",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector lag9 primary
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
q=T[(T.level=="det_pooled")&(T["sample"]=="primary")].sort_values("group")
xp=np.array([int(g[3:]) for g in q.group])
axs[0].errorbar(xp,q.A02_raw_nJy,yerr=q.A02_raw_sigma,fmt="o-",color="#9467bd",capsize=2,ms=4,label="lag9 primary mean stack")
qm=MD[(MD.level=="det_pooled")&(MD["sample"]=="primary")].sort_values("group")
if len(qm)==len(q): axs[0].plot(xp,qm.median_stack_A02_raw,marker="x",ls="none",color="#9467bd",ms=7,mew=1.6,label="lag9 primary median-stack")
axs[1].errorbar(xp,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt="o-",color="#9467bd",capsize=2,ms=4,label="lag9 primary normalised")
for ax in axs: ax.axhline(0,color="k",lw=0.8)
axs[0].set_ylabel("A02 raw (nJy)"); axs[0].legend(fontsize=8); axs[0].set_title("Per-detector lag-9 latent template amplitude, Kepler tile 1087 F146 (pooled over quads)")
axs[1].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend(fontsize=8)
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial lag9 + quoted lag1..8 if present
fig,ax=plt.subplots(figsize=(10,5.4))
yy,xx=np.mgrid[-20:21,-20:21]; RRm=np.hypot(xx,yy)
BINS=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]; cen=[(lo+hi)/2 for lo,hi in BINS]
def prof(mp): return [float(np.nanmean(mp[(RRm>=lo)&(RRm<hi)])) for lo,hi in BINS]
for smp,lab in (("primary","lag9 primary median"),("bright","lag9 bright median"),("nullpop","lag9 null median")):
    ax.plot(cen,prof(MM[k_med(smp)]),marker="^",color="#9467bd",label=lab,ls=":",ms=5)
qq=RAD[(RAD.level=="overall")&(RAD.group=="all_primary")&(RAD["sample"]=="primary")].sort_values("rlo")
if len(qq): ax.plot((qq.rlo+qq.rhi)/2,qq.signal_raw,marker="o",color="#9467bd",label="lag9 primary mean profile",ls="-",ms=4)
qstyles={1:("s","#888888"),2:("v","#257de0"),3:("D","#d95f02"),4:("P","#2ca02c"),5:("X","#e377c2"),6:("*","#9467bd"),7:("h","#8c564b"),8:("+","#17becf")}
for lag in sorted(quoted_maps):
    mk,cl=qstyles.get(lag,("o","k"))
    ax.plot(cen,prof(quoted_maps[lag]["overall|all_primary|primary|signal_median"]),marker=mk,color=cl,label="lag%d primary median (quoted)"%lag,ls="--",ms=4)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.legend(fontsize=8)
qlab=",".join(str(l) for l in sorted(quoted_maps)) or "none"
ax.set_title("Pooled radial profiles, Kepler tile 1087 lag-9 template\n(dotted = lag9 median, solid = lag9 primary mean, dashed = quoted lags %s primary median)"%qlab)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("figs done; quoted lags present:",sorted(quoted_maps))
