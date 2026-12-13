import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); W=os.path.join(ROOT,"work/muse_lmcrsg"); FIG=os.path.join(W,"fig"); os.makedirs(FIG,exist_ok=True)
bp=pd.read_parquet(os.path.join(W,"bright_parent.parquet"))
cmd=pd.read_csv(os.path.join(W,"cmd_counts_by_mag.csv"))
sat=pd.read_csv(os.path.join(W,"bright_saturation_by_mag.csv"))
print("bright parent rows",len(bp),"inR",int(bp.inR.sum()),"tierU",int(bp.tierU.sum()),flush=True)
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
h,xe,ye,im=ax[0].hist2d(bp.c106_158.values,bp.m_f158.values,bins=[np.linspace(-0.8,1.8,53),np.linspace(12.0,18.2,63)],cmin=1,cmap="viridis")
ax[0].set_xlim(-0.8,1.8); ax[0].set_ylim(18.2,12.0)
ax[0].plot([0.25,0.25],[12,18],color="red",lw=1.6)
ax[0].set_xlabel("F106-F158 (1006 colour, mag)"); ax[0].set_ylabel("m_F158 (1006, mag)")
ax[0].set_title("Bright saturated-inclusive CMD (n=%d, in R=%d)"%(len(bp),int(bp.inR.sum())))
fig.colorbar(im,ax=ax[0],label="sources per bin")
cs=cmd[(cmd.mag_lo>=12.0)&(cmd.mag_hi<=18.0)].copy()
ax[1].bar(cs.mag_lo.values+0.25,cs.n_parentSbright.values,width=0.45,alpha=0.45,label="parent bright (Sdiag)")
ax[1].bar(cs.mag_lo.values+0.25,cs.n_R_Sdiag.values,width=0.45,alpha=0.9,label="in frozen box R")
ax[1].set_yscale("log"); ax[1].set_xlabel("m_F158 bin centre (mag)"); ax[1].set_ylabel("sources per 0.5 mag bin")
ax[1].set_title("Bright counts; fluxes saturated (see right fig)")
ax[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"cmd_bright_overview.png"),dpi=130); plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
sv=sat.copy()
ax[0].plot((sv.mag_lo.values+sv.mag_hi.values)/2,sv.frac_both_le02.values,marker="o",ms=3)
ax[0].axvline(18.0,color="red",ls="--",lw=1); ax[0].axvline(15.0,color="grey",ls=":",lw=1)
ax[0].set_xlabel("m_F158 bin centre (1006 mag)"); ax[0].set_ylabel("fraction both epochs sat<=0.2")
ax[0].set_title("Measured saturation vs bright mag (common_valid)"); ax[0].set_ylim(-0.05,1.05); ax[0].grid(alpha=0.3)
ax[1].plot(cs.mag_lo.values+0.25,cs.frac_R_Sdiag.values*100,marker="o",ms=3,label="Sdiag: in R / parent (%)")
u=cs.copy(); u=u[u.n_parentSbright>0]
ax[1].plot(u.mag_lo.values+0.25,np.where(u.n_tierU.values>0,u.n_R_U.values/np.maximum(u.n_tierU.values,1)*100,np.nan),marker="s",ms=3,label="Unsat tail: in R / tierU (%)")
ax[1].set_xlabel("m_F158 bin centre"); ax[1].set_ylabel("fraction in box R (%)")
ax[1].set_title("Box R fraction vs mag; U is near-empty brightward")
ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"saturation_bright_overview.png"),dpi=130); plt.close(fig)
for f in ["cmd_bright_overview.png","saturation_bright_overview.png"]:
    fp=os.path.join(FIG,f)
    try:
        from PIL import Image
        a=np.asarray(Image.open(fp).convert("L"),dtype=float); print(f,os.path.getsize(fp),"pixel_std=%.1f"%a.std(),flush=True)
    except Exception as ex:
        print(f,os.path.getsize(fp),"no PIL check %r"%(ex,),flush=True)
print("DONE02 figs")
