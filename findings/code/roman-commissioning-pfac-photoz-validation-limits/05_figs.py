import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
os.makedirs("work/muse_photoz/figs",exist_ok=True)
te=pd.read_csv("work/muse_photoz/validation_test_photoz.csv"); tr=pd.read_csv("work/muse_photoz/validation_train_photoz.csv")
fig,ax=plt.subplots(figsize=(5.2,4.6))
ax.plot([0,0.55],[0,0.55],"k-",lw=1,label="1:1")
ax.scatter(tr.z_spec,tr.z_phot,s=16,c="0.65",label="train apparent (n=61)",zorder=2)
ax.scatter(te.z_spec,te.z_phot,s=28,c="tab:red",edgecolors="k",lw=0.4,label="held-out test (n=61)",zorder=3)
ax.set_xlabel("DESI spectroscopic z"); ax.set_ylabel("kNN colour photo-z")
ax.set_xlim(0,0.55); ax.set_ylim(0,0.55); ax.legend(fontsize=8,loc="upper left"); ax.grid(alpha=0.3)
ax.set_title("PFAC 1084 colour photo-z validation (test never fitted)",fontsize=10)
fig.tight_layout(); fig.savefig("work/muse_photoz/figs/fig_validation.png",dpi=130); plt.close(fig)
S=pd.read_parquet("work/muse_photoz/sample_photoz.parquet"); js=json.load(open("work/muse_photoz/fit_summary.json"))
rng=np.random.RandomState(7); sub=S.sample(min(8000,len(S)),random_state=7)
fig,ax=plt.subplots(figsize=(5.6,4.4))
ax.scatter(sub.m_f158,sub.d1,s=3,c="0.7",alpha=0.5,label="sample (8,000 shown)")
o=S[S.d1>50]; ax.scatter(o.m_f158,o.d1,s=10,c="tab:red",label="d1>50 (bright-star artefacts)")
ax.axhline(js["D_out"],color="tab:red",lw=1.5,label=f"D_out={js['D_out']:.2f} (3x train LOO median)")
ax.axvline(js["train_m158_max"],color="tab:blue",lw=1.2,ls="--",label=f"train max m_F158={js['train_m158_max']:.1f}")
ax.set_yscale("log"); ax.set_xlabel("aper02 F158 magnitude"); ax.set_ylabel("nearest-train colour distance d1 (RMS, standardised)")
ax.legend(fontsize=8); ax.grid(alpha=0.3,which="both"); ax.set_title("Colour distance from DESI training locus vs magnitude",fontsize=10)
fig.tight_layout(); fig.savefig("work/muse_photoz/figs/fig_d1mag.png",dpi=130); plt.close(fig)
for name in ["fig_validation","fig_d1mag"]:
    im=Image.open(f"work/muse_photoz/figs/{name}.png").convert("RGB"); im.save(f"work/muse_photoz/figs/{name}.webp",quality=82,method=6)
    print(name, os.path.getsize(f"work/muse_photoz/figs/{name}.webp"))
im=Image.open("work/muse_photoz/pixel_montage_top20.png").convert("RGB"); im.thumbnail((1100,880)); im.save("work/muse_photoz/figs/montage_top20.webp",quality=80,method=6)
print("montage",os.path.getsize("work/muse_photoz/figs/montage_top20.webp"))
