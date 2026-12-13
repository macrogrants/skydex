import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
P=pd.read_csv("work/muse_metalpoorstars/gaia_passers_dedupe.csv",dtype={"prog":str})
prim={"1062":("c_f062","F062-F158",-1.45,-0.05),"1084":("c_f087","F087-F158",-1.05,-0.20),"1049":("c_f062","F062-F158",-1.45,-0.30)}
theory={"1062":[-0.25,-0.56,-0.78,-1.07],"1084":[-0.40,-0.55,-0.66,-0.81],"1049":[-0.25,-0.56,-0.78,-1.07]}
os.makedirs("work/muse_metalpoorstars/figs",exist_ok=True)
for prog,(col,lab,lo,hi) in prim.items():
    g=P[P.prog==prog]
    fig,ax=plt.subplots(figsize=(6.2,4.6))
    ax.scatter(g[col],g.m_f158,s=2,alpha=0.35,label="box+locus passers (parent rows)")
    sup=g[g.gaia_tier=="SUPPORTED"]
    if len(sup): ax.scatter(sup[col],sup.m_f158,s=55,marker="*",color="red",edgecolors="k",label=f"Gaia SUPPORTED ({len(sup)})")
    ax.add_patch(plt.Rectangle((lo,19),hi-lo,7,fill=False,edgecolor="red",lw=2,label="frozen box (19-26)"))
    ax.add_patch(plt.Rectangle((-hi,19),hi-lo,7,fill=False,edgecolor="gray",lw=1.2,ls="--",label="red mirror"))
    for t in theory[prog]: ax.axvline(t,color="teal",lw=0.8,alpha=0.7)
    ax.text(0.02,0.98,"teal lines: blackbody 6000/7000/8000/10000 K",transform=ax.transAxes,va="top",fontsize=8)
    ax.set_xlabel(lab); ax.set_ylabel("m_F158 (AB)"); ax.set_ylim(26.5,18.5); ax.set_title(f"Program {prog}: halo turnoff/BHB box passers")
    ax.legend(fontsize=8,loc="lower left"); fig.tight_layout()
    out=f"work/muse_metalpoorstars/figs/cmd_{prog}.png"; fig.savefig(out,dpi=130); plt.close(fig); print(out)
# real vs control bar figure
import json
S=json.load(open("work/muse_metalpoorstars/select_summary.json"))
fig,axes=plt.subplots(1,3,figsize=(10,3.4),sharey=False)
for ax,prog in zip(axes,("1062","1084","1049")):
    s=S[prog]; x=np.arange(3); w=0.27
    ax.bar(x-w,[s["real"][t] for t in "ABC"],w,label="real"); ax.bar(x,[s["mirror"][t] for t in "ABC"],w,label="red mirror")
    ax.bar(x+w,[s["shuffle"][t][0] for t in "ABC"],w,label="colour-shuffle mean")
    ax.set_xticks(x,["A 19-22.5","B 22.5-25","C 25-26"]); ax.set_title(prog); ax.set_yscale("log"); ax.set_ylabel("parent rows")
axes[0].legend(fontsize=8); fig.suptitle("Frozen halo box: real vs red-mirror vs colour-shuffled controls (by tier)")
fig.tight_layout(); fig.savefig("work/muse_metalpoorstars/figs/real_vs_controls.png",dpi=130); print("real_vs_controls")
