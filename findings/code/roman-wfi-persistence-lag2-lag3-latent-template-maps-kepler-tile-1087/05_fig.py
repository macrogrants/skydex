import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapskep/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T={lag:pd.read_csv(W+"templates_table_lag%d.csv"%lag) for lag in (2,3)}
RAD={lag:pd.read_csv(W+"radial_table_lag%d.csv"%lag) for lag in (2,3)}
MD={lag:pd.read_csv(W+"median_table_lag%d.csv"%lag) for lag in (2,3)}
M={lag:np.load(W+"template_maps_lag%d.npz"%lag) for lag in (2,3)}
MM={lag:np.load(W+"median_maps_lag%d.npz"%lag) for lag in (2,3)}
# quoted lag-1 primary median profile (read-only reference, not re-measured)
MM1=np.load(ROOT+"/work/muse_keppersistencemap/median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def k_mean(lag,smp): return "overall|all_%s|%s|signal_raw"%(smp,smp)
def k_med(lag,smp): return "overall|all_%s|%s|signal_median"%(smp,smp)
# FIG1 maps: rows = lag2, lag3; cols = primary mean, primary median, null median, bright median
panels=[]
for lag in (2,3):
    panels.append((lag,M[lag][k_mean(lag,"primary")],"lag%d primary MEAN\nsat AB15-17 (headline)"%lag))
    panels.append((lag,MM[lag][k_med(lag,"primary")],"lag%d primary MEDIAN\n(diagnostic)"%lag))
    panels.append((lag,MM[lag][k_med(lag,"nullpop")],"lag%d null MEDIAN\nunsat AB19-21"%lag))
    panels.append((lag,MM[lag][k_med(lag,"bright")],"lag%d bright MEDIAN\nsat AB<15"%lag))
vmax=0.0
for lag in (2,3):
    v=float(np.nanmax(crop(MM[lag][k_med(lag,"primary")])))
    if np.isfinite(v): vmax=max(vmax,v)
if vmax<=0: vmax=1.0
vmax*=1.3  # scale set by pooled primary median maps; mean panels saturate where single-stamp outliers dominate
fig=plt.figure(figsize=(11,6.8)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(lag,mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Lag-2/lag-3 latent template maps, Kepler tile 1087 F146 (centre stack minus shifted-control stack), saturated AB15-17 primary",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector: top raw mean A02 lag2 vs lag3 with median markers; bottom normalised primary
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
for lag,col,mk in ((2,"#257de0","o"),(3,"#d95f02","D")):
    q=T[lag][(T[lag].level=="det_pooled")&(T[lag]["sample"]=="primary")].sort_values("group")
    xp=np.array([int(g[3:]) for g in q.group])+(0.18 if lag==2 else -0.18)
    axs[0].errorbar(xp,q.A02_raw_nJy,yerr=q.A02_raw_sigma,fmt=mk+"-",color=col,capsize=2,ms=4,label="lag%d primary mean stack"%lag)
    qm=MD[lag][(MD[lag].level=="det_pooled")&(MD[lag]["sample"]=="primary")].sort_values("group")
    if len(qm)==len(q): axs[0].plot(xp,qm.median_stack_A02_raw,marker="x",ls="none",color=col,ms=7,mew=1.6,label="lag%d primary median-stack"%lag)
    axs[1].errorbar(xp,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt=mk+"-",color=col,capsize=2,ms=4,label="lag%d primary normalised"%lag)
for ax in axs: ax.axhline(0,color="k",lw=0.8)
axs[0].set_ylabel("A02 raw (nJy)"); axs[0].legend(fontsize=8); axs[0].set_title("Per-detector lag-2/lag-3 latent template amplitude, Kepler tile 1087 F146 (pooled over quads)")
axs[1].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend(fontsize=8)
fig.tight_layout(); save(fig,"fig2_detectors.png")
# FIG3 radial per lag + quoted lag1 median reference
fig,ax=plt.subplots(figsize=(10,5.4))
yy,xx=np.mgrid[-20:21,-20:21]; RRm=np.hypot(xx,yy)
BINS=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]; cen=[(lo+hi)/2 for lo,hi in BINS]
for lag,col in ((2,"#257de0"),(3,"#d95f02")):
    for smp,lab,ls,mk in (("primary","lag%d primary median"%lag,":","^"),("bright","lag%d bright median"%lag,":","^"),("nullpop","lag%d null median"%lag,":","^")):
        mp=MM[lag][k_med(lag,smp)]; prof=[float(np.nanmean(mp[(RRm>=lo)&(RRm<hi)])) for lo,hi in BINS]
        ax.plot(cen,prof,marker=mk,color=col,label=lab,ls=ls,ms=5)
    q=RAD[lag][(RAD[lag].level=="overall")&(RAD[lag].group=="all_primary")&(RAD[lag]["sample"]=="primary")].sort_values("rlo")
    if len(q): ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",color=col,label="lag%d primary mean profile"%lag,ls="-",ms=4)
mp1=MM1["overall|all_primary|primary|signal_median"]
prof1=[float(np.nanmean(mp1[(RRm>=lo)&(RRm<hi)])) for lo,hi in BINS]
ax.plot(cen,prof1,marker="s",color="#888888",label="lag1 primary median (quoted, lag-1 map task)",ls="--",ms=4)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.legend(fontsize=8)
ax.set_title("Pooled radial profiles, Kepler tile 1087 lag-2/lag-3 templates\n(dotted triangles = median stack, solid = primary mean stack, dashed grey = quoted lag-1 median)")
fig.tight_layout(); save(fig,"fig3_radial.png")
print("figs done")
