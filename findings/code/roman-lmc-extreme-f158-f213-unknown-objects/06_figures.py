import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures: colour-colour locus+box, funnel controls, colour-magnitude,
# pixel montage (converted to webp). Verifies each panel by pixel statistics.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ROOT="the project root"; W=f"{ROOT}/work/muse_lmc213excess"
SID="roman-lmc-extreme-f158-f213-unknown-objects"
S=f"{ROOT}/skydex/muse_lmc213excess/{SID}"
import os as _os; _os.makedirs(S,exist_ok=True)
def checkimg(path):
    im=np.asarray(Image.open(path).convert("L"),dtype=float)
    h,w=im.shape; stats=[]
    for i in range(2):
        for j in range(2):
            q=im[h*i//2:h*(i+1)//2, w*j//2:w*(j+1)//2]
            stats.append((round(float(np.std(q)),1),round(float(np.mean(q)),1)))
    sz=_os.path.getsize(path)
    print(f"FIG {path} size={sz} quadrants(std,mean)={stats}",flush=True)
    assert sz<145000, path
    assert max(s[0] for s in stats)>10, "blank figure "+path
    return stats
df=pd.read_parquet(f"{W}/parentS.parquet",columns=["ra","dec","m_f158","in_parentP","c106_158","c158_213","c158_184"])
U=df[df.in_parentP==True]
sub=U.iloc[::25]
P=pd.read_csv(f"{W}/passers_P.csv")
sim=pd.read_csv(f"{W}/simbad_matched_cone060all.csv")
mi=sim[(sim.otype=="Mi*")&(np.isfinite(sim.c158_213.values))]
# 1 colour-colour
fig,ax=plt.subplots(figsize=(7,5.2))
ax.scatter(sub.c106_158.values,sub.c158_213.values,s=1,alpha=0.25,color="gray",label=f"TierP subsample n={len(sub)}")
if len(P): ax.scatter(P.c106_158.values,P.c158_213.values,s=60,color="red",edgecolor="k",label=f"box X passers n={len(P)}")
if len(mi): ax.scatter(mi.c106_158.values,mi.c158_213.values,s=45,facecolor="none",edgecolor="blue",linewidth=1.2,label=f"SIMBAD Mi* matched (joined rows) n={len(mi)}")
ax.axhline(0.60,color="k",lw=1.2); ax.axhline(0.30,color="k",lw=1,ls="--")
ax.text(-0.95,0.66,"box X threshold F158-F213=+0.60 (plus F158-F184>=+0.30, 3 sigma, nn>=1.2as)",fontsize=8)
ax.set_xlim(-1.2,2.2); ax.set_ylim(-0.9,1.6); ax.set_xlabel("F106-F158 (mag)"); ax.set_ylabel("F158-F213 (mag)")
ax.set_title("LMC TierP colour-colour locus and frozen extreme box X"); ax.legend(fontsize=8,markerscale=2); fig.tight_layout()
fig.savefig(f"{W}/colour_colour.png",dpi=130); plt.close(fig)
Image.open(f"{W}/colour_colour.png").convert("RGB").save(f"{S}/colour_colour.webp",quality=82)
checkimg(f"{S}/colour_colour.webp")
# 2 funnel
C=pd.read_csv(f"{W}/control_counts.csv")
def cn(name):
    r=C[C.control==name]; return float(r.n.iloc[0]) if len(r) else np.nan
labels=["real X","shift -0.30","shift -0.15","shift +0.15","shift +0.30","shuffle X","blue mirror","locus no-sig"]
vals=[cn("real_X_TierP"),cn("shift_-0.30_TierP"),cn("shift_-0.15_TierP"),cn("shift_+0.15_TierP"),cn("shift_+0.30_TierP"),cn("shuffle_X_mean"),cn("blue_mirror_TierP"),cn("locus_nosig_TierP")]
fig,ax=plt.subplots(figsize=(8,4.6))
ax.bar(range(len(labels)),[max(v,0.3) for v in vals],color=["red" if i==0 else "steelblue" for i in range(len(labels))])
ax.set_yscale("log"); ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels,rotation=35,ha="right",fontsize=8)
for i,v in enumerate(vals): ax.text(i,max(v,0.3)*1.3,f"{v:.0f}",ha="center",fontsize=8)
ax.set_ylabel("TierP count (log)"); ax.set_title("Frozen extreme box X: real vs shifted, shuffled and mirror controls"); fig.tight_layout()
fig.savefig(f"{W}/funnel_controls.png",dpi=130); plt.close(fig)
Image.open(f"{W}/funnel_controls.png").convert("RGB").save(f"{S}/funnel_controls.webp",quality=82)
checkimg(f"{S}/funnel_controls.webp")
# 3 colour-magnitude
fig,ax=plt.subplots(figsize=(7,5))
ax.scatter(sub.m_f158.values,sub.c158_213.values,s=1,alpha=0.25,color="gray",label=f"TierP subsample n={len(sub)}")
if len(P): ax.scatter(P.m_f158.values,P.c158_213.values,s=70,color="red",edgecolor="k",label=f"box X passers n={len(P)}")
ax.axhline(0.60,color="k",lw=1.2); ax.axvline(18.0,color="k",ls="--",lw=1)
ax.text(18.1,0.68,"TierP starts at F158=18 (saturation below)",fontsize=8)
ax.set_xlabel("F158 (AB mag)"); ax.set_ylabel("F158-F213 (mag)"); ax.set_title("Extreme F158-F213 colour versus F158 magnitude (TierP)")
ax.set_xlim(17.5,23.5); ax.set_ylim(-0.9,1.6); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(f"{W}/colour_mag.png",dpi=130); plt.close(fig)
Image.open(f"{W}/colour_mag.png").convert("RGB").save(f"{S}/colour_mag.webp",quality=82)
checkimg(f"{S}/colour_mag.webp")
# 4 pixel montage
mont=f"{W}/pixel_montage.png"
assert _os.path.exists(mont)
Image.open(mont).convert("RGB").save(f"{S}/pixel_montage.webp",quality=82)
_px=pd.read_csv(f"{W}/pixel_checks.csv")
print(f"pixel montage primary pass={int(_px.pixel_pass.sum())}/{len(_px)}",flush=True)
checkimg(f"{S}/pixel_montage.webp")
print("DONE06 figures")
