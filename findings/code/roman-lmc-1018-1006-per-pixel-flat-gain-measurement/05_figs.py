"""muse_lmcflatpix 05_figs: figures from groups/bands tables + exemplar crops.
Sizes checked/printed; aim <=150KB each (dpi tuned in code)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
g=pd.read_csv("work/muse_lmcflatpix/groups.csv")
meas=g[g.measurable==True].copy()
meas["A_sh_med"]=(meas.A_sh1+meas.A_sh2)/2
meas["var_ratio"]=meas.cov_split/np.maximum(meas.cov_roll_med,meas.sigma_cov)
out="work/muse_lmcflatpix"
# fig1 gain crops
ex=[(1006,"F146","wfi07"),(1018,"F146","wfi07"),(1006,"F062","wfi01")]
fig,axes=plt.subplots(3,3,figsize=(7,5.25))
for i,(prog,filt,det) in enumerate(ex):
    p=f"{out}/crops/exemplar_{prog}_{filt}_{det}.npz"
    if not os.path.exists(p): continue
    z=np.load(p); F=z["F"][448:576,448:576]; E=z["E"][448:576,448:576]; L=z["L"][448:576,448:576]
    row=g[(g.prog==prog)&(g.filt==filt)&(g.det==det)]
    lab=f"{prog} {filt} {det}"
    if len(row): lab+=f" Ar={row.iloc[0].A_repro:.3f}"
    for j,(arr,title) in enumerate(((F,"full"),(E,"early"),(L,"late"))):
        ax=axes[i,j]; vmin,vmax=np.nanpercentile(arr,[2,98])
        ax.imshow(arr,cmap="RdBu_r",vmin=-vmax,vmax=vmax); ax.set_title(f"{title}\n{lab}",fontsize=7); ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(f"{out}/fig_gain_crops.png",dpi=48); plt.close(fig)
# fig2 summary scatter
fig,axes=plt.subplots(1,3,figsize=(12,4))
for prog,col in ((1006,"#2471a3"),(1018,"#c0392b")):
    mm=meas[meas.prog==prog]
    axes[0].scatter(mm.A_sh_med*1000,mm.A_pix*1000,s=14,c=col,label=str(prog),alpha=0.8)
axes[0].plot([0,meas.A_pix.quantile(0.99)*1000],[0,meas.A_pix.quantile(0.99)*1000],"k--",lw=1)
axes[0].set_xlabel("shuffle roll RMS A_sh x1e3"); axes[0].set_ylabel("high-pass A_pix x1e3"); axes[0].set_title("A: amplitude vs shuffle floor"); axes[0].legend()
for prog,col in ((1006,"#2471a3"),(1018,"#c0392b")):
    mm=meas[meas.prog==prog]
    axes[1].scatter(mm.floor_amp*1000,mm.A_repro*1000,s=14,c=col,label=str(prog),alpha=0.8)
xx=np.linspace(0,max(meas.floor_amp.max()*1.05,1e-9),10)*1000
axes[1].plot(xx,xx*np.sqrt(10),"k--",lw=1,label="gate1 (var x10)")
axes[1].set_xlabel("floor amplitude x1e3"); axes[1].set_ylabel("A_repro x1e3"); axes[1].set_title("B: reproducible amplitude vs floor"); axes[1].legend(fontsize=7)
for prog,col in ((1006,"#2471a3"),(1018,"#c0392b")):
    mm=meas[meas.prog==prog]; axes[2].scatter(mm.r_split,mm.A_repro*1000,s=14,c=col,label=str(prog),alpha=0.8)
axes[2].axhline(0,color="k",lw=1); axes[2].set_xlabel("r_split (pixel)"); axes[2].set_ylabel("A_repro x1e3"); axes[2].set_title("C: split-half r vs reproducible amplitude"); axes[2].legend()
fig.tight_layout(); fig.savefig(f"{out}/fig_summary.png",dpi=80); plt.close(fig)
# fig3 bands + planted
b=pd.read_csv("work/muse_lmcflatpix/bands.csv")
tile=b[b.band_type=="tile"]
fig,axes=plt.subplots(1,3,figsize=(12,4))
tm=tile.groupby(["prog","filt","det"]).r.median()
axes[0].hist(tm.values,bins=30,color="#2471a3"); axes[0].set_xlabel("median tile-band r_split"); axes[0].set_ylabel("groups"); axes[0].set_title("A: tile-band reproducibility")
axes[1].hist(tile.r.values,bins=40,color="#7d3c98"); axes[1].set_xlabel("tile-band r"); axes[1].set_ylabel("tiles"); axes[1].set_title("B: per-tile r distribution")
axes[2].hist(tile.A_repro.values*1000,bins=40,color="#c0392b"); axes[2].set_xlabel("tile-band A_repro x1e3"); axes[2].set_ylabel("tiles"); axes[2].set_title("C: per-tile reproducible amplitude")
fig.tight_layout(); fig.savefig(f"{out}/fig_bands.png",dpi=60); plt.close(fig)
# fig4 planted recovery maps
try:
    z=np.load(f"{out}/planted_maps.npz"); P=z["P"][384:512,384:512]; D=z["D"][384:512,384:512]
    fig,axes=plt.subplots(1,3,figsize=(8,2.6))
    for ax,arr,t in zip(axes,(P,D,D-P),("planted P","recovered D","D-P")):
        vm=np.nanpercentile(np.abs(arr),98) if np.isfinite(arr).any() else 1
        ax.imshow(arr,cmap="RdBu_r",vmin=-vm,vmax=vm); ax.set_title(t,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
        sc=ax.scatter([],[]); 
    # subsample scatter inset as text panel replaced: use fig text
    fig.suptitle("Planted per-pixel gain recovery, central crop (1006 F146 wfi07)",fontsize=10)
    fig.tight_layout(); fig.savefig(f"{out}/fig_planted.png",dpi=50); plt.close(fig)
except Exception as e:
    print("planted fig skipped",e)
for fn in ("fig_gain_crops.png","fig_summary.png","fig_bands.png","fig_planted.png"):
    p=f"{out}/{fn}"
    if os.path.exists(p): print(fn,os.path.getsize(p))
