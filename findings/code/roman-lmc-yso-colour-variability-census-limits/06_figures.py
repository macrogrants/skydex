import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures: colour-colour locus+box, funnel controls, variability plane,
# pixel montage (converted to webp). Verifies each panel by pixel statistics.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcyso"; S=f"{ROOT}/skydex/muse_lmcyso/roman-lmc-yso-colour-variability-census-limits"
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
df=pd.read_parquet(f"{W}/parentS.parquet",columns=["ra","dec","m_f158","in_parentU","c106_158","c158_213","c158_184"])
U=df[df.in_parentU==True]
sub=U.iloc[::25]
P=pd.read_csv(f"{W}/passers_U.csv")
sim=pd.read_csv(f"{W}/simbad_matched_cone060.csv")
yso=sim[(sim.otype=="Y*O")&(np.isfinite(sim.c158_213.values))]
# 1 colour-colour
fig,ax=plt.subplots(figsize=(7,5.2))
ax.scatter(sub.c106_158.values,sub.c158_213.values,s=1,alpha=0.25,color="gray",label=f"Tier U subsample n={len(sub)}")
ax.scatter(P.c106_158.values,P.c158_213.values,s=7,color="red",alpha=0.7,label=f"C passers n={len(P)}")
if len(yso): ax.scatter(yso.c106_158.values,yso.c158_213.values,s=45,facecolor="none",edgecolor="blue",linewidth=1.2,label=f"SIMBAD Y*O matched n={len(yso)}")
ax.axhline(0.10,color="k",lw=1.2); ax.axhline(0.30,color="k",lw=1,ls="--"); ax.axvline(-0.40,color="k",lw=1.2)
ax.text(-0.38,0.16,"primary C corner",fontsize=8); ax.text(-0.38,0.34,"strong tier",fontsize=8)
ax.set_xlim(-1.0,1.2); ax.set_ylim(-0.9,0.9); ax.set_xlabel("F106-F158 (mag)"); ax.set_ylabel("F158-F213 (mag)")
ax.set_title("LMC Tier-U colour-colour locus and frozen red-excess box"); ax.legend(fontsize=8,markerscale=2); fig.tight_layout()
fig.savefig(f"{W}/colour_colour.png",dpi=130); plt.close(fig)
Image.open(f"{W}/colour_colour.png").convert("RGB").save(f"{S}/colour_colour.webp",quality=82)
checkimg(f"{S}/colour_colour.webp")
# 2 funnel
C=pd.read_csv(f"{W}/control_counts.csv")
def cn(name):
    r=C[C.control==name]; return float(r.n.iloc[0]) if len(r) else np.nan
labels=["real C","shift -0.30","shift -0.15","shift +0.15","shift +0.30","shuffle C","blue mirror","real CV","shuffle CV","mirror CV"]
vals=[cn("real_C_TierU"),cn("shift_-0.30_C"),cn("shift_-0.15_C"),cn("shift_+0.15_C"),cn("shift_+0.30_C"),cn("shuffle_C_mean"),cn("blue_mirror_C"),cn("real_CV_TierU"),cn("shuffle_CV_mean"),cn("blue_mirror_CV")]
fig,ax=plt.subplots(figsize=(8,4.6))
bars=ax.bar(range(len(labels)),vals,color=["red" if i==0 else "darkred" if i==7 else "steelblue" for i in range(len(labels))])
ax.set_yscale("log"); ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels,rotation=35,ha="right",fontsize=8)
for i,v in enumerate(vals): ax.text(i,max(v,1)*1.25,f"{v:.0f}",ha="center",fontsize=8)
ax.set_ylabel("Tier-U count (log)"); ax.set_title("Frozen-box counts: real vs shifted, shuffled and mirror controls"); fig.tight_layout()
fig.savefig(f"{W}/funnel_controls.png",dpi=130); plt.close(fig)
Image.open(f"{W}/funnel_controls.png").convert("RGB").save(f"{S}/funnel_controls.webp",quality=82)
checkimg(f"{S}/funnel_controls.webp")
# 3 variability plane
fig,ax=plt.subplots(figsize=(7,5))
psub=P.iloc[::1]
ax.scatter(sub.c158_213.values,np.zeros(len(sub)),s=1,color="white",alpha=0)
ax.scatter(P.c158_213.values,P.d21.values,s=8,color="gray",alpha=0.65,label=f"C passers n={len(P)}")
cv=P[P.V21==True]
if len(cv): ax.scatter(cv.c158_213.values,cv.d21.values,s=70,color="red",edgecolor="k",label=f"CV passers n={len(cv)}")
ax.axhline(0.25,color="k",ls="--",lw=1); ax.axhline(-0.25,color="k",ls="--",lw=1)
ax.set_xlabel("F158-F213 colour excess (mag)"); ax.set_ylabel("corrected D21 = E2-E1 (mag)"); ax.set_title("Colour passers vs 1018 cross-epoch variability")
ax.set_ylim(-0.6,0.6); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(f"{W}/variability_plane.png",dpi=130); plt.close(fig)
Image.open(f"{W}/variability_plane.png").convert("RGB").save(f"{S}/variability_plane.webp",quality=82)
checkimg(f"{S}/variability_plane.webp")
# 4 pixel montage from 04 (regenerate check only)
mont=f"{W}/pixel_montage.png"
assert _os.path.exists(mont)
Image.open(mont).convert("RGB").save(f"{S}/pixel_montage.webp",quality=82)
_px=pd.read_csv(f"{W}/pixel_checks.csv")
print(f"pixel montage passers amended={int(_px.pixel_pass_amended.sum())} frozen={int(_px.pixel_pass.sum())}",flush=True)
checkimg(f"{S}/pixel_montage.webp")
print("DONE06 figures")
