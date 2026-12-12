"""Figures for review: real vs controls funnel, colour-colour with BB locus, injection recovery."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_carbonstars/figs",exist_ok=True)
F=pd.read_csv("work/muse_carbonstars/funnel_carbon.csv",dtype={"prog":str})
D=pd.read_csv("work/muse_carbonstars/candidates_carbon.csv",dtype={"prog":str})
BB=pd.read_csv("work/muse_carbonstars/blackbody_locus.csv")
# funnel final step per prog
fig,ax=plt.subplots(figsize=(7,3.6))
progs=["1062","1084","1049"]; x=np.arange(3); w=0.25
def final(prog,ctrl):
    g=F[(F.prog==prog)&(F.control==ctrl)]; return float(g.iloc[-1].n) if len(g) else np.nan
def finalsd(prog,ctrl):
    g=F[(F.prog==prog)&(F.control==ctrl)]; v=float(g.iloc[-1].sd) if len(g) and pd.notna(g.iloc[-1].sd) else 0; return v
for i,(ctrl,lab) in enumerate([("real","real"),("colour_shuffle_magmatch_x20","shuffle x20"),("blue_mirror","blue mirror")]):
    vals=[final(p,ctrl) for p in progs]; errs=[finalsd(p,ctrl) for p in progs]
    ax.bar(x+(i-1)*w,vals,w,yerr=errs,capsize=3,label=lab)
ax.set_yscale("log"); ax.set_xticks(x,progs); ax.set_ylabel("final frozen-cut count (log)"); ax.legend(); ax.set_title("Carbon-star frozen cuts: real vs controls")
fig.tight_layout(); fig.savefig("work/muse_carbonstars/figs/funnel_controls.png",dpi=150); plt.close(fig)
# colour-colour 1062/1084
fig,axes=plt.subplots(1,2,figsize=(9,4),sharex=True,sharey=True)
for ax,prog in zip(axes,["1062","1084"]):
    g=D[D.prog==prog]
    ax.scatter(g.c087_158,g.c106_158,s=18,c="crimson",edgecolors="k",lw=0.3,label=f"{prog} passers n={len(g)}")
    bb=BB[BB.Av==0].sort_values("T")
    ax.plot(bb["f087-f158"],bb["f106-f158"],"k-o",ms=3,label="blackbody Av=0")
    bb3=BB[BB.Av==3].sort_values("T"); ax.plot(bb3["f087-f158"],bb3["f106-f158"],"k--o",ms=3,label="blackbody Av=3")
    ax.axvline(1.30,color="gray",ls=":"); ax.axhline(0.70,color="gray",ls=":"); ax.axhline(2.0,color="gray",ls=":")
    ax.set_xlabel("F087-F158"); ax.set_title(prog); ax.legend(fontsize=7)
axes[0].set_ylabel("F106-F158"); fig.suptitle("Frozen passers in colour-colour space (thresholds dotted)")
fig.tight_layout(); fig.savefig("work/muse_carbonstars/figs/colour_colour.png",dpi=150); plt.close(fig)
# 1049 histogram + 1062/1084 c158-184
fig,axes=plt.subplots(1,2,figsize=(9,3.6))
g=D[D.prog=="1049"]; axes[0].hist(g.c062_158,bins=25,color="steelblue"); axes[0].axvline(3.0,color="r",ls=":"); axes[0].set_xlabel("F062-F158 (1049)"); axes[0].set_ylabel("passers")
for prog in ["1062","1084"]:
    axes[1].hist(D[D.prog==prog].c158_184,bins=15,alpha=0.6,label=prog)
axes[1].axvline(-0.5,color="r",ls=":"); axes[1].axvline(0.65,color="r",ls=":"); axes[1].set_xlabel("F158-F184"); axes[1].legend()
fig.tight_layout(); fig.savefig("work/muse_carbonstars/figs/colours_hist.png",dpi=150); plt.close(fig)
# injection
try:
    I=pd.read_csv("work/muse_carbonstars/injection_recovery.csv")
    fig,axes=plt.subplots(2,3,figsize=(10,5),sharey=True)
    axi=0
    for prog in progs:
        for m158 in [20,22]:
            ax=axes.flat[axi]; axi+=1
            piv=I[(I.prog==prog)&(I.m158==m158)].pivot_table(index="T",columns="Av",values="recovery")
            piv=piv.reindex(index=[2000,2200,2500,2800,3000,3500],columns=[0,1,3])
            im=ax.imshow(piv.values,vmin=0,vmax=1,cmap="viridis",aspect="auto")
            ax.set_xticks(range(3),[0,1,3]); ax.set_yticks(range(6),piv.index)
            ax.set_title(f"{prog} m158={m158}"); ax.set_xlabel("Av")
            for ii in range(6):
                for jj in range(3): ax.text(jj,ii,f"{piv.values[ii,jj]:.2f}",ha="center",va="center",color="w",fontsize=8)
    axes[0,0].set_ylabel("T (K)"); axes[1,0].set_ylabel("T (K)")
    fig.suptitle("Synthetic carbon-star recovery through colour cuts")
    fig.tight_layout(); fig.savefig("work/muse_carbonstars/figs/injection_recovery.png",dpi=150); plt.close(fig)
except Exception as e: print("injection fig failed",e)
print("figs done")
