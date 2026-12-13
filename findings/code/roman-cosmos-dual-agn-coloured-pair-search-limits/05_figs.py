import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, glob
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
# Provenance: adapted from code/muse_dualagn/05_figs.py (read-only reuse), single field 1049.
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagncosm/results"; FIG=f"{BASE}/work/muse_dualagncosm/figs"
import os as _os; _os.makedirs(FIG,exist_ok=True)
c=pd.read_csv(f"{OUT}/controls_summary.csv",dtype={"prog":str}).iloc[0]
fig,ax=plt.subplots(figsize=(7.5,4.2))
labels=["real","C1a label-\nperm","C1b uniform","C2 displaced\n300as","C3 colour\nscramble*","C4 shifted\nbox +0.7"]
vals=[c.real,c.C1a_mean,c.C1b_mean,c.C2_mean,c.C3_mean,c.C4_shift_p07_pairs]
cols=["k","tab:blue","tab:cyan","tab:green","tab:orange","tab:purple"]
ax.bar(labels,vals,color=cols); ax.set_yscale("log"); ax.set_ylabel("pairs 1-10 arcsec"); ax.set_title("1049 1049S AB (log); *C3 degenerate with C1a (single colour)")
ax.tick_params(axis="x",labelsize=7)
for i,v in enumerate(vals): ax.text(i,v*1.15,f"{v:.0f}",ha="center",fontsize=8)
fig.tight_layout(); fig.savefig(f"{FIG}/controls.webp",dpi=110); plt.close(fig)
fig,ax=plt.subplots(figsize=(7.5,4.5))
B=pd.read_parquet(f"{OUT}/box_1049_1049S.parquet"); B=B[B.magtier.isin(["A","B"])]
ax.scatter(B.ra,B.dec,s=1,alpha=0.4,label="box members AB")
P=pd.read_csv(f"{OUT}/pixel_sample_members.csv",dtype={"prog":str})
if len(P): ax.scatter(P.ra,P.dec,s=35,facecolors="none",edgecolors="red",label="pixel sample")
ax.set_title("1049 1049S members"); ax.set_xlabel("RA deg"); ax.set_ylabel("Dec deg"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{FIG}/skymaps.webp",dpi=110); plt.close(fig)
files=sorted(glob.glob(f"{BASE}/work/muse_dualagncosm/cutouts/DC*.png"))
if files:
    thumbs=[]
    for f in files[:40]:
        im=Image.open(f).convert("RGB"); im.thumbnail((240,120)); thumbs.append(im)
    W=max(t.width for t in thumbs); H=max(t.height for t in thumbs); cols=5; rows=int(np.ceil(len(thumbs)/cols))
    mon=Image.new("RGB",(W*cols,H*rows),"white")
    for i,t in enumerate(thumbs): mon.paste(t,((i%cols)*W,(i//cols)*H))
    mon.save(f"{FIG}/montage40.webp",quality=55)
    _m=Image.open(f"{FIG}/montage40.webp").convert("RGB"); _m.thumbnail((1000,800)); _m.save(f"{FIG}/montage40.webp",quality=45)
    print("montage",_m.size,flush=True)
print("DONE05",flush=True)
