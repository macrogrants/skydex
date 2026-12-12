import os, json
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="./work/muse_orionvars"
sel=json.load(open(os.path.join(OUT,"selection_summary.json")))
boot=json.load(open(os.path.join(OUT,"bootstrap_summary.json")))["bootstrap"]
p=pd.read_csv(os.path.join(OUT,"pixel_top50.csv"))
filts=["f062","f106","f146","f158","f213"]
real=[sel["pass_by_filt"].get(f,0)/sel["quality_by_filt"][f]*100 for f in filts]
bootr=[np.mean([b["by_filt"].get(f,0) for b in boot])/sel["quality_by_filt"][f]*100 for f in filts]
fig,ax=plt.subplots(figsize=(7,4.2))
x=np.arange(len(filts)); w=0.38
ax.bar(x-w/2,real,w,label="real pass rate")
ax.bar(x+w/2,bootr,w,label="ensemble bootstrap (mean of 3)")
ax.set_xticks(x); ax.set_xticklabels([f.upper() for f in filts]); ax.set_ylabel("pass fraction (%)")
ax.set_title("Within-night pass rate by filter: real vs ensemble bootstrap\n(F146 includes 1028-epoch groups; see entry)")
ax.legend(); fig.tight_layout(); fig.savefig(os.path.join(OUT,"pass_rate_by_filter.png"),dpi=160)
fig2,ax2=plt.subplots(figsize=(7,4.6))
ax2.scatter(p.dm_cat,p.dm_pix,c=np.where(p.has1028,"tab:red","tab:blue"),s=45,edgecolor="k",linewidth=0.4)
lim=[0,4]; ax2.plot(lim,lim,"k--",lw=1,label="1:1")
ax2.plot(lim,[v+0.3 for v in lim],"k:",lw=1); ax2.plot(lim,[v-0.3 for v in lim],"k:",lw=1,label="+-0.3 mag (frozen pixel tolerance)")
ax2.set_xlim(0,4); ax2.set_ylim(0,5.2); ax2.set_xlabel("catalogue dm_range (mag)"); ax2.set_ylabel("pixel aperture dm_range (mag)")
ax2.set_title("Top-50 catalogue passers: pixel aperture range vs catalogue range\n(red = includes a 1028-epoch detection; 0 of 50 within tolerance)")
ax2.legend(); fig2.tight_layout(); fig2.savefig(os.path.join(OUT,"pixel_check_top50.png"),dpi=160)
print("figs done; median dm_pix",float(p.dm_pix.median()),"real",real,"boot",bootr)
