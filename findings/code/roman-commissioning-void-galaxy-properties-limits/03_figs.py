import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Figures for muse_voidgal (RULES.md frozen 2026-12-13). Views are checked by the agent."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import os as _os
_os.makedirs("work/muse_voidgal/figs",exist_ok=True)
def save(fig,name):
    fig.tight_layout(); fig.savefig(f"work/muse_voidgal/figs/{name}.png",dpi=110); plt.close(fig)
    im=Image.open(f"work/muse_voidgal/figs/{name}.png").convert("RGB")
    im.save(f"work/muse_voidgal/figs/{name}.webp",quality=82,method=6)
    print(name, _os.path.getsize(f"work/muse_voidgal/figs/{name}.png"), _os.path.getsize(f"work/muse_voidgal/figs/{name}.webp"),flush=True)

stats=pd.read_csv("work/muse_voidgal/stats.csv")
# Fig1 distributions
fig,axes=plt.subplots(3,3,figsize=(11,8))
for i,prog in enumerate(("1049","1062","1084")):
    df=pd.read_parquet(f"work/muse_voidgal/field_{prog}.parquet")
    searched=df.in_searched.values; inv=df.in_void.values&searched; ctrl=searched&~df.in_void.values
    varmap=[("m158",df.m158.values,"m158"),("C1",df.C1.values,"C1=mshort-m158"),("log10r50",np.log10(np.where(df.r50.values>0,df.r50.values,np.nan)),"log10 r50 [arcsec]")]
    for j,(vn,vals,lab) in enumerate(varmap):
        ax=axes[i,j]; bins=np.linspace(np.nanpercentile(vals[searched],1),np.nanpercentile(vals[searched],99),41)
        ax.hist(vals[inv&np.isfinite(vals)],bins=bins,density=True,alpha=0.55,label=f"void n={(inv&np.isfinite(vals)).sum()}")
        ax.hist(vals[ctrl&np.isfinite(vals)],bins=bins,density=True,alpha=0.45,label=f"control n={(ctrl&np.isfinite(vals)).sum()}")
        ax.set_title(f"{prog} {lab}",fontsize=10); ax.legend(fontsize=8); ax.set_xlabel(lab,fontsize=9)
fig.suptitle("Void-union vs searched-control distributions (normalized histograms)",fontsize=12)
save(fig,"fig_distributions")

# Fig2 forest primary (corrected, amendment A5)
prim=stats[stats.primary==1].copy()
try:
    sc=pd.read_csv("work/muse_voidgal/stats_corrected.csv")
    have_sc=True
except Exception:
    have_sc=False
fig,ax=plt.subplots(figsize=(10,5.5))
labels=[]; ys=[]
for i,(prog,vn) in enumerate([("1049","m158"),("1049","C1"),("1049","log10r50"),("1062","m158"),("1062","C1"),("1062","log10r50"),("1084","m158"),("1084","C1"),("1084","log10r50")]):
    y=-i
    if have_sc:
        r=sc[(sc.prog.astype(str)==str(prog))&(sc.variable==vn)].iloc[0]
        ax.errorbar(r.wstat_diff,y,xerr=1.96*r.perm_sd_corr,fmt="o")
        ax.plot([r.random_q025,r.random_q975],[y,y],color="orange",lw=3,alpha=0.6)
    else:
        r=prim[(prim.prog.astype(str)==str(prog))&(prim.variable==vn)].iloc[0]
        ax.errorbar(r.median_diff,y,xerr=1.96*r.perm_sd,fmt="o")
        ax.plot([r.random_q025,r.random_q975],[y,y],color="orange",lw=3,alpha=0.6)
    labels.append(f"{prog} {vn}"); ys.append(y)
ax.set_yticks(ys); ax.set_yticklabels(labels); ax.axvline(0,color="k",lw=1)
ax.set_xlabel("corrected within-stratum median diff [pt: +-1.96 perm sd; orange: random-aptr 95%]")
ax.set_title("Corrected primary statistics (A5; claim needs corr perm p<0.0056, corr random p<0.05, matched sign)")
save(fig,"fig_forest")

# Fig3 random nulls
trials=pd.read_csv("work/muse_voidgal/random_trials.csv")
fig,axes=plt.subplots(3,3,figsize=(11,8))
for i,prog in enumerate(("1049","1062","1084")):
    for j,vn in enumerate(("m158","C1","log10r50")):
        ax=axes[i,j]; arr=trials[(trials.prog.astype(str)==str(prog))&(trials.variable==vn)]["diff"].values
        r=prim[(prim.prog.astype(str)==str(prog))&(prim.variable==vn)].iloc[0]
        ax.hist(arr,bins=25,alpha=0.7); ax.axvline(r.median_diff,color="red",lw=2,label="real void")
        ax.axvline(np.median(arr),color="k",ls="--",lw=1,label="trial median")
        ax.set_title(f"{prog} {vn}\nreal={r.median_diff:.3f} perm_p={r.perm_p:.3f} rand_p={r.random_p:.3f}",fontsize=9)
        ax.legend(fontsize=8)
fig.suptitle("Original full-diff depth-matched random-aperture nulls (200/field; superseded for claims by A5 -- see forest)",fontsize=11)
save(fig,"fig_random_nulls")
print("DONE 03")
