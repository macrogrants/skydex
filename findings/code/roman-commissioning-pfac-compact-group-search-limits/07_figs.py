import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
os.makedirs("work/muse_compactgroups/figs",exist_ok=True)
def towebp(png,webp,q=85):
    im=Image.open(png).convert("RGB"); im.save(webp,quality=q,method=6)
res=json.load(open("work/muse_compactgroups/group_summary.json"))
sec=json.load(open("work/muse_compactgroups/secondary_summary.json"))
# Fig1 real vs controls counts
fig,axes=plt.subplots(1,2,figsize=(10,4))
p=res["P21"]
ax=axes[0]
labels=["PFAC P21\nreal","randomised-z\nC1 mean","displaced\nC2a mean"]
vals=[p["primary"],p["C1_mean"],p["C2a_mean"]]; errs=[0,p["C1_sd"],p["C2a_sd"]]
ax.bar(labels,vals,yerr=errs,capsize=3); ax.set_ylabel("primary compact groups (N>=4)"); ax.set_title("PFAC 1084, P21 tier"); ax.tick_params(axis="x",labelsize=8)
ax=axes[1]
labels2=["1049 real","1049 mag-\nshuffle","1049 displ.","1062 real","1062 mag-\nshuffle","1062 displ."]
vals2=[sec["1049"]["primary"],sec["1049"]["D2_magshuffle_mean"],sec["1049"]["D1_displaced_mean"],sec["1062"]["primary"],sec["1062"]["D2_magshuffle_mean"],sec["1062"]["D1_displaced_mean"]]
errs2=[0,sec["1049"]["D2_magshuffle_sd"],sec["1049"]["D1_displaced_sd"],0,sec["1062"]["D2_magshuffle_sd"],sec["1062"]["D1_displaced_sd"]]
ax.bar(labels2,vals2,yerr=errs2,capsize=3); ax.set_title("Angular-only secondary"); ax.tick_params(axis="x",labelsize=7)
fig.suptitle("Real compact-group counts vs controls (error bars = control sd)")
fig.tight_layout(); fig.savefig("work/muse_compactgroups/figs/fig_real_vs_controls.png",dpi=150); plt.close(fig)
towebp("work/muse_compactgroups/figs/fig_real_vs_controls.png","work/muse_compactgroups/figs/fig_real_vs_controls.webp")
# Fig2 Dmax vs dzrange_Ut for P21 components>=4
try:
    df=pd.read_csv("work/muse_compactgroups/components_ge4_P21.csv")
    fig,ax=plt.subplots(figsize=(7,5))
    if len(df):
        sc=ax.scatter(df.Dmax,df.dzrange/(0.086*(1+df.zmean)),c=df.primary.astype(int),s=60,cmap="viridis",vmin=0,vmax=1)
        for x,y,t in zip(df.Dmax,df.dzrange/(0.086*(1+df.zmean)),df.index):
            ax.annotate(str(int(t)),(x,y),fontsize=7)
        fig.colorbar(sc,ax=ax,label="primary (1=yes)")
    ax.axvline(40,color="r",ls="--",label="primary Dmax<=40 arcsec")
    ax.set_xlabel("Dmax = max pairwise separation (arcsec)"); ax.set_ylabel("dz range / Ut, Ut=0.086(1+zmean)")
    ax.set_title("PFAC P21 components N>=4 (index labels)"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig("work/muse_compactgroups/figs/fig_dmax_dz.png",dpi=150); plt.close(fig)
    towebp("work/muse_compactgroups/figs/fig_dmax_dz.png","work/muse_compactgroups/figs/fig_dmax_dz.webp")
except Exception as e:
    print("fig2 fail",e)
try: towebp("work/muse_compactgroups/pixel_montage.png","work/muse_compactgroups/figs/montage10.webp",q=82)
except Exception as e: print("montage webp fail",e)
try: towebp("work/muse_compactgroups/stamps/zoom_edge.png","work/muse_compactgroups/figs/zoom_edge.webp",q=82)
except Exception as e: print("zoom webp fail",e)
for f in ["fig_real_vs_controls.webp","fig_dmax_dz.webp","montage10.webp","zoom_edge.webp"]:
    p=f"work/muse_compactgroups/figs/{f}"; print(f, os.path.getsize(p) if os.path.exists(p) else "missing")
