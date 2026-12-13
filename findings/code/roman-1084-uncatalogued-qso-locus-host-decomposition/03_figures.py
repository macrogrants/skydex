import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
BASE="the project root"; OUT=f"{BASE}/work/muse_qsohosts/results"; ST=f"{BASE}/work/muse_qsohosts/stamps"
M=pd.read_csv(f"{OUT}/measurements.csv",dtype={"prog":str})
G=pd.read_csv(f"{OUT}/growth.csv",dtype={"prog":str})
try: P=pd.read_csv(f"{OUT}/planted.csv")
except Exception: P=pd.DataFrame()
S=pd.read_csv(f"{OUT}/sample.csv",dtype={"prog":str})
F=M[(M.filt=="f158")&(M.status=="ok")].copy()
order=["TARGET","QSO_POS","STAR_M","STAR_POS","GAL_M","GAL_POS"]
# fig1 strip fh
fig,ax=plt.subplots(figsize=(8,4.2))
rng=np.random.default_rng(7)
for i,g in enumerate(order):
    d=F[F.group==g]
    if not len(d): continue
    y=rng.normal(0,0.06,len(d))
    ax.errorbar(d.fh.values,i+y,yerr=d.sigma_fh.values,fmt="o",ms=5,capsize=2,label=g)
ax.axvline(0.15,color="r",ls="--",label="HOST-DETECTED fh threshold 0.15")
ax.set_yticks(range(len(order))); ax.set_yticklabels(order); ax.set_xlabel("F158 host fraction fh = A_host/(A_pt+A_host) (2-component fit)")
ax.set_title("Host fraction by group (F158)"); ax.set_xlim(-0.1,1.05); ax.legend(fontsize=7,ncol=3); fig.tight_layout()
fig.savefig(f"{OUT}/fig_fh_by_group.png",dpi=110); plt.close(fig)
# fig2 growth medians f158
cols=[("g2","0.11"),("g3","0.17"),("g5","0.28"),("g8","0.44"),("g13","0.72"),("g20","1.10")]
fig,ax=plt.subplots(figsize=(7,4.2))
for g in ["TARGET","STAR_M","GAL_M","QSO_POS"]:
    d=G[(G.filt=="f158")&(G.group==g)]
    if not len(d): continue
    vals=[np.nanmedian(d[c]) for c,_ in cols]
    ax.plot([float(a) for _,a in cols],vals,"o-",label=g)
    # star growth median for TARGET pts
for cname,lab in [("star_g2","PSF star (median, TARGET stamps)")]:
    d=G[(G.filt=="f158")&(G.group=="TARGET")]
    ax.plot([float(a) for _,a in cols],[np.nanmedian(d[c]) for c,_ in cols],"k--o",label=lab)
ax.set_xlabel("aperture radius (arcsec)"); ax.set_ylabel("enclosed flux fraction (norm. at 1.10 arcsec)")
ax.set_title("Growth curves F158 (medians)"); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(f"{OUT}/fig_growth.png",dpi=110); plt.close(fig)
# fig3 planted
if len(P):
    fig,ax=plt.subplots(figsize=(7,4.2))
    for h,col in [(0.12,"b"),(0.27,"g"),(0.60,"r")]:
        d=P[P.h_true==h]; ax.scatter(d.fh_true,d.fh_meas,s=14,c=col,label=f"h={h}")
    ax.plot([-0.05,0.6],[-0.05,0.6],"k--"); ax.axhline(0.15,color="gray",ls=":")
    ax.set_xlabel("planted fh_true"); ax.set_ylabel("measured fh (F158)"); ax.set_title("Planted point+host recovery"); ax.legend()
    fig.tight_layout(); fig.savefig(f"{OUT}/fig_planted.png",dpi=110); plt.close(fig)
# fig4 montage f158 stamps 61px crop
sel=S[S.group.isin(["TARGET","QSO_POS","GAL_POS","STAR_POS"])].copy()
fig,axes=plt.subplots(5,4,figsize=(10,12))
axes=axes.ravel(); k=0
for r in sel.itertuples():
    if k>=len(axes): break
    p=f"{ST}/{r.cid}_f158.npz"
    if not os.path.exists(p): continue
    z=np.load(p); st=z["stamp141"]; fcx=int(z["fcx"]); fcy=int(z["fcy"])
    crop=st[fcy-30:fcy+31,fcx-30:fcx+31]
    ax=axes[k]; ax.imshow(np.log10(np.clip(crop,1,None)),origin="lower",cmap="viridis")
    ax.plot(30,30,"r+",ms=8); ax.set_title(f"{r.group} {r.cid}",fontsize=7); ax.set_xticks([]); ax.set_yticks([]); k+=1
for j in range(k,len(axes)): axes[j].axis("off")
fig.suptitle("F158 L3 stamps (61 px = 3.4 arcsec crop, log10 of sky-subtracted counts, + = fit centre)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig_montage.png",dpi=100); plt.close(fig)
print("figs done; F158 stamp objects in montage",k)
for f in ["fig_fh_by_group.png","fig_growth.png","fig_planted.png","fig_montage.png"]:
    p=f"{OUT}/{f}"; print(f, os.path.getsize(p) if os.path.exists(p) else "MISSING")
