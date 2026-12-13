import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
C=pd.read_csv("work/muse_starcounts/results/counts_all.csv",dtype={"prog":str})
inj=pd.concat([pd.read_csv(f"work/muse_starcounts/results/inject_{p}.csv",dtype={"prog":str}) for p in ["1049","1062","1084","1087"]],ignore_index=True)
LAB={"1049":"COSMOS 1049 F158","1062":"EDFS 1062 F158","1084":"PFAC 1084 F158","1087":"Kepler 1087 F146"}
COL={"1049":"#257de0","1062":"#f47230","1084":"#2aa56b","1087":"#8e44ad"}
# Fig1: corrected densities (top), Css & Lgs (bottom)
fig,axes=plt.subplots(2,1,figsize=(8,7),sharex=True,gridspec_kw=dict(hspace=0.08))
for p in ["1049","1062","1084","1087"]:
    g=C[C.prog==p].sort_values("mag_c"); rel=g[g.reliable&(g.dens_corr_perdeg2_permag>0)]; un=g[~g.reliable&(g.dens_corr_perdeg2_permag>0)]
    axes[0].errorbar(rel.mag_c,rel.dens_corr_perdeg2_permag,yerr=rel.err_tot,fmt="o-",color=COL[p],ms=4,lw=1.2,label=LAB[p])
    if len(un): axes[0].plot(un.mag_c,un.dens_corr_perdeg2_permag,"o",mfc="none",mec=COL[p],ms=5,label=LAB[p]+" unreliable")
    gi=inj[(inj.prog==p)]
    css=gi[(gi.kind=="star")&(gi.cut=="star")].sort_values("mag_true"); lgs=gi[(gi.kind=="gal")&(gi.cut=="star")].sort_values("mag_true")
    axes[1].plot(css.mag_true,css.frac,"-",color=COL[p],lw=1.2,label=LAB[p]+" Css")
    axes[1].plot(lgs.mag_true,lgs.frac,"--",color=COL[p],lw=1.0,label=LAB[p]+" Lgs gal->star")
axes[0].set_yscale("log"); axes[0].set_ylabel("corrected star density\n(deg$^{-2}$ mag$^{-1}$)"); axes[0].set_xlim(17.3,27.2); axes[0].legend(fontsize=7,ncol=2); axes[0].grid(alpha=0.3,which="both")
axes[0].set_title("Roman Milky Way star counts: corrected densities (solid reliable, open unreliable)")
axes[1].axhline(0.30,color="k",lw=0.8,ls=":"); axes[1].axhline(0.20,color="k",lw=0.8,ls="--")
axes[1].set_xlabel("magnitude (bin centre; F158 or F146 per legend)"); axes[1].set_ylabel("injection pass fraction"); axes[1].set_ylim(-0.03,1.05); axes[1].legend(fontsize=6,ncol=2); axes[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig("work/muse_starcounts/figs/star_counts.png",dpi=130); plt.close(fig)
# Fig2: ratios vs 1062
try:
    R=pd.read_csv("work/muse_starcounts/results/ratios_vs1062.csv",dtype={"prog":str})
    fig,ax=plt.subplots(figsize=(8,3.6))
    for p in ["1049","1084","1087"]:
        r=R[R.prog==p].sort_values("mag_c")
        if len(r): ax.errorbar(r.mag_c,r.ratio,yerr=r.ratio*r.ratio_err_frac,fmt="o-",color=COL[p],ms=4,label=LAB[p]+" / EDFS 1062")
    ax.axhline(1.0,color="k",lw=0.8); ax.set_yscale("log"); ax.set_xlabel("magnitude (bin centre)"); ax.set_ylabel("corrected density ratio vs 1062")
    ax.legend(fontsize=8); ax.grid(alpha=0.3,which="both"); ax.set_title("Field-to-field corrected star-density ratios (common reliable bins)")
    fig.tight_layout(); fig.savefig("work/muse_starcounts/figs/ratios_vs1062.png",dpi=130); plt.close(fig)
except Exception as e: print("ratio fig failed",e)
print("plots done",flush=True)
for f in ["work/muse_starcounts/figs/star_counts.png","work/muse_starcounts/figs/ratios_vs1062.png"]:
    try: print(f,os.path.getsize(f),flush=True)
    except Exception: pass
