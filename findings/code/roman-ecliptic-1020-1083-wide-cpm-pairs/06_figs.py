import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_eclipticwidebin")
import glob
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
from common import STRAT_NAMES
W="work/muse_eclipticwidebin"; os.makedirs(f"{W}/figs",exist_ok=True)
def shrink(path,cap=140000):
    if os.path.getsize(path)<=cap: return
    im=Image.open(path).convert("RGB")
    for s in (0.8,0.65,0.5,0.4):
        j=f"{W}/figs/_tmp.jpg"; im.resize((int(im.width*s),int(im.height*s))).save(j,quality=82)
        if os.path.getsize(j)<=cap:
            im.resize((int(im.width*s),int(im.height*s))).save(path); return
    Image.open(j).save(path)
summ=pd.read_csv(f"{W}/summary_counts.csv")
a=summ[summ.tier=="A"].set_index("stratum").loc[STRAT_NAMES].reset_index()
x=np.arange(5); w=0.25
fig,ax=plt.subplots(figsize=(8,4))
ax.bar(x-w,a.real,width=w,label="real")
ax.bar(x,a.C1_mean,width=w,label="C1 displaced mean")
ax.bar(x+w,a.C2_mean,width=w,label="C2 PM-scramble mean")
for i,r in a.iterrows():
    ax.errorbar(i-w,r.C1_mean,yerr=r.C1_sd,fmt="none",color="black",lw=1)
    ax.errorbar(i+w,r.C2_mean,yerr=r.C2_sd,fmt="none",color="black",lw=1)
ax.set_xticks(x); ax.set_xticklabels(STRAT_NAMES); ax.set_ylabel("Tier A pairs")
ax.set_title("Ecliptic 1020/1083 wide CPM pairs: Tier A real vs controls per density stratum\nU1 requires z>=3 on BOTH controls (frozen)")
ax.legend(); fig.tight_layout(); fig.savefig(f"{W}/figs/counts_real_vs_controls.png",dpi=100); plt.close(fig)
pool=pd.read_parquet(f"{W}/pool_ecliptic.parquet")
head=pd.read_csv(f"{W}/headline_candidates.csv")
fig,ax=plt.subplots(figsize=(9,5))
ax.scatter(pool.ra_roman,pool.dec_roman,s=2,c="0.7",label=f"pool ({len(pool)})")
if len(head):
    ax.scatter(head.ra_mid,head.dec_mid,s=70,facecolors="none",edgecolors="red",label=f"headline midpoints ({len(head)})")
    for _,r in head.iterrows(): ax.annotate(str(int(r["rank"])),(r.ra_mid,r.dec_mid),fontsize=7,color="red")
ax.set_xlabel("RA deg (all ecliptic subfields; gaps are unobserved sky)"); ax.set_ylabel("Dec deg")
ax.set_title("Ecliptic pool footprint (1020 stares + 1083 Orion/303) and headline midpoints")
ax.legend(); fig.tight_layout(); fig.savefig(f"{W}/figs/footprint_headline.png",dpi=100); plt.close(fig)
p=pd.read_parquet(f"{W}/pairs_all.parquet")
ta=p[p.tier=="A"] if len(p) else p
fig,ax=plt.subplots(figsize=(8,4.5))
if len(ta): ax.scatter(ta.sep,ta.dmu,s=12,c="0.6",alpha=0.7,label=f"Tier A ({len(ta)})")
if len(head): ax.scatter(head.sep,head.dmu,s=90,marker="x",c="red",label=f"headline ranked ({len(head)})")
ax.set_xlabel("separation arcsec"); ax.set_ylabel("dmu mas/yr"); ax.set_xlim(0,210); ax.set_ylim(0,3.2)
ax.set_title("Tier A pairs in ecliptic fields: separation vs PM difference (frozen gates)")
ax.legend(); fig.tight_layout(); fig.savefig(f"{W}/figs/sep_vs_dmu.png",dpi=100); plt.close(fig)
for f in glob.glob(f"{W}/figs/*.png")+glob.glob(f"{W}/figs/*.jpg"):
    shrink(f); print(f,os.path.getsize(f))
print("DONE06")
