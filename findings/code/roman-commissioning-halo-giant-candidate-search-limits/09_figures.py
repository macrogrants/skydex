import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd, matplotlib, json
matplotlib.use("Agg")
import matplotlib.pyplot as plt
P=pd.read_csv("work/muse_halogiants/gaia_passers_dedupe.csv",dtype={"prog":str})
# primary colour, box lo/hi per RULES sec3
prim={"1062":("c_f062","F062-F158",0.00,2.50),"1084":("c_f087","F087-F158",0.00,0.85),"1049":("c_f062","F062-F158",0.00,2.50)}
theory={"1062":[1.41,0.89,0.50,0.20],"1084":[0.44,0.17,-0.03,-0.18],"1049":[1.41,0.89,0.50,0.20]}
os.makedirs("work/muse_halogiants/figs",exist_ok=True)
for prog,(col,lab,lo,hi) in prim.items():
    g=P[P.prog==prog]
    fig,ax=plt.subplots(figsize=(5.6,4.1))
    ax.scatter(g[col],g.m_f158,s=2,alpha=0.35,label="box+locus passers (parent rows)")
    tg=g[g.gaia_tier=="TIER_G"]
    if len(tg): ax.scatter(tg[col],tg.m_f158,s=55,marker="*",color="red",edgecolors="k",label=f"Gaia TIER_G ({len(tg)})")
    rf=g[g.gaia_tier=="REFUTED"]
    if len(rf): ax.scatter(rf[col],rf.m_f158,s=40,marker="x",color="k",label=f"Gaia REFUTED dwarf/subgiant ({len(rf)})")
    ax.add_patch(plt.Rectangle((lo,17),hi-lo,7,fill=False,edgecolor="red",lw=2,label="frozen apparent box (17-24)"))
    ax.add_patch(plt.Rectangle((-hi,17),hi-lo,7,fill=False,edgecolor="gray",lw=1.2,ls="--",label="primary mirror"))
    for t in theory[prog]: ax.axvline(t,color="teal",lw=0.8,alpha=0.7)
    ax.text(0.02,0.98,"teal lines: blackbody 3500/4000/4500/5000 K",transform=ax.transAxes,va="top",fontsize=8)
    ax.set_xlabel(lab); ax.set_ylabel("m_F158 (AB)"); ax.set_ylim(24.5,16.5); ax.set_title(f"Program {prog}: red giant-locus box passers")
    ax.legend(fontsize=8,loc="lower left"); fig.tight_layout()
    out=f"work/muse_halogiants/figs/cmd_{prog}.png"; fig.savefig(out,dpi=95); plt.close(fig); print(out)
S=json.load(open("work/muse_halogiants/select_summary.json"))
fig,axes=plt.subplots(1,3,figsize=(10,3.4),sharey=False)
for ax,prog in zip(axes,("1062","1084","1049")):
    s=S[prog]; x=np.arange(2); w=0.18
    ax.bar(x-1.5*w,[s["real"][t] for t in "AB"],w,label="real")
    ax.bar(x-0.5*w,[s["controls"]["shift+0.7"][t] for t in "AB"],w,label="shift +0.7")
    ax.bar(x+0.5*w,[s["controls"]["shift-0.7"][t] for t in "AB"],w,label="shift -0.7")
    ax.bar(x+1.5*w,[s["shuffle"][t][0] for t in "AB"],w,label="shuffle mean")
    ax.set_xticks(x,["A 17-22.5","B 22.5-24"]); ax.set_title(prog); ax.set_yscale("log"); ax.set_ylabel("parent rows")
axes[0].legend(fontsize=7); fig.suptitle("Frozen red box: real vs shifted-primary vs colour-shuffled controls (by tier)")
fig.tight_layout(); fig.savefig("work/muse_halogiants/figs/real_vs_controls.png",dpi=95); print("real_vs_controls")
