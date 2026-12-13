import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="work/muse_shear2pt/results"; W="work/muse_shear2pt"
XI=pd.read_csv(f"{R}/xi_profiles.csv"); DG=pd.read_csv(f"{R}/diagnostics.csv"); PL=pd.read_csv(f"{R}/planted_profiles.csv")
def sym(ax):
    ax.axhline(0,color="k",lw=0.8); ax.set_xscale("log"); ax.grid(alpha=0.3)
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
for ax,col,ecol,title in [(axes[0],"xi_plus","xi_plus_jk","xi_plus (galaxy-galaxy)"),(axes[1],"xi_minus","xi_minus_jk","xi_minus (galaxy-galaxy)")]:
    for pr,c in [("1062","#3060b0"),("1084","#60a060"),("pooled","#b03030")]:
        d=XI[XI.prog==pr].sort_values("rlo")
        ax.errorbar(d.theta_mid,d[col],yerr=d[ecol],fmt="o-",color=c,label=pr,ms=5)
    ax.set_title(title); ax.set_xlabel("pair separation theta (arcsec, geometric centre)"); ax.set_ylabel("xi"); ax.legend(fontsize=8); sym(ax)
fig.tight_layout(); fig.savefig(f"{W}/figs/xi_profiles.png",dpi=110); plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
d=XI[XI.prog=="pooled"].sort_values("rlo")
ax.errorbar(d.theta_mid,d.xi_plus_imag,yerr=d.xi_plus_imag_jk,fmt="s--",color="#3060b0",label="xi+ imag (parity)")
ax.errorbar(d.theta_mid,d.xi_minus_imag,yerr=d.xi_minus_imag_jk,fmt="^--",color="#808080",label="xi- imag (parity)")
for kind,c,lab in [("star_star","#b03030","star-star xi+ (1062+1084 rows)"),("star_galaxy","#60a060","star-galaxy xi+"),("uncorrected","#e08020","galaxy xi+ uncorrected")]:
    dd=DG[DG.kind==kind]
    for pr in ["1062","1084"]:
        q=dd[dd.prog==pr].sort_values("rlo")
        if len(q): ax.errorbar(np.sqrt(q.rlo*q.rhi),q.xi_plus,yerr=q.xi_plus_an,fmt="o-",color=c,label=f"{lab} {pr}",ms=4)
ax.set_title("Systematics nulls"); ax.set_xlabel("theta (arcsec)"); ax.set_ylabel("xi-like statistic"); ax.legend(fontsize=7); sym(ax)
ax=axes[1]
p=PL[PL.scope=="pooled"].sort_values("bin")
ax.errorbar(np.sqrt(p.rlo*p.rhi),p.diff_plus-p.planted_truth_plus,yerr=p.jk_plus,fmt="o",color="#b03030",label="planted recovered-minus-truth (pooled)")
ax.plot(np.sqrt(p.rlo*p.rhi),p.planted_truth_plus.values,"k--",label="planted truth xi+")
ax.set_yscale("symlog",linthresh=1e-5)
ax.set_title("Catalogue-level planted recovery"); ax.set_xlabel("theta (arcsec)"); ax.set_ylabel("xi_plus") ; ax.legend(fontsize=8); sym(ax)
fig.tight_layout(); fig.savefig(f"{W}/figs/systematics_planted.png",dpi=110); plt.close(fig)
for f in ["xi_profiles.png","systematics_planted.png"]:
    p=f"{W}/figs/{f}"; print(f,os.path.getsize(p))
    if os.path.getsize(p)>140000:
        from PIL import Image
        im=Image.open(p); im.thumbnail((1100,1100)); im.convert("P",palette=1,colors=128).save(p,optimize=True); print(" downscaled",os.path.getsize(p))
