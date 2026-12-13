import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, glob, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image

OUT="work/muse_keporphanx"; os.makedirs(f"{OUT}/figs",exist_ok=True)
real=pd.read_csv(f"{OUT}/rates_real.csv"); sh=pd.read_csv(f"{OUT}/rates_shifts.csv")
shg=sh.groupby("stratum").orphan_rate1.mean().rename("shift_mean")
real=real.merge(shg,on="stratum")
# Fig1 orphan fraction per stratum real vs shifted mean
fig,ax=plt.subplots(figsize=(7,4))
x=np.arange(len(real)); w=0.38
ax.bar(x-w/2, real.orphan_rate1, w, label="real")
ax.bar(x+w/2, real.shift_mean, w, label="shifted mean (4x +-30as)")
ax.set_xticks(x); ax.set_xticklabels(real.stratum, rotation=20, ha="right")
ax.set_ylabel("orphan fraction (no Gaia DR3/DR4 <=1as propagated)")
ax.set_title("Kepler-tile bright Roman sources: Gaia orphan rate per F146 stratum")
for xi,r in zip(x,real.itertuples()):
    ax.text(xi-w/2, r.orphan_rate1+0.01, f"{int(r.orphan1)}/{int(r.n)}", ha="center", fontsize=7)
ax.legend(); ax.set_ylim(0, max(1.05, real.orphan_rate1.max()*1.15))
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig_rates.png",dpi=110); plt.close(fig)

# Fig2 funnel
S=json.load(open(f"{OUT}/select_summary.json"))
steps=[("bright parents",S["bright_parents"]),("orphan <=1as",S["bright_orphan1"]),
       ("pass G2 far>2as",S["gate_counts"]["G2_far"]),("pass G3 noPMsuspect",S["gate_counts"]["G3_nopm"]),
       ("pass G4 nn>=2as",S["gate_counts"]["G4_nn"]),("pass G5 ndates>=2",S["gate_counts"]["G5_dates"]),
       ("eligible G1-G6",S["eligible"]),("pixel cap 40",S["cap_n"])]
fig,ax=plt.subplots(figsize=(7,4))
ax.barh([s[0] for s in steps][::-1],[s[1] for s in steps][::-1])
ax.set_xlabel("sources"); ax.set_title("Frozen gate funnel (bright parent)")
for i,v in enumerate([s[1] for s in steps][::-1]): ax.text(v+200,i,str(v),va="center",fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig_funnel.png",dpi=110); plt.close(fig)

# Fig3 contact sheet of pixel stamps (from pixel_log)
try:
    P=pd.read_csv(f"{OUT}/pixel_log.csv"); P=P[P.stamp.notna()&P.stamp.astype(str).str.endswith(".png")]
    files=sorted(P.stamp.tolist())
    if files:
        ims=[Image.open(f) for f in files[:40]]
        cols=8; rows=int(np.ceil(len(ims)/cols)); cell=200
        sheet=Image.new("RGB",(cols*cell,rows*cell),"white")
        for k,im in enumerate(ims):
            im2=im.resize((cell,cell))
            sheet.paste(im2,((k%cols)*cell,(k//cols)*cell))
        sheet.save(f"{OUT}/figs/fig_contact.png",optimize=True)
        print("contact",len(ims))
except Exception as e: print("contact fail",e)
for f in sorted(glob.glob(f"{OUT}/figs/*.png")):
    print(f, os.path.getsize(f))
