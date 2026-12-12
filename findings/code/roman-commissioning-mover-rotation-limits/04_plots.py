import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
A=pd.read_csv("work/muse_spin/tracklets.csv"); R=pd.read_csv("work/muse_spin/period_results.csv")
def prep(g):
    g=g.sort_values("t_h").copy(); mu={}
    for f,gg in g.groupby("filt"):
        w=1/gg.ferr.values**2; mu[f]=np.average(gg.flux.values,weights=w)
    g["y"]=[(r.flux-mu[r.filt])/mu[r.filt] for r in g.itertuples()]
    g["s"]=[r.ferr/mu[r.filt] for r in g.itertuples()]
    return g
searchable=R[R.status!="NOT_SEARCHABLE_singleton_filters"].visit.tolist()
panels=[v for v in searchable]
n=len(panels); ncol=3; nrow=int(np.ceil(n/ncol))
fig,axes=plt.subplots(nrow,ncol,figsize=(11,2.4*nrow),squeeze=False)
for ax,vis in zip(axes.flat,panels):
    g=prep(A[A.visit==vis]); row=R[R.visit==vis].iloc[0]
    for f,gg in g.groupby("filt"):
        ax.errorbar(gg.t_h,gg.y,yerr=gg.s,fmt="o",ms=3,label=f,capthick=0.5)
    ax.axhline(0,color="k",lw=0.7); ax.set_title(f"{vis}  n={len(g)} span={g.t_h.max()-g.t_h.min():.2f}h\nbestP={row.best_period_h:.2f}h A={row.best_amp:.2f} dchi2={row.best_dchi2:.1f} (ctrl max {row.ctrl_max:.1f})",fontsize=8)
    ax.set_xlabel("hours from visit start",fontsize=8); ax.set_ylabel("(F-mu_filt)/mu_filt",fontsize=8); ax.tick_params(labelsize=7)
for ax in axes.flat[len(panels):]: ax.axis("off")
fig.suptitle("muse_spin: per-filter normalised catalogue light curves (searchable visits only; MOV-1020-B/C/D have 1 exposure/filter)",fontsize=10)
fig.tight_layout(rect=[0,0,1,0.97]); fig.savefig("work/muse_spin/lightcurves.png",dpi=110)
print("saved lightcurves.png")
# largest per-exposure fractional residuals for excess-scatter visits
for vis in ["MOV-1020-F-2026-09-15","SH-R1020-007-2026-10-24"]:
    g=prep(A[A.visit==vis]); g["z"]=g.y/g.s
    print(vis); print(g.reindex(g.z.abs().sort_values(ascending=False).index)[["exp_id","filt","t_h","y","s","z","image_flags"]].head(8).to_string(index=False))
