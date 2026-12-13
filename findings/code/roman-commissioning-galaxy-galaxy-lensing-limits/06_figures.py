import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="work/muse_gglens/results"
P=pd.read_csv(f"{R}/profiles.csv"); B=pd.read_csv(f"{R}/systematics_budget.csv"); RP=pd.read_csv(f"{R}/random_points.csv")
def cen(d): return np.sqrt(d.rlo.values*d.rhi.values)
# fig1 profiles by lens bin
fig,axes=plt.subplots(2,2,figsize=(8.5,6.5),sharex=True,sharey=True)
for ax,scope,title in zip(axes.flat,["pooled_L1","pooled_L2","pooled_L3","pooled_all"],["L1 m158 18-20","L2 m158 20-21","L3 m158 21-22","All lenses pooled"]):
    d=P[P.scope==scope].sort_values("bin"); x=cen(d)
    ax.errorbar(x,d.et.values,yerr=d.et_err.values,marker="o",color="#b03030",label="e_t (real)",capsize=3)
    ax.errorbar(x*1.06,d.ex.values,yerr=d.ex_err.values,marker="s",color="#3060b0",label="e_x (45deg null)",capsize=3)
    ax.axhline(0,color="0.4",lw=0.8); ax.set_xscale("log"); ax.set_xticks([50,100,200,400,800]); ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter()); ax.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.set_title(title,fontsize=10); ax.grid(alpha=0.3)
    ax.set_xlabel("lens-source separation (arcsec)"); ax.set_ylabel("mean e")
axes.flat[0].legend(fontsize=8)
fig.suptitle("Galaxy-galaxy tangential shear e_t by lens luminosity bin (bootstrap-over-lenses errors)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.96]); fig.savefig("work/muse_gglens/figs/profiles_by_lensbin.png",dpi=120); plt.close(fig)
# fig2 controls + per-field
fig,axes=plt.subplots(1,2,figsize=(9,4.2),sharex=True)
ax=axes[0]; d=P[P.scope=="pooled_all"].sort_values("bin"); x=cen(d)
ax.errorbar(x,d.et.values,yerr=d.et_err.values,marker="o",color="#b03030",label="galaxy e_t",capsize=3)
star=B[B.item.str.startswith("star_bin")].sort_values("item")
ax.errorbar(x*1.05,star.value.values,yerr=star.err.values,marker="^",color="#208040",label="star-source e_t",capsize=3)
rpp=RP.groupby("bin").apply(lambda g: np.sum(g.et_sum)/np.sum(g.n),include_groups=False).values
ax.plot(x*0.95,rpp,marker="x",color="#808080",label="random points (mean 3 sets)")
ax.axhline(0,color="0.4",lw=0.8); ax.set_xscale("log"); ax.set_xticks([50,100,200,400,800]); ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter()); ax.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.set_title("Pooled: real vs star / random-point controls",fontsize=10); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax.set_xlabel("separation (arcsec)"); ax.set_ylabel("mean e_t")
ax=axes[1]
for prog,col in [("1049","#b03030"),("1062","#3060b0"),("1084","#208040")]:
    d=P[P.scope==f"{prog}_all"].sort_values("bin")
    ax.errorbar(cen(d),d.et.values,yerr=d.et_err.values,marker="o",color=col,label=f"{prog} (all lens bins)",capsize=3)
ax.axhline(0,color="0.4",lw=0.8); ax.set_xscale("log"); ax.set_xticks([50,100,200,400,800]); ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter()); ax.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.set_title("Per-field e_t (all lenses): fields disagree",fontsize=10); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax.set_xlabel("separation (arcsec)")
fig.tight_layout(); fig.savefig("work/muse_gglens/figs/controls_perfield.png",dpi=120); plt.close(fig)
for f in ["profiles_by_lensbin.png","controls_perfield.png"]:
    p=f"work/muse_gglens/figs/{f}"; print(f,os.path.getsize(p))
