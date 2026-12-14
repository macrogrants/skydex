import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_1043persistencemap/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def overall(ts,smp):
    q=T[(T.level=="overall")&(T.tilesamp==ts)&(T["sample"]==smp)]
    return int(q.n_centre_valid.iloc[0]) if len(q) else 0
panels=[(M["overall|all|primary|A|signal_raw"],"A primary MEAN\nsat AB<16 (headline)"),
        (MM["overall|all|primary|A|signal_median"],"A primary MEDIAN\n(diagnostic)"),
        (M["overall|all|sat1618|A|signal_raw"],"A sat AB16-18 MEAN\n(deep-fields defn)"),
        (M["overall|all|nullpop|A|signal_raw"],"A nullpop MEAN\nunsat AB19-21"),
        (M["overall|all|primary|B|signal_raw"],"B primary MEAN\nsat AB<16, days lag"),
        (MM["overall|all|primary|B|signal_median"],"B primary MEDIAN\n(diagnostic)")]
for mp,lab in panels:
    pass
# presentation amendment 2026-12-14 v2: common scale from the median-map peak (mean-map hot pixels would saturate it)
vmax=float(max(np.nanmax(crop(MM["overall|all|primary|A|signal_median"])),3.0))
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,4,width_ratios=[1,1,1,0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//3,i%3])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%3==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,3]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Program 1043 tile-step lag-1 latent template maps (centre stack minus shifted-control stack)",fontsize=10)
fig.tight_layout(); save(fig,"fig1_maps.png")
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[T.level=="det_pooled"].copy()
x=np.arange(1,19)
order=["wfi%02d"%i for i in range(1,19)]
def series(ts,smp):
    q=dp[(dp.tilesamp==ts)&(dp["sample"]==smp)].set_index("group").reindex(order)
    return q
for smp,lab,col,mk,off in (("primary","A primary sat AB<16","#257de0","o",0.15),("sat1618","A sat AB16-18","#2ca25f","s",0.0),("nullpop","A null unsat AB19-21","#888888","^",-0.15)):
    q=series("A",smp)
    axs[0].errorbar(x+off,q.A02_raw_nJy.to_numpy(float),yerr=q.A02_raw_sigma.to_numpy(float),fmt=mk+"-",label=lab,color=col,capsize=2,ms=4)
q=series("B","primary")
axs[0].errorbar(x,q.A02_raw_nJy.to_numpy(float),yerr=q.A02_raw_sigma.to_numpy(float),fmt="v--",label="B primary (days lag)",color="#e07b39",capsize=2,ms=4)
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 raw (nJy)"); axs[0].set_title("Per-detector lag-1 latent template amplitude (mean stack, bootstrap 1 sigma)")
axs[0].legend(fontsize=8); axs[0].set_ylim(-160,180); axs[0].text(0.99,0.03,"axis clipped; full values in tables",transform=axs[0].transAxes,fontsize=8,ha="right")
# normalised A primary
q=series("A","primary")
axs[1].errorbar(x,q.A02_norm_frac.to_numpy(float)*1e6,yerr=q.A02_norm_sigma.to_numpy(float)*1e6,fmt="o-",color="#257de0",capsize=2,ms=4,label="A primary A02 / pred psf_flux")
q2=series("B","primary")
axs[1].errorbar(x+0.15,q2.A02_norm_frac.to_numpy(float)*1e6,yerr=q2.A02_norm_sigma.to_numpy(float)*1e6,fmt="v--",color="#e07b39",capsize=2,ms=4,label="B primary A02 / pred psf_flux")
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 norm (1e-6 of pred psf)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend(fontsize=8); axs[1].set_ylim(-125,135)
fig.tight_layout(); save(fig,"fig2_detectors.png")
fig,ax=plt.subplots(figsize=(8,4.6))
rr=RAD[RAD.level=="overall"]
for ts,smp,lab,col,ls in (("A","primary","A primary signal","#257de0","-"),("A","nullpop","A null signal","#888888","-"),("B","primary","B primary signal","#e07b39","-")):
    q=rr[(rr.tilesamp==ts)&(rr["sample"]==smp)].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",ls=ls,label=lab,color=col)
q=rr[(rr.tilesamp=="A")&(rr["sample"]=="primary")].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="s",ls="--",label="A primary control stack",color="#257de0")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profiles of program 1043 template maps"); ax.legend(fontsize=8); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
