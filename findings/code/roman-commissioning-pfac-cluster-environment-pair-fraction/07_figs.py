import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_clusterpairs/figs",exist_ok=True)
F=pd.read_csv("work/muse_clusterpairs/env_fractions.csv")
for tier in ["P21","P22"]:
    sub=F[F.tier==tier].set_index("env").loc[["CORE","NEAR","MID","FIELD"]]
    fig,axes=plt.subplots(1,2,figsize=(11,4.2))
    x=np.arange(4)
    axes[0].errorbar(x,sub.pairs_per_gal,yerr=sub.pairs_per_gal_err,fmt="o",label="real pairs/gal")
    axes[0].plot(x,sub.C1env_mean/sub.Ngal,"s",label="within-env randomised-z (C1env)")
    axes[0].plot(x,sub.C2a_mean/sub.Ngal,"^",label="displaced 300as (C2a)")
    axes[0].set_xticks(x); axes[0].set_xticklabels(sub.index); axes[0].set_ylabel("primary pairs per galaxy"); axes[0].set_title(f"{tier} deduped: raw fraction vs controls"); axes[0].legend(fontsize=8); axes[0].grid(alpha=.3)
    axes[1].bar(x-0.2,sub.primary_pairs,width=.4,label="real"); axes[1].bar(x+0.2,sub.C1env_mean,width=.4,label="C1env mean")
    axes[1].set_xticks(x); axes[1].set_xticklabels(sub.index); axes[1].set_ylabel("in-bin primary pairs"); axes[1].set_title(f"{tier}: real vs randomised-z counts"); axes[1].legend(fontsize=8); axes[1].grid(alpha=.3)
    fig.tight_layout(); fig.savefig(f"work/muse_clusterpairs/figs/fig_env_{tier}.png",dpi=110); plt.close(fig)
    fig2,ax=plt.subplots(figsize=(6,4))
    ax.bar(x-0.2,sub.primary_pairs,width=.4,label="real"); ax.bar(x+0.2,sub.C1env_mean,width=.4,label="C1env mean")
    for i,r in enumerate(sub.itertuples()): ax.annotate(f"N={r.Ngal}",(i, max(r.primary_pairs,r.C1env_mean)*1.03),ha="center",fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(sub.index); ax.set_ylabel("primary pairs (both in bin)"); ax.set_title(f"{tier} real vs within-env randomised-z"); ax.legend(); ax.grid(alpha=.3)
    fig2.tight_layout(); fig2.savefig(f"work/muse_clusterpairs/figs/fig_real_vs_C1_{tier}.png",dpi=110); plt.close(fig2)
print("figs done")
