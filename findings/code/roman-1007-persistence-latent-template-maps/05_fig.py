import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_1007persistencemap/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
M=np.load(W+"template_maps.npz")
def save(fig,name):
    for dpi in (170,140,115,95):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def k(batch,smp,kind="signal_raw",level="overall",grp="all"): return M["%s|%s|%s|%s|%s"%(batch,level,grp,smp,kind)]
panels=[(k("A","primary"),"A primary MEAN\nsat AB16-18 (headline)"),
        (k("A","primary","signal_median"),"A primary MEDIAN\n(diagnostic)"),
        (k("A","bright"),"A bright MEAN\nsat AB<16"),
        (k("A","nullpop"),"A null MEAN\nunsat AB19-21"),
        (k("A","primary",level="crowd",grp="symclean"),"A primary symclean MEAN"),
        (k("C","primary"),"C primary MEAN\ncross-filter lag-1"),
        (k("C","primary","signal_median"),"C primary MEDIAN"),
        (k("C","bright"),"C bright MEAN")]
prim026=k("A","primary")
vmax=float(np.nanmax(prim026[18:23,18:23]))*3.0
if not np.isfinite(vmax) or vmax<=0: vmax=40.0
fig=plt.figure(figsize=(11,6.4)); gs=fig.add_gridspec(2,5,width_ratios=[1]*4+[0.06])
for i,(mp,lab) in enumerate(panels):
    ax=fig.add_subplot(gs[i//4,i%4])
    im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-0.35*vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
    ax.set_title(lab,fontsize=9); ax.set_xlabel("dx (px)")
    if i%4==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Program 1007 lag-1 latent template maps (centre stack minus shifted-control stack)",fontsize=10)
fig.tight_layout(); save(fig,"fig1_maps.png")
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
dp=T[(T.level=="det_pooled")&(T.batch=="A")].copy()
q=dp[dp["sample"]=="primary"].sort_values("group")
x=np.array([int(g[3:]) for g in q.group])
axs[0].errorbar(x,q.A02_norm_frac*1e5,yerr=q.A02_norm_sigma*1e5,fmt="o-",color="#257de0",capsize=2,ms=4,label="A primary sat AB16-18")
axs[0].axhline(0,color="k",lw=0.8); axs[0].set_ylabel("A02 norm (1e-5 of pred kron)"); axs[0].legend(); axs[0].set_title("Per-detector lag-1 latent template amplitude, Sample A pooled over filters/sequences")
for smp,lab,col,mk,off in (("primary","primary sat AB16-18","#257de0","o",0.12),("bright","bright sat AB<16","#c0392b","^",0.0),("nullpop","null unsat AB19-21","#888888","s",-0.12)):
    qq=dp[dp["sample"]==smp].sort_values("group")
    axs[1].errorbar(x+off,qq.A02_raw_nJy,yerr=qq.A02_raw_sigma,fmt=mk+"-",label=lab,color=col,capsize=2,ms=4)
axs[1].axhline(0,color="k",lw=0.8); axs[1].set_ylabel("A02 raw (nJy)"); axs[1].set_xlabel("detector"); axs[1].set_xticks(range(1,19)); axs[1].legend()
fig.tight_layout(); save(fig,"fig2_detectors.png")
fig,ax=plt.subplots(figsize=(8,4.6))
rr=RAD[RAD.level=="overall"]
for batch,smp,lab,col,ls in (("A","primary","A primary signal","#257de0","-"),("A","bright","A bright signal","#c0392b","-"),("A","nullpop","A null signal","#888888","-"),("C","primary","C primary signal","#257de0","--")):
    q=rr[(rr.batch==batch)&(rr["sample"]==smp)].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.signal_raw,marker="o",ls=ls,label=lab,color=col)
q=rr[(rr.batch=="A")&(rr["sample"]=="primary")].sort_values("rlo"); ax.plot((q.rlo+q.rhi)/2,q.ctrl_raw,marker="s",ls="--",label="A primary control stack",color="#e07b39")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("radius (px)"); ax.set_ylabel("mean nJy / pixel"); ax.set_title("Pooled radial profiles of program 1007 lag-1 template maps"); ax.legend(); ax.set_xlim(0,17)
fig.tight_layout(); save(fig,"fig3_radial.png")
print("done")
