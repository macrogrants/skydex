import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1007/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); M=np.load(W+"template_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def k(lag,batch,smp,kind="signal_raw",level="overall",grp="all"): return M["lag%d|%s|%s|%s|%s|%s"%(lag,batch,level,grp,smp,kind)]
panels=[(k(2,"A","primary"),"lag2 A primary MEAN\nsat AB16-18 (headline)"),
        (k(2,"A","primary","signal_median"),"lag2 A primary MEDIAN"),
        (k(2,"A","bright"),"lag2 A bright MEAN\nsat AB<16"),
        (k(2,"A","nullpop"),"lag2 A null MEAN\nunsat AB19-21"),
        (k(3,"A","primary"),"lag3 A primary MEAN"),
        (k(3,"A","primary","signal_median"),"lag3 A primary MEDIAN"),
        (k(2,"C","primary"),"lag2 C primary MEAN\ncross-filter"),
        (k(3,"C","primary"),"lag3 C primary MEAN\ncross-filter")]
ref=k(2,"A","primary","signal_median"); vmax=float(np.nanmax(ref[18:23,18:23]))*2.0
if not np.isfinite(vmax) or vmax<=0: vmax=40.0
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Program 1007 lag-2/lag-3 latent template maps (centre stack minus shifted-control stack)",fontsize=10)
fig.tight_layout(); save(fig,"fig1_maps.png")
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[(T.level=="det_pooled")&(T.batch=="A")]
q2=dp[(dp.lag==2)&(dp["sample"]=="primary")].sort_values("group"); q3=dp[(dp.lag==3)&(dp["sample"]=="primary")].sort_values("group")
x=np.array([int(g[3:]) for g in q2.group])
axs[0].errorbar(x,q2.A02_norm_frac*1e5,yerr=q2.A02_norm_sigma*1e5,fmt="o-",color="#257de0",capsize=2,ms=4,label="lag2 A primary")
common=[int(g[3:]) for g in q3.group if g in set(q2.group)]
q3c=q3[q3.group.isin(["wfi%02d"%d for d in common])].sort_values("group")
axs[0].errorbar(np.array(common),q3c.A02_norm_frac*1e5,yerr=q3c.A02_norm_sigma*1e5,fmt="s--",color="#c0392b",capsize=2,ms=4,label="lag3 A primary")
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend(); axs[0].set_title("Per-detector lag-2/lag-3 latent template amplitude, Sample A pooled over filters/sequences")
for lag,smp,lab,col,mk,off,ls in ((2,"primary","lag2 primary","#257de0","o",0.12,"-"),(2,"bright","lag2 bright","#c0392b","^",0.0,"-"),(2,"nullpop","lag2 null","#888888","s",-0.12,"-"),(3,"primary","lag3 primary","#257de0","o",0.12,"--")):
    qq=dp[(dp.lag==lag)&(dp["sample"]==smp)].sort_values("group")
    xx=np.array([int(g[3:]) for g in qq.group])
    axs[1].errorbar(xx+off,qq.A02_raw_nJy,yerr=qq.A02_raw_sigma,fmt=mk+ls,label=lab,color=col,capsize=2,ms=4)
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend()
fig.tight_layout(); save(fig,"fig2_detectors.png")
fig,ax=plt.subplots(figsize=(8,4.6)); rr=RAD[RAD.level=="overall"]
for lag,batch,smp,lab,col,ls in ((2,"A","primary","lag2 A primary","#257de0","-"),(3,"A","primary","lag3 A primary","#257de0","--"),(2,"A","bright","lag2 A bright","#c0392b","-"),(2,"A","nullpop","lag2 A null","#888888","-"),(2,"C","primary","lag2 C primary","#e07b39","-"),(3,"C","primary","lag3 C primary","#e07b39","--")):
    q=rr[(rr.lag==lag)&(rr.batch==batch)&(rr["sample"]==smp)].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",ls=ls,label=lab,color=col)
q=rr[(rr.lag==2)&(rr.batch=="A")&(rr["sample"]=="primary")].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="s",ls=":",label="lag2 A primary control stack",color="k")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profiles of program 1007 lag-2/lag-3 template maps"); ax.legend(loc="upper center",bbox_to_anchor=(0.5,-0.13),ncol=2,fontsize=8); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
