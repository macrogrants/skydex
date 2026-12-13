import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Density maps (ratio + coverage, cluster centres overplotted) and real-vs-
control super-fraction figure. usage: 03_figs.py"""
import sys, json, warnings
warnings.simplefilter("ignore")
sys.path.insert(0,"code/muse_superclusters")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sclib import load_field
os.makedirs("work/muse_superclusters/figs",exist_ok=True)
try:
    inv=pd.read_csv("work/muse_superclusters/cluster_inventory.csv")
except Exception:
    inv=pd.DataFrame(columns=["prog","ra","dec","source"])
for prog in ["1049","1062","1084"]:
    F=load_field(prog)
    cent=pd.read_csv(f"work/muse_superclusters/centres_{prog}.csv")
    ratio=np.where(cent.eligible.values,cent.ratio_full.values,np.nan).reshape(F["ny"],F["nx"])
    cov=cent.covfrac.values.reshape(F["ny"],F["nx"])
    sup=cent.super_full.values.reshape(F["ny"],F["nx"])
    fig,axes=plt.subplots(1,2,figsize=(11,4.2))
    im=axes[0].imshow(ratio,origin="lower",extent=[F["gx"][0],F["gx"][-1],F["gy"][0],F["gy"][-1]],vmin=0.5,vmax=1.8,cmap="viridis",aspect="auto")
    axes[0].contour(F["gx"],F["gy"],sup,levels=[0.5],colors="red",linewidths=1.2)
    if len(inv):
        ci=inv[inv.prog.astype(str)==prog]
        for src,mark,col in [("verified_matched_le180as","*","gold"),("unverified_pixel_classified","x","white")]:
            s=ci[ci.source==src]
            if len(s):
                x=(s.ra.values-F["ra0"])*F["cosd"]*60; y=(s.dec.values-F["dec0"])*60
                axes[0].scatter(x,y,marker=mark,c=col,s=90 if mark=="*" else 25,edgecolors="k",linewidths=0.4,zorder=5)
    axes[0].set_title(f"{prog} density ratio N/Nmed (R=20 arcmin)\ngold*=verified cluster, x=unverified, red=super>=1.40")
    axes[0].set_xlabel("x arcmin (tangent)"); axes[0].set_ylabel("y arcmin"); fig.colorbar(im,ax=axes[0],shrink=0.85)
    im2=axes[1].imshow(cov,origin="lower",extent=[F["gx"][0],F["gx"][-1],F["gy"][0],F["gy"][-1]],vmin=0,vmax=1,cmap="Blues",aspect="auto")
    axes[1].contour(F["gx"],F["gy"],sup,levels=[0.5],colors="red",linewidths=1.2)
    axes[1].set_title(f"{prog} depth-qualified coverage fraction\neligible: cov>=0.90 and no bright star within 2 arcmin")
    axes[1].set_xlabel("x arcmin (tangent)"); fig.colorbar(im2,ax=axes[1],shrink=0.85)
    fig.tight_layout(); fig.savefig(f"work/muse_superclusters/figs/density_{prog}.png",dpi=110); plt.close(fig)
    print("fig",prog,flush=True)
fig,ax=plt.subplots(figsize=(8,4.2))
x=np.arange(3); w=0.26
for k,(name,col) in enumerate([("real","#1f77b4"),("uniform","#ff7f0e"),("stratified","#2ca02c")]):
    vals=[]; errs=[]
    for i,prog in enumerate(["1049","1062","1084"]):
        c=json.load(open(f"work/muse_superclusters/controls_{prog}.json"))
        if name=="real": vals.append(c["real"]["super_frac"]); errs.append(0.0)
        else: vals.append(c[name]["super_frac_mean"]); errs.append(c[name]["super_frac_sd"])
    ax.bar(x+(k-1)*w,vals,w,yerr=errs,capsize=3,label=name,color=col)
ax.set_xticks(x); ax.set_xticklabels(["1049 COSMOS","1062 EDFS","1084 PFAC"])
ax.set_ylabel("super-threshold fraction of eligible centres\n(N>=1.40x median, R=20 arcmin)")
ax.set_title("Large-scale projected overdensity: real vs shuffled controls (20 each)")
ax.legend(); fig.tight_layout(); fig.savefig("work/muse_superclusters/figs/controls_superfrac.png",dpi=110); plt.close(fig)
print("done")
