import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
lf=pd.read_csv("work/muse_clusterLF/results/lf_bins.csv")
summ=pd.read_csv("work/muse_clusterLF/results/cluster_summary.csv")
order=list(summ.cluster_id.values)
fig,axes=plt.subplots(5,4,figsize=(12,10),sharex=True,sharey=False)
axes=axes.flatten()
for ax,cid in zip(axes,order):
    d=lf[(lf.cluster_id==cid)&(lf["sample"]=="RS")].sort_values("mag_centre")
    prim=d[d.primary==True]; non=d[d.primary!=True]
    if len(d[d.excess.notna()])>0:
        ax.errorbar(prim.mag_centre,prim.excess,yerr=prim.sigma,fmt="o",ms=3,capsize=2,color="#b03030")
        if len(non)>0: ax.errorbar(non.mag_centre,non.excess,yerr=non.sigma,fmt="o",ms=3,mfc="none",capsize=2,color="#808080")
    ax.axhline(0,color="k",lw=0.7)
    srow=summ[summ.cluster_id==cid].iloc[0]
    ax.set_title(cid.replace("1049_","").replace("1062_","").replace("1084_","")[:34]+"\nRSsig="+("NA" if pd.isna(srow.RS_primary_significance) else format(float(srow.RS_primary_significance),".1f")),fontsize=7)
    ax.tick_params(labelsize=7)
fig.suptitle("Red-sequence LF excess in R=180 arcsec (filled=primary bins, open=flagged; errors incl control scatter)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.97])
figdir="work/muse_clusterLF/figs"
fig.savefig(figdir+"/lf_all.png",dpi=110)
plt.close(fig)
ann=pd.read_csv("work/muse_clusterLF/results/annuli.csv")
far=pd.read_csv("work/muse_clusterLF/results/lf_abell_far.csv")
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
d=lf[(lf.cluster_id=="Abell3128")&(lf["sample"]=="RS")].sort_values("mag_centre")
ax.errorbar(d.mag_centre,d.excess,yerr=d.sigma,fmt="o-",ms=4,label="R180, controls at 300 arcsec (frozen primary)",color="#b03030")
for RAP,col in [(180.0,"#257de0"),(600.0,"#2ca02c")]:
    f=far[(far.R_ap==RAP)&(far["sample"]=="RS")].sort_values("mag_lo")
    f=f[f.excess.notna()]
    if len(f): ax.errorbar(0.5*(f.mag_lo.values+f.mag_hi.values),f.excess.values,yerr=f.sigma.values,fmt="s-",ms=4,label="R"+str(int(RAP))+", far controls at 1200 arcsec (secondary)",color=col)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("m158 bin centre (AB)"); ax.set_ylabel("RS excess counts per 0.5 mag"); ax.legend(fontsize=8); ax.set_title("Abell 3128 red-sequence LF",fontsize=10)
ax=axes[1]
a=ann[ann.cluster_id=="Abell3128"]
rmid=0.5*(a.r_lo.values+a.r_hi.values)
ax.errorbar(rmid,a.RS_excess.values,yerr=a.RS_sigma.values,fmt="o-",ms=4,color="#b03030",label="RS annulus excess (frozen controls)")
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("annulus mid radius (arcsec)"); ax.set_ylabel("RS excess counts (all mags)"); ax.legend(fontsize=8); ax.set_title("Abell 3128 radial RS excess",fontsize=10)
fig.tight_layout(); fig.savefig(figdir+"/abell_detail.png",dpi=110); plt.close(fig)
for name in ["lf_all","abell_detail"]:
    im=Image.open(figdir+"/"+name+".png").convert("RGB")
    im.save(figdir+"/"+name+".webp",quality=82)
    print(name,"png",os.path.getsize(figdir+"/"+name+".png"),"webp",os.path.getsize(figdir+"/"+name+".webp"),flush=True)
