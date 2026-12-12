"""Figures for the blueforced follow-up entry: tentative forced cutouts (6 filters, best catalogued visit),
tentative per-visit forced fluxes, and point-tier pixel verdict summary.
Outputs webp in skydex/muse_blueforced/<entry>/ . L3 coadds range-read in memory only."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ENTRY="roman-commissioning-blue-compact-source-followup-limits"
OUTD="skydex/muse_blueforced/"+ENTRY; os.makedirs(OUTD,exist_ok=True)
def save(fig,name):
    png="work/muse_blueforced/"+name+".png"; fig.savefig(png,dpi=110); plt.close(fig)
    im=Image.open(png).convert("RGB"); im.save(os.path.join(OUTD,name+".webp"),"WEBP",quality=82)
    print(name, os.path.getsize(os.path.join(OUTD,name+".webp")))
# tentative cutouts
R=pd.read_csv("work/muse_blueforced/forced_percombo_1062.csv")
T=R[(R.is_tentative==True)&(R.catalogued==True)].copy()
x0,y0=4213.266,1737.7592
cat=pd.read_parquet("work/highz/cat/1062/057m50x58y65.parquet"); cat["visit"]=cat.visit.astype(str)
fig,axes=plt.subplots(2,3,figsize=(9,6))
for ax,filt in zip(axes.flat,["f062","f087","f106","f129","f158","f184"]):
    g=T[T.filt==filt].sort_values("sn02",ascending=False)
    if not len(g): ax.set_title(filt+" no data"); continue
    r=g.iloc[0]; arr=np.asarray(l3io.read_array(r.key,"data"))
    xi,yi=int(round(x0)),int(round(y0)); H=38
    sub=arr[yi-H:yi+H+1,xi-H:xi+H+1].astype("f8")
    sky=np.nanmedian(sub); s=np.arcsinh((sub-sky)/np.nanmax(np.arcsinh((sub-sky)/ (np.nanpercentile(sub-sky,99.9) if np.nanpercentile(sub-sky,99.9)!=0 else 1))))
    ax.imshow(np.arcsinh(sub-sky),origin="lower",cmap="viridis")
    ax.plot(H,H,"r+",ms=12,mew=2)
    gg=cat[(cat.visit==str(r.visit))&(cat.filt==filt)]
    if len(gg):
        dd=np.hypot(gg.x_centroid-x0,gg.y_centroid-y0); b=gg.iloc[int(np.argmin(dd))]
        ax.plot(b.x_centroid-(xi-H),b.y_centroid-(yi-H),"wo",ms=5,mfc="none")
    ax.set_title(filt+" visit "+str(r.visit)[-4:]+" SN=%.0f"%r.sn02,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    del arr
fig.suptitle("Tentative 1062 suspect RA 58.988976 Dec -48.994842: red cross = stacked catalogue position, white circle = per-filter catalogue centroid (best visit each)",fontsize=10)
fig.tight_layout(); save(fig,"tentative_forced_1062")
# tentative forced fluxes per visit
TT=R[(R.is_tentative==True)&(R.coverage_none==False)] if "coverage_none" in R else R[R.is_tentative==True]
fig,ax=plt.subplots(figsize=(8,4.2))
for filt,g in TT.groupby("filt"):
    ax.errorbar(g.visit.astype(str),g.f02_njy_ee,yerr=g.e02_njy/EE if False else None,marker="o",linestyle="none",label=filt)
ax.set_yscale("log"); ax.set_ylabel("forced EE-corrected f02 (nJy)"); ax.set_xlabel("visit"); ax.legend(fontsize=8,ncol=3)
ax.set_title("Tentative 1062: forced fixed-position fluxes by visit/filter",fontsize=11)
plt.setp(ax.get_xticklabels(),rotation=45,ha="right",fontsize=7); fig.tight_layout(); fig.subplots_adjust(left=0.10,right=0.97,top=0.90); save(fig,"tentative_forced_fluxes")
# point tier summary
V=pd.read_csv("work/muse_blueforced/point_pixel_verdicts_all.csv",dtype={"prog":str})
fig,axes=plt.subplots(1,2,figsize=(9,3.6),gridspec_kw={"width_ratios":[1,1.6]})
ct=pd.crosstab(V.prog,V["class"])
order=["POINTLIKE_CONFIRMED","EXTENDED_ANOMALY","ARTEFACT_OR_MISMATCH","INCONCLUSIVE"]
cols={"POINTLIKE_CONFIRMED":"tab:blue","EXTENDED_ANOMALY":"tab:red","ARTEFACT_OR_MISMATCH":"tab:orange","INCONCLUSIVE":"tab:gray"}
for i,prog in enumerate(["1062","1084","1049"]):
    left=0
    for cl in order:
        n=int(ct.loc[prog,cl]) if cl in ct.columns and prog in ct.index else 0
        axes[0].barh(prog,n,left=left,color=cols[cl],label=cl if i==0 else None); 
        if n: axes[0].text(left+n/2,i,str(n),ha="center",va="center",fontsize=8,color="white")
        left+=n
axes[0].set_xlabel("unique point-tier positions"); axes[0].legend(fontsize=7); axes[0].set_title("Pixel classes by program (111 unique)")
for i,prog in enumerate(["1062","1084","1049"]):
    g=V[V.prog==prog]; y=np.random.default_rng(7).normal(i,0.07,len(g))
    for cl in order:
        gg=g[g["class"]==cl]; axes[1].scatter(gg.median_R,np.random.default_rng(11).normal(i,0.07,len(gg)),s=18,color=cols[cl],label=cl if (prog=="1062" and cl=="POINTLIKE_CONFIRMED") else None)
axes[1].axvline(1.15,color="red",ls="--",lw=1); axes[1].axvline(0.80,color="red",ls=":",lw=1); axes[1].set_yticks([0,1,2]); axes[1].set_yticklabels(["1062","1084","1049"])
axes[1].set_xlabel("median growth ratio R to stellar control"); axes[1].set_title("Growth ratios (dashed = frozen 1.15)")
fig.tight_layout(); save(fig,"point_tier_pixels")
print("figures done")
