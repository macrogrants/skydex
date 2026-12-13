import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
F=pd.read_csv("work/muse_hiigal/funnel.csv",dtype={"prog":str})
C=pd.read_csv("work/muse_hiigal/controls.csv",dtype={"prog":str})
# funnel final bars
fig,axes=plt.subplots(1,2,figsize=(9,3.6),sharey=True)
for ax,prog in zip(axes,["1062","1084"]):
    real=int(F[(F.prog==prog)&(F.control=="real_primary")&(F.step=="H5_kink")].n.iloc[0])
    sh=C[(C.prog==prog)&(C.control.str.contains("shuffle"))].n.iloc[0]
    mir=int(F[(F.prog==prog)&(F.control=="C2_absorption")].n.iloc[0])
    shifted=int(C[(C.prog==prog)&(C.control.str.contains("shifted"))].n.iloc[0])
    pt=int(F[(F.prog==prog)&(F.control=="real_point_tier")].n.iloc[0])
    nm=C[(C.prog==prog)&(C.control.str.contains("nearmiss"))].n.iloc[0]
    labels=["real\nprimary","shuffle\nmean","absorp.\nmirror","shifted\nguard","point tier","near-miss\n0.15"]
    vals=[real,sh,mir,shifted,pt,nm]
    ax.bar(labels,vals,color=["darkred","grey","steelblue","orange","purple","lightgrey"])
    ax.set_yscale("log"); ax.set_title("prog "+prog); ax.tick_params(labelsize=7)
    for i,v in enumerate(vals): ax.text(i,max(v,1)*1.3,str(int(round(v))),ha="center",fontsize=8)
axes[0].set_ylabel("final-cut count (log)")
fig.tight_layout(); fig.savefig("work/muse_hiigal/fig_funnel.png",dpi=150); plt.close(fig)
# point tier per mag
P=pd.read_csv("work/muse_hiigal/point_tier_per_mag.csv",dtype={"prog":str})
fig,axes=plt.subplots(1,2,figsize=(9,3.4),sharey=True)
for ax,prog in zip(axes,["1062","1084"]):
    d=P[P.prog==prog]; x=np.arange(len(d)); w=0.38
    ax.bar(x-w/2,d.n_primary_H5,width=w,label="primary ext")
    ax.bar(x+w/2,d.n_point_H5,width=w,label="point tier")
    ax.set_xticks(x); ax.set_xticklabels([str(a)+"-"+str(b) for a,b in zip(d.mag_lo,d.mag_hi)],fontsize=8)
    ax.set_yscale("log"); ax.set_title("prog "+prog+" H5 passers by mF158"); ax.legend(fontsize=8)
    for i,v in enumerate(d.n_primary_H5): ax.text(i-w/2,max(v,1)*1.4,str(int(v)),ha="center",fontsize=7)
    for i,v in enumerate(d.n_point_H5): ax.text(i+w/2,max(v,1)*1.4,str(int(v)),ha="center",fontsize=7)
fig.tight_layout(); fig.savefig("work/muse_hiigal/fig_pointtier.png",dpi=150); plt.close(fig)
# candidates kink sig vs mag (top shown, all points subsample)
try:
    CA=pd.read_csv("work/muse_hiigal/candidates.csv",dtype={"prog":str})
    fig,axes=plt.subplots(1,2,figsize=(9,3.4),sharex=True)
    for ax,prog in zip(axes,["1062","1084"]):
        d=CA[CA.prog==prog]
        if len(d)>4000: d=d.sample(4000,random_state=1)
        ax.scatter(d.m_f158,d.kink_sig,s=4,alpha=0.5)
        ax.set_yscale("log"); ax.set_title("prog "+prog+" primary passers n="+str(len(CA[CA.prog==prog]))); ax.set_xlabel("mF158"); ax.set_ylabel("kink sigma")
    fig.tight_layout(); fig.savefig("work/muse_hiigal/fig_candidates.png",dpi=150); plt.close(fig)
except Exception as e:
    print("candidates fig skipped",e)
print("figures done")
