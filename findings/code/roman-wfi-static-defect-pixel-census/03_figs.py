import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_hotpix"; SD="skydex/muse_hotpix/roman-wfi-static-defect-pixel-census"
os.makedirs(SD,exist_ok=True)
rows=list(csv.DictReader(open(f"{OUT}/per_detector.csv")))
det=np.array([int(r["det"]) for r in rows])
hot=np.array([float(r["frac_hot"]) for r in rows])*1e6
warm=np.array([float(r["frac_warm"]) for r in rows])*1e6
dq=np.array([float(r["dq_frac_hot"])+float(r["dq_frac_warm"]) for r in rows])*1e6
fig,ax=plt.subplots(1,2,figsize=(11,4))
ax[0].bar(det-0.2,hot,width=0.4,label="empirical HOT (med sig>=20)")
ax[0].bar(det+0.2,warm,width=0.4,label="empirical WARM (10-20)")
ax[0].plot(det,dq,"k.",label="DQ static HOT+WARM per 1e6 px")
ax[0].set_xlabel("WFI detector"); ax[0].set_ylabel("pixels per 1e6 detector pixels"); ax[0].set_yscale("log"); ax[0].legend(fontsize=7); ax[0].set_title("Static defect fractions by detector")
rec=np.array([float(r["rec_hw"]) for r in rows]); false=np.array([float(r["false_hw"]) for r in rows])
ax[1].scatter(rec,false); ax[1].set_xlabel("DQ HOT/WARM recovery of empirical static"); ax[1].set_ylabel("static DQ HOT/WARM not empirical-static (fraction)"); ax[1].set_title("DQ vs empirical overlap, per detector")
for d,x,y in zip(det,rec,false): ax[1].annotate(str(d),(x,y),fontsize=6)
fig.tight_layout(); fig.savefig(f"{SD}/per_detector.png")
from PIL import Image; Image.open(f"{SD}/per_detector.png").convert("RGB").save(f"{SD}/per_detector.webp",lossless=False,quality=85)
sigs=[]
for d in range(1,19):
    z=np.load(f"{OUT}/static_wfi{d:02d}.npz")
    if len(z["medsig"]): sigs.append(z["medsig"])
sigs=np.concatenate(sigs) if sigs else np.array([1.0])
fig,ax=plt.subplots(figsize=(7,4)); ax.hist(np.log10(sigs),bins=40); ax.set_xlabel("log10 median sigN (empirical static pixels)"); ax.set_ylabel("pixels"); ax.set_title("Empirical static pixel significance distribution")
fig.tight_layout(); fig.savefig(f"{SD}/sig_dist.png")
from PIL import Image; Image.open(f"{SD}/sig_dist.png").convert("RGB").save(f"{SD}/sig_dist.webp",lossless=False,quality=85)
print("figs done",len(sigs))
