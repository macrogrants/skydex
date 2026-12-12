import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures: colour-colour plane (parent subsample + frozen box + known controls)
# and real-vs-control funnel. PNGs converted to webp (<150 KB each).
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
import io
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcpn"; S=f"{ROOT}/skydex/muse_lmcpn/roman-lmc-pn-colour-search-limits"
import os as _os; _os.makedirs(S,exist_ok=True)
P=pd.read_parquet(f"{W}/parent_all.parquet")
rng=np.random.default_rng(20261212)
sub=P.sample(min(30000,len(P)),random_state=20261212)
fig,ax=plt.subplots(figsize=(7,5.5))
ax.scatter(sub.c062_158,sub.c158_213,s=1,alpha=0.25,label="parent subsample (30k)")
ax.axvline(-0.90,color="r",lw=1.2); ax.axhline(-0.45,color="r",lw=1.2)
ax.fill_between([-3,-0.90],-0.45,1.2,color="r",alpha=0.08)
M=pd.read_csv(f"{W}/simbad_matched_staged.csv")
for ot,mk in [("PN","*"),("HII","s"),("Be*","^"),("Em*","v")]:
    s2=M[(M.otype==ot)&M.c158_213.notna()]
    if len(s2): ax.scatter(s2.c062_158,s2.c158_213,s=90,marker=mk,label=f"SIMBAD {ot} (n={len(s2)})",edgecolors="k",linewidths=0.4)
ax.set_xlim(-3,1.5); ax.set_ylim(-1.2,1.2)
ax.set_xlabel("F062-F158 (mag)"); ax.set_ylabel("F158-F213 (mag)")
ax.set_title("LMC 1006 colours: parent locus, frozen PN box corner (red), known controls")
ax.legend(fontsize=7,markerscale=1.2); fig.tight_layout()
fig.savefig(f"{W}/colour_colour.png",dpi=140); plt.close(fig)
C=pd.read_csv(f"{W}/control_counts.csv"); d=dict(zip(C.control,C.n))
fig,ax=plt.subplots(figsize=(7,4.5))
labels=["real","shift_red_+0.30","shift_red_+0.15","shift_blue_-0.15","shift_blue_-0.30","blue_mirror_ir","shuffle_mean"]
vals=[float(d.get(k,np.nan)) for k in labels]
ax.bar(labels,vals,color=["darkred" if k=="real" else "steelblue" for k in labels])
ax.set_yscale("log"); ax.set_ylabel("passers (log)"); ax.set_title("Frozen PN box: real vs shifted/mirror/shuffle controls")
for i,v in enumerate(vals): ax.text(i,v*1.15,f"{v:.0f}",ha="center",fontsize=8)
plt.setp(ax.get_xticklabels(),rotation=25,ha="right",fontsize=8); fig.tight_layout()
fig.savefig(f"{W}/funnel_controls.png",dpi=140); plt.close(fig)
def tow(png,name):
    im=Image.open(png).convert("RGB")
    if im.width>1100: im=im.resize((1100,int(im.height*1100/im.width)))
    im.save(f"{S}/{name}",quality=78,method=6)
    print(name, _os.path.getsize(f"{S}/{name}"),flush=True)
tow(f"{W}/colour_colour.png","colour_colour.webp"); tow(f"{W}/funnel_controls.png","funnel_controls.webp")
if _os.path.exists(f"{W}/pixel_montage.png"): tow(f"{W}/pixel_montage.png","pixel_montage.webp")
print("done figures")
