import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); W=os.path.join(ROOT,"work/muse_lmcrgb"); FIG=os.path.join(W,"fig"); os.makedirs(FIG,exist_ok=True)
tp=pd.read_parquet(os.path.join(W,"tierP_box.parquet"))
cmd=pd.read_csv(os.path.join(W,"cmd_counts_by_mag.csv"))
sat=pd.read_csv(os.path.join(W,"saturation_by_mag.csv"))
ann=pd.read_csv(os.path.join(W,"annulus_descriptive.csv"))
print("tierP rows",len(tp),"inG",int(tp.inG.sum()),flush=True)
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
rng=np.random.default_rng(20261212); idx=rng.choice(len(tp),min(250000,len(tp)),replace=False)
s=tp.iloc[idx]
h,xe,ye,im=ax[0].hist2d(s.c106_158.values,s.m_f158.values,bins=[np.linspace(-1.2,1.6,73),np.linspace(17.8,23.2,55)],cmin=1,cmap="viridis")
ax[0].set_xlim(-1.2,1.6); ax[0].set_ylim(23.2,17.8)
ax[0].add_patch(plt.Rectangle((0.15,18.0),0.55,5.0,fill=False,edgecolor="red",lw=1.6))
ax[0].plot([0.15,0.70,0.70,0.15,0.15],[18,18,23,23,18],color="red",lw=1.4)
ax[0].set_xlabel("F106-F158 (1006 colour, mag)"); ax[0].set_ylabel("m_F158 (1006, mag)"); ax[0].set_title("Tier P unsaturated CMD (n=639434, box=5388)")
fig.colorbar(im,ax=ax[0],label="sources per bin (sampled)")
ts=cmd[cmd.tier=="S"].copy()
ax[1].bar(ts.mag_lo.values+0.25,ts.n_parent.values,width=0.45,alpha=0.45,label="Tier S parent")
ax[1].bar(ts.mag_lo.values+0.25,ts.n_boxG.values,width=0.45,alpha=0.9,label="Tier S in box G")
ax[1].set_yscale("log"); ax[1].set_xlabel("m_F158 bin centre (mag)"); ax[1].set_ylabel("sources per 0.5 mag bin")
ax[1].set_title("Tier S counts; bright bins are saturated (see right fig)")
ax[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"cmd_overview.png"),dpi=130); plt.close(fig)
sv=sat[sat.variant=="common_valid"].copy()
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
ax[0].plot((sv.lo.values+sv.hi.values)/2,sv.frac_both_le02.values,marker="o",ms=3)
ax[0].axvline(18.0,color="red",ls="--",lw=1)
ax[0].set_xlabel("mean 1018 F146 mag bin centre"); ax[0].set_ylabel("fraction both epochs sat<=0.2")
ax[0].set_title("Measured saturation vs magnitude (common_valid)"); ax[0].set_ylim(-0.05,1.05); ax[0].grid(alpha=0.3)
tp_c=cmd[cmd.tier=="P"].copy(); tp_c=tp_c[tp_c.n_parent>0]
ax[1].plot(tp_c.mag_lo.values+0.25,tp_c.frac_boxG.values*100,marker="o",ms=3,label="Tier P box fraction (%)")
ax[1].set_xlabel("m_F158 bin centre"); ax[1].set_ylabel("Tier P fraction in box G (%)")
ax[1].set_title("Box fraction vs mag (Tier P); annulus fracs in tables")
ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"saturation_overview.png"),dpi=130); plt.close(fig)
for f in ["cmd_overview.png","saturation_overview.png"]:
    fp=os.path.join(FIG,f); print(f,os.path.getsize(fp),flush=True)
print("ann descriptive",ann.to_dict("records"),flush=True)
print("DONE02 figs")
