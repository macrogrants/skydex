import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
W="work/muse_clustershear"; R=f"{W}/results"
PP=pd.read_csv(f"{R}/pooled_profiles.csv"); PL=pd.read_csv(f"{R}/planted_profiles.csv")
PC=pd.read_csv(f"{R}/per_cluster_profiles.csv"); RS=pd.read_csv(f"{R}/random_summary.csv") if os.path.exists(f"{R}/random_summary.csv") else pd.DataFrame()
def mid(df): return np.sqrt(df.rlo.values*df.rhi.values)
# Fig1 pooled profiles: et, ex, random (mean), planted vs truth
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]; d=PP[PP.kind=="pooled_all"]
ax.errorbar(mid(d),d.et.values,yerr=d.et_boot.values,fmt="o-",color="#b03030",label="tangential e_t (pooled, PSF-subtracted)")
ax.errorbar(mid(d),d.ex.values,yerr=d.ex_boot.values,fmt="s--",color="#3060b0",label="45deg control e_x")
# random pooled mean across prog-cid-bin means (approx equal weight)
if len(RS):
    rg=RS.groupby(["rlo","rhi"]).et_mean.mean().reset_index()
    ax.plot(np.sqrt(rg.rlo*rg.rhi),rg.et_mean.values,"^:",color="#808080",label="random centres (mean)")
ax.axhline(0,color="k",lw=0.8); ax.set_xscale("log"); ax.set_xlabel("cluster-centric radius (arcsec)"); ax.set_ylabel("mean ellipticity component")
ax.set_title("Pooled tangential shear stack (19 clusters)"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax=axes[1]
p=PL[PL.kind=="planted"]; t=PL[PL.kind=="planted_truth"]
ax.errorbar(mid(p),p.et.values,yerr=p.et_boot.values,fmt="o-",color="#b03030",label="planted recovered")
ax.plot(mid(t),t.et.values,"k--",label="planted truth (bin mean)")
ax.axhline(0,color="k",lw=0.8); ax.set_xscale("log"); ax.set_xlabel("radius (arcsec)"); ax.set_ylabel("mean e_t")
ax.set_title("Catalogue-level planted-signal recovery"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{W}/figs/pooled_profiles.png",dpi=110); plt.close(fig)
# Fig2 per-cluster small multiples (et only points)
cids=sorted(PC.cid.unique())
fig,axes=plt.subplots(5,4,figsize=(12,10),sharex=True,sharey=True)
axes=axes.ravel()
for ax,cid in zip(axes,cids):
    d=PC[PC.cid==cid]
    if len(d)==0: ax.axis("off"); continue
    ax.errorbar(mid(d),d.et.values,yerr=d.et_boot.values,fmt="o-",color="#b03030",ms=4)
    ax.errorbar(mid(d),d.ex.values,yerr=d.ex_boot.values,fmt="s--",color="#3060b0",ms=3)
    ax.axhline(0,color="k",lw=0.7); ax.set_xscale("log"); ax.grid(alpha=0.3)
    ax.set_title(cid.replace("1049_","").replace("1061_","").replace("1062_","").replace("1084_","")[:34],fontsize=8)
for ax in axes[len(cids):]: ax.axis("off")
fig.suptitle("Per-cluster tangential (red) and 45deg (blue) profiles; x log radius arcsec, y mean component",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.97]); fig.savefig(f"{W}/figs/per_cluster_profiles.png",dpi=100); plt.close(fig)
for f in ["pooled_profiles.png","per_cluster_profiles.png"]:
    print(f, os.path.getsize(f"{W}/figs/{f}"))
# downscale pixel montage to staged-image limit if needed
try:
    from PIL import Image
    _p=f"{W}/figs/pixel_montage.png"
    if os.path.exists(_p) and os.path.getsize(_p)>140000:
        _im=Image.open(_p); _im.thumbnail((1100,1100)); _im=_im.convert("P",palette=1,colors=128); _im.save(_p,optimize=True); print("pixel_montage downscaled",os.path.getsize(_p))
except Exception as e: print("pixel resize skip",e)
