import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore"); import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=pd.read_csv("work/muse_intrastars/results/cluster_summary.csv")
P=pd.read_csv("work/muse_intrastars/results/pooled.csv")
sec=pd.read_csv("work/muse_intrastars/results/secondary_bins.csv")
M=S[(S.measured==True)&(S.headline_eligible==True)].copy()
M["sig_d"]=M.sig/M.A_arcsec2*3600; M["e_d"]=M.E/M.A_arcsec2*3600
M=M.sort_values("e_d")
fig,ax=plt.subplots(figsize=(9,6))
y=np.arange(len(M))
ax.errorbar(M.e_d,y,xerr=M.sig_d,fmt="o",ms=4,capsize=2)
ax.axvline(0,color="k",lw=1)
pa=P[P.control=="all"].iloc[0]
ax.axvline(pa.dens,color="r",lw=1.5,label=f"pooled {pa.dens:.3f} +- {pa.sig_dens:.3f}")
ax.axvspan(pa.dens-pa.sig_dens,pa.dens+pa.sig_dens,color="r",alpha=0.12)
ax.set_yticks(y); ax.set_yticklabels([f"{r.cluster_id} ({int(r.prog)})" for r in M.itertuples()],fontsize=6)
ax.set_xlabel("intracluster point-like density excess (per arcmin$^2$, 20.0<=m158<=24.5)")
ax.set_title("muse_intrastars: real zone minus rotated+offset controls")
ax.legend(fontsize=8); fig.tight_layout()
fig.savefig("work/muse_intrastars/figs/forest.png",dpi=130); plt.close(fig)
# secondary pooled by bin (using secrows E/sig sums over measured clusters)
fig,ax=plt.subplots(figsize=(8,4.5))
elig=set(M.cluster_id.astype(str))
for bn,g in sec[sec.cluster_id.astype(str).isin(elig)].groupby("bin"):
    g=g[np.isfinite(g.E)]
    E=g.E.sum(); sg=np.sqrt((g.sig**2).sum()); A=g.A.sum()
    ax.errorbar(E/A*3600,[bn],xerr=sg/A*3600,fmt="o",capsize=3,label=bn)
ax.axvline(0,color="k",lw=1); ax.set_xlabel("pooled density excess per arcmin$^2$")
ax.set_title("secondary magnitude bins (same estimator; no pass test)"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("work/muse_intrastars/figs/secondary.png",dpi=130); plt.close(fig)
from PIL import Image
import glob
for p in glob.glob("work/muse_intrastars/figs/*.png"):
    im=Image.open(p).convert("RGB"); w=p[:-4]+".webp"; im.save(w,quality=82)
    print(p,os.path.getsize(p),"->",w,os.path.getsize(w),flush=True)
