#!/usr/bin/env python3
import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows=list(csv.DictReader(open("work/muse_coverage/per_program.csv")))
rows_sorted=sorted(rows, key=lambda r:int(r["L2_exposures"]))
fig,axes=plt.subplots(1,2,figsize=(11,6),gridspec_kw={"width_ratios":[1.25,1]})
ax=axes[0]
cols=[]
for r in rows_sorted:
    if int(r["L3_coadd_files"])==0 and ("DARK" in r["L2_filters"] or r["L2_filters"]=="GRISM"): cols.append("#999999")
    elif int(r["L3_coadd_files"])==0: cols.append("#e07b39")
    else: cols.append("#3a6ea5")
ax.barh([r["program"] for r in rows_sorted],[int(r["L2_exposures"]) for r in rows_sorted],color=cols)
ax.set_xlabel("L2 exposures (distinct exposure bases, keys.tsv)")
ax.set_title("All 53 programs: L2 exposures\norange = imaging but zero L3/L4cell; grey = DARK/GRISM-only",fontsize=9)
ax.tick_params(labelsize=6)
ax=axes[1]
xs=[int(r["L2_cal_detexp"]) for r in rows]; ys=[int(r["L4_cat_detexp"]) for r in rows]
ax.scatter(xs,ys,c=cols if len(cols)==len(xs) else "#3a6ea5")
# cols order is sorted rows; redo aligned:
ax.clear()
for r in rows:
    if int(r["L3_coadd_files"])==0 and ("DARK" in r["L2_filters"] or r["L2_filters"]=="GRISM"): c="#999999"
    elif int(r["L3_coadd_files"])==0: c="#e07b39"
    else: c="#3a6ea5"
    ax.scatter(int(r["L2_cal_detexp"]),int(r["L4_cat_detexp"]),c=c,s=18)
lim=[1,60000]; ax.plot(lim,lim,"k--",lw=1)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel("L2 cal detector-exposures"); ax.set_ylabel("L4 detector-cat detector-exposures")
ax.set_title("L2 vs L4 detector-exposures (per program)\npoints below diagonal = GRISM/PRISM/DARK L2-only share",fontsize=9)
ax.tick_params(labelsize=8)
fig.tight_layout()
fig.savefig("work/muse_coverage/fig_audit.png",dpi=110)
plt.close(fig)
from PIL import Image
im=Image.open("work/muse_coverage/fig_audit.png").convert("RGB")
im.save("work/muse_coverage/fig_audit.webp",quality=82,method=6)
print("png",os.path.getsize("work/muse_coverage/fig_audit.png"),"webp",os.path.getsize("work/muse_coverage/fig_audit.webp"))
