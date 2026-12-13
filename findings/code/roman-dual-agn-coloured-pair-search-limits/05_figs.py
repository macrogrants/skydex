import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, glob
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"; FIG=f"{BASE}/work/muse_dualagn/figs"; os.makedirs(FIG,exist_ok=True)
# 1 controls bar chart
c2b=pd.read_csv(f"{OUT}/controls02b_summary.csv",dtype={"prog":str})
summ=json.load(open(f"{OUT}/pairs_summary.json"))
fig,axes=plt.subplots(1,2,figsize=(10,4.2),sharey=False)
for ax,(prog,tier) in zip(axes,[("1062","1062P"),("1084","1084A")]):
    r=c2b[(c2b.prog==prog)].iloc[0]; old=summ["controls"][f"{prog}_{tier}"]
    labels=["real","C1a label-\nperm","C1b uniform","C2 displaced\n300as","C3 colour\nscramble","C4 shifted\nbox"]
    vals=[r.real_dedup_pairs,r.C1a_mean,r.C1b_mean,old["C2_mean"],r.C3_mean,old["C4_shiftbox_pairs"]]
    cols=["k","tab:blue","tab:cyan","tab:green","tab:orange","tab:purple"]
    ax.bar(labels,vals,color=cols); ax.set_yscale("log"); ax.set_ylabel("pairs 1-10 arcsec"); ax.set_title(f"{prog} {tier} AB (log)"); ax.tick_params(axis="x",labelsize=7)
    for i,v in enumerate(vals): ax.text(i,v*1.15,f"{v:.0f}",ha="center",fontsize=8)
fig.tight_layout(); fig.savefig(f"{FIG}/controls.webp",dpi=110); plt.close(fig)
# 2 sky maps
fig,axes=plt.subplots(1,2,figsize=(10,4.5))
for ax,(prog,tier) in zip(axes,[("1062","1062P"),("1084","1084A")]):
    B=pd.read_parquet(f"{OUT}/box_{prog}_{tier}.parquet"); B=B[B.magtier.isin(["A","B"])]
    ax.scatter(B.ra,B.dec,s=1,alpha=0.4,label="box members AB")
    P=pd.read_csv(f"{OUT}/pixel_sample_members.csv",dtype={"prog":str}); P=P[P.prog==prog]
    if len(P): ax.scatter(P.ra,P.dec,s=35,facecolors="none",edgecolors="red",label="pixel sample")
    if prog=="1062": ax.scatter([58.757],[ -49.619],marker="x",s=120,c="magenta",label="dense cells x37y49/50 centre")
    ax.set_title(f"{prog} {tier} members"); ax.set_xlabel("RA deg"); ax.set_ylabel("Dec deg"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{FIG}/skymaps.webp",dpi=110); plt.close(fig)
# 3 montage of cutouts (first 40 pixel systems present)
files=sorted(glob.glob(f"{BASE}/work/muse_dualagn/cutouts/DA*.png"))
if files:
    thumbs=[]
    for f in files[:40]:
        im=Image.open(f).convert("RGB"); im.thumbnail((360,180)); thumbs.append(im)
    W=max(t.width for t in thumbs); H=max(t.height for t in thumbs); cols=5; rows=int(np.ceil(len(thumbs)/cols))
    mon=Image.new("RGB",(W*cols,H*rows),"white")
    for i,t in enumerate(thumbs): mon.paste(t,((i%cols)*W,(i//cols)*H))
    mon.save(f"{FIG}/montage40.webp",quality=80); print("montage",mon.size,flush=True)
print("DONE05",flush=True)
