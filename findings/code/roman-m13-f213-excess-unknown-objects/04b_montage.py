import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Rebuild pixel montage with v2 verdicts in titles (cut positions from pixel_checks.csv).
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,"code/muse_m13213excess")
import calcut
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
R=pd.read_csv(f"{W}/pixel_checks.csv"); V=pd.read_csv(f"{W}/pixel_checks_v2.csv")
vmap={(round(float(a),9),round(float(b),9)):bool(c) for a,b,c in zip(V.ra,V.dec,V.pixel_pass_v2)}
items=list(R.index[:12]); fig,axes=plt.subplots(3,4,figsize=(10,7.5)); axes=axes.ravel()
for j,n in enumerate(items):
    ax=axes[j]; ax.axis("off"); r=R.loc[n]
    try:
        exp=r.exp_f158; det=r.det_f158; xc=int(round(float(r.x_f158))); yc=int(round(float(r.y_f158)))
        key=f"roman/public/1055/L2/{exp}_{det}_f158_cal.asdf"
        co=calcut.fetch_cutout(None,None,xc,yc,half=15,want_dq=False,key=key)
        data=co["data"].astype(float); v=np.nanpercentile(data,[1,99.5])
        ax.imshow(data,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower"); ax.plot(15,15,"r+",ms=8)
    except Exception as e:
        ax.set_facecolor("#cccccc"); ax.text(0.5,0.5,f"fetch fail {type(e).__name__}",transform=ax.transAxes,ha="center")
    pv2=vmap.get((round(float(r.ra),9),round(float(r.dec),9)),False)
    ax.set_title(f"{float(r.ra):.4f} {float(r.dec):+.4f} v2pass={pv2}",fontsize=8)
fig.tight_layout(); fig.savefig(f"{W}/pixel_montage_v2.png",dpi=110)
print("wrote pixel_montage_v2.png",flush=True)
