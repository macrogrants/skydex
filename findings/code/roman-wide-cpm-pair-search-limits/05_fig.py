import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pathlib
ROOT=pathlib.Path("the project root"); D=ROOT/"skydex/muse_widepairs/roman-wide-cpm-pair-search-limits"; D.mkdir(parents=True,exist_ok=True)
samples=["COSMOS_final\n(76 stars)","EDFS candidates\n(10 stars)","Kepler772\n(772 stars)"]
real=[7,0,2]; scr=[3.50,0.0,5.70]; sd=[1.76,0.0,1.72]
fig,ax=plt.subplots(figsize=(7,4))
x=range(3)
ax.bar([i-0.2 for i in x],[r for r in real],width=0.4,label="real pairs passing frozen cuts",color="#333333")
ax.bar([i+0.2 for i in x],scr,width=0.4,label="position-scrambled controls (×20, mean ± sd)",color="#bbbbbb")
ax.errorbar([i+0.2 for i in x],scr,yerr=sd,fmt="none",ecolor="black",capsize=4)
for i,(r,s) in enumerate(zip(real,scr)): ax.text(i-0.2,r+0.15,str(r),ha="center",fontsize=10); ax.text(i+0.2,s+0.15,f"{s:.1f}",ha="center",fontsize=10)
ax.set_xticks(list(x)); ax.set_xticklabels(samples)
ax.set_ylabel("pairs at 10–200 arcsec, dmu ≤ max(3σ, 6 mas/yr)")
ax.set_title("Wide co-moving pairs: real vs scrambled controls (vetted lists only)")
ax.legend(fontsize=8); ax.set_ylim(0,9)
fig.tight_layout(); fig.savefig(D/"pair_counts.webp",dpi=110); fig.savefig("the project root/work/muse_widepairs/tables/pair_counts.png",dpi=110)
print("written",D/"pair_counts.webp",(D/"pair_counts.webp").stat().st_size)
