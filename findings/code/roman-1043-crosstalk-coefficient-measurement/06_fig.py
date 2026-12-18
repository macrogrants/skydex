import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1043crosstalk")+os.sep
A=os.path.join(ROOT,"skydex","muse_1043crosstalk","assets")+os.sep; os.makedirs(A,exist_ok=True)
SM=pd.read_csv(W+"coeff_summary.csv"); P=pd.read_csv(W+"coeff_pairs.csv")
PL=pd.read_csv(W+"planted_proof.csv")
MAPS=["same","xmirror","ymirror","both"]; EP=["E1","E2","E3"]
def pooled_by_map():
    d={}
    for mp in MAPS:
        r=SM[(SM.label==f"bright pooled-by-mapping {mp}")].iloc[0]; d[mp]=r
    return d
pbm=pooled_by_map()
fig,ax=plt.subplots(2,2,figsize=(7.2,5.4))
# TL DOM per mapping pooled + epochs
for i,mp in enumerate(MAPS):
    r=pbm[mp]; ax[0,0].errorbar(i,r.DOM,yerr=r.SE_DOM,fmt="o",color="k",capsize=3,label="pooled" if i==0 else None)
    for j,ep in enumerate(EP):
        q=SM[SM.label==f"bright {ep} {mp}"]
        if len(q): ax[0,0].errorbar(i+(j-1)*0.18,q.iloc[0].DOM,yerr=q.iloc[0].SE_DOM,fmt="s",ms=4,capsize=2)
ax[0,0].axhline(0,color="grey",lw=0.8); ax[0,0].set_xticks(range(4)); ax[0,0].set_xticklabels(MAPS,rotation=20)
ax[0,0].set_ylabel("DOM (nJy)"); ax[0,0].set_title("DOM by mapping: pooled + E1-E3",fontsize=9)
# TR coeff per mapping pooled + epochs (1e-6 units)
for i,mp in enumerate(MAPS):
    r=pbm[mp]; ax[0,1].errorbar(i,r.coeff*1e6,yerr=r.SE_coeff*1e6,fmt="o",color="k",capsize=3)
    for j,ep in enumerate(EP):
        q=SM[SM.label==f"bright {ep} {mp}"]
        if len(q): ax[0,1].errorbar(i+(j-1)*0.18,q.iloc[0].coeff*1e6,yerr=q.iloc[0].SE_coeff*1e6,fmt="s",ms=4,capsize=2)
ax[0,1].axhline(0,color="grey",lw=0.8); ax[0,1].set_xticks(range(4)); ax[0,1].set_xticklabels(MAPS,rotation=20)
ax[0,1].set_ylabel("coeff x1e6"); ax[0,1].set_title("Coeff by mapping (x1e-6)",fontsize=9)
# BL per-pair pooled coeff quantiles
pp=P[P.scope=="pooled"]
for i,mp in enumerate(MAPS):
    v=pp[pp.mapping==mp].coeff.dropna().values*1e6
    ax[1,0].boxplot(v,positions=[i],widths=0.5,showfliers=False)
    ax[1,0].plot(i,np.median(v),"r+",ms=8)
ax[1,0].axhline(0,color="grey",lw=0.8); ax[1,0].set_xticks(range(4)); ax[1,0].set_xticklabels(MAPS,rotation=20)
ax[1,0].set_ylabel("per-pair pooled coeff x1e6"); ax[1,0].set_title("Per-pair pooled coeff (306/mapping)",fontsize=9)
# BR epoch-vs-epoch coeff parity (epoch rows)
epp=P[P.scope=="epoch"].pivot_table(index=["src_det","victim_det","mapping"],columns="epoch",values="coeff")
if {"E1","E2","E3"}<=set(epp.columns):
    e=epp.dropna()
    for c,col in [("E2","tab:blue"),("E3","tab:orange")]:
        lim=np.nanpercentile(np.abs(e[c].values),99)*1e6
        m=np.abs(e.E1.values*1e6)<lim
        ax[1,1].scatter(e.E1.values[m]*1e6,e[c].values[m]*1e6,s=4,alpha=0.5,label=f"E1 vs {c}",color=col)
    ax[1,1].set_xlim(-lim,lim); ax[1,1].set_ylim(-lim,lim); ax[1,1].legend(fontsize=7)
ax[1,1].plot([-1e9,1e9],[-1e9,1e9],"k--",lw=0.7); ax[1,1].axhline(0,color="grey",lw=0.6); ax[1,1].axvline(0,color="grey",lw=0.6)
ax[1,1].set_xlabel("E1 coeff x1e6"); ax[1,1].set_ylabel("E2 / E3 coeff x1e6"); ax[1,1].set_title("Epoch stability (99% clip)",fontsize=9)
fig.tight_layout(); fig.savefig(A+"crosstalk_1043.png",dpi=100); plt.close(fig)
# fig2 planted + controls
fig,ax=plt.subplots(1,2,figsize=(7.2,2.9))
for c,g in PL.groupby("planted_coeff"):
    if c>0: ax[0].scatter(g.expected_flux02,g.recovered_E,s=12,label=f"c={c:g} (med ratio {g.ratio.median():.2f})")
    else: ax[0].scatter(np.zeros(len(g)),g.recovered_E,s=12,label=f"c=0 (med E {g.recovered_E.median():.1f})")
ax[0].set_xlabel("expected planted flux02 (nJy)"); ax[0].set_ylabel("recovered E (nJy)"); ax[0].set_title("Planted recovery"); ax[0].legend(fontsize=7)
labs=[]; doms=[]; errs=[]
for lab,short in [(f"mid {mp}",f"mid {mp}") for mp in MAPS]+[(f"faint {mp}",f"faint {mp}") for mp in MAPS]+[(f"bright saturated=False {mp}",f"unsat {mp}") for mp in MAPS]+[(f"bright saturated=True {mp}",f"sat {mp}") for mp in MAPS]:
    q=SM[SM.label==lab]
    if len(q): labs.append(short); doms.append(q.iloc[0].DOM); errs.append(q.iloc[0].SE_DOM)
y=np.arange(len(labs)); ax[1].errorbar(doms,y,xerr=errs,fmt="o",ms=4,capsize=2)
ax[1].axvline(0,color="grey",lw=0.8); ax[1].set_yticks(y); ax[1].set_yticklabels(labs,fontsize=6)
ax[1].set_xlabel("DOM (nJy)"); ax[1].set_title("Control DOMs",fontsize=9)
fig.tight_layout(); fig.savefig(A+"crosstalk_1043_controls.png",dpi=100); plt.close(fig)
for f in ("crosstalk_1043.png","crosstalk_1043_controls.png"):
    print(f, os.path.getsize(A+f))
print("DONE fig")
