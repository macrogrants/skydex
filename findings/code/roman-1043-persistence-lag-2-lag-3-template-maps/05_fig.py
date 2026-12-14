import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1043/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz"); MM=np.load(W+"median_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def mk(lag,ts,smp):
    k="overall|all|%s|%s|lag%d|signal_raw"%(smp,ts,lag); return M[k] if k in M else np.full((41,41),np.nan)
def mkmed(lag,ts,smp):
    k="overall|all|%s|%s|lag%d|signal_median"%(smp,ts,lag); return MM[k] if k in MM else np.full((41,41),np.nan)
panels=[(mk(2,"A","primary"),"A lag2 primary MEAN\nsat AB<16 (headline)"),
        (mkmed(2,"A","primary"),"A lag2 primary MEDIAN\n(diagnostic)"),
        (mk(2,"A","nullpop"),"A lag2 nullpop MEAN\nunsat AB19-21"),
        (mk(3,"A","primary"),"A lag3 primary MEAN\nsat AB<16"),
        (mkmed(3,"A","primary"),"A lag3 primary MEDIAN\n(diagnostic)"),
        (mk(3,"A","nullpop"),"A lag3 nullpop MEAN\nunsat AB19-21"),
        (mk(2,"B","primary"),"B lag2 primary MEAN\nsat AB<16, days lag"),
        (mk(3,"B","primary"),"B lag3 primary MEAN\nsat AB<16, days lag")]
# common scale from Sample-A lag-2 primary median-map peak (mean-map hot pixels would saturate it)
vmax=float(max(np.nanmax(crop(mkmed(2,"A","primary"))),3.0))
fig=plt.figure(figsize=(13,7.2)); gs=fig.add_gridspec(2,5,width_ratios=[1,1,1,1,0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Program 1043 tile-step lag-2/lag-3 latent template maps (centre stack minus shifted-control stack)",fontsize=10)
fig.tight_layout(); save(fig,"fig1_maps.png")
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[T.level=="det_pooled"].copy()
x=np.arange(1,19); order=["wfi%02d"%i for i in range(1,19)]
def series(lag,ts,smp):
    q=dp[(dp.lag==lag)&(dp.tilesamp==ts)&(dp["sample"]==smp)].set_index("group").reindex(order)
    return q
for lag,ts,smp,lab,col,mk_,off in (
    (2,"A","primary","A lag2 primary sat AB<16","#257de0","o",0.18),
    (3,"A","primary","A lag3 primary sat AB<16","#257de0","o",-0.18),
    (2,"A","nullpop","A lag2 null unsat AB19-21","#888888","^",0.0),
    (2,"B","primary","B lag2 primary (days lag)","#e07b39","v",0.18),
    (3,"B","primary","B lag3 primary (days lag)","#e07b39","v",-0.18)):
    q=series(lag,ts,smp)
    axs[0].errorbar(x+off,q.A02_raw_nJy.to_numpy(float),yerr=q.A02_raw_sigma.to_numpy(float),fmt=mk_+"-",label=lab,color=col,capsize=2,ms=4)
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 raw (nJy)"); axs[0].set_title("Per-detector lag-2/lag-3 latent template amplitude (mean stack, bootstrap 1 sigma)")
axs[0].legend(fontsize=8,ncol=2); axs[0].set_ylim(-160,180); axs[0].text(0.99,0.03,"axis clipped; full values in tables",transform=axs[0].transAxes,fontsize=8,ha="right")
for lag,ts,lab,col,off in ((2,"A","A lag2 primary","#257de0",0.18),(3,"A","A lag3 primary","#257de0",-0.18),(2,"B","B lag2 primary (days)","#e07b39",0.18),(3,"B","B lag3 primary (days)","#e07b39",-0.18)):
    q=series(lag,ts,"primary")
    axs[1].errorbar(x+off,q.A02_norm_frac.to_numpy(float)*1e6,yerr=q.A02_norm_sigma.to_numpy(float)*1e6,fmt="o-",color=col,capsize=2,ms=4,label=lab+" A02 / pred psf_flux")
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 norm (1e-6 of pred psf)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend(fontsize=8,ncol=2); axs[1].set_ylim(-125,135)
fig.tight_layout(); save(fig,"fig2_detectors.png")
fig,ax=plt.subplots(figsize=(8,4.6))
rr=RAD[RAD.level=="overall"]
for lag,ts,smp,lab,col in ((2,"A","primary","A lag2 primary signal","#257de0"),(3,"A","primary","A lag3 primary signal","#08306b"),
                            (2,"A","nullpop","A lag2 null signal","#888888"),(2,"B","primary","B lag2 primary signal","#e07b39"),
                            (3,"B","primary","B lag3 primary signal","#b35a1b")):
    q=rr[(rr.lag==lag)&(rr.tilesamp==ts)&(rr["sample"]==smp)].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",label=lab,color=col)
q=rr[(rr.lag==2)&(rr.tilesamp=="A")&(rr["sample"]=="primary")].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="s",ls="--",label="A lag2 primary control stack",color="#257de0")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profiles of program 1043 lag-2/lag-3 template maps"); ax.legend(fontsize=8); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
