import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters"); SD = os.path.join(ROOT, "skydex/muse_oldclusters"); os.makedirs(SD, exist_ok=True)
cc = pd.read_csv(os.path.join(OUT, "control_counts.csv")); inj = pd.read_csv(os.path.join(OUT, "injections.csv"))
fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
ax = axes[0]; labels=[]; realv=[]; lo=[]; hi=[]
for ch in ("F","M"):
    for R in (15,30,60):
        col=f"R{R}"; real=int(cc[(cc.label=="real")&(cc.channel==ch)][col].iloc[0])
        ctrl=np.concatenate([cc[(cc.label.str.startswith("blockshuffle"))&(cc.channel==ch)][col].values,
                             cc[(cc.label.str.startswith("magshuffle"))&(cc.channel==ch)][col].values])
        labels.append(f"{ch}{R}"); realv.append(real); lo.append(ctrl.min()); hi.append(ctrl.max())
x=np.arange(len(labels)); ax.bar(x, realv, color="#c2571b", label="real (date A)")
ax.errorbar(x, [(a+b)/2 for a,b in zip(lo,hi)], yerr=(np.array(hi)-np.array(lo))/2, fmt="o", color="#333333", label="controls range")
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=45, ha="right"); ax.set_ylabel("peaks above frozen threshold")
ax.set_title("Real vs control peak counts (F faint-old, M RGB)"); ax.legend(fontsize=8); ax.grid(axis="y", alpha=0.3)
ax = axes[1]
for (ch,R), g in inj.groupby(["channel","R_arcsec"]):
    if ch=="F" or R==15: ax.plot(g.N_inj, g.frac, marker="o", label=f"{ch} R{int(R)}")
ax.set_xlabel("injected sources"); ax.set_ylabel("recovered fraction (20 trials)"); ax.set_title("Injection recovery"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax = axes[2]
pcf = os.path.join(OUT, "positive_control.csv")
if os.path.exists(pcf):
    pc = pd.read_csv(pcf); named = pc[pc.named_old]
    ax.bar(range(len(named)), named.above_frozen_any.astype(int), color="#257de0")
    ax.set_xticks(range(len(named))); ax.set_xticklabels([f"{n} R{int(r)}" for n,r in zip(named.name, named.R_arcsec)], rotation=60, ha="right", fontsize=7)
    ax.set_ylabel("above frozen F/M threshold (1=yes)"); ax.set_title("Positive control: named old GCs"); ax.grid(axis="y", alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(SD, "search_summary.png"), dpi=110)
print("saved", os.path.getsize(os.path.join(SD, "search_summary.png")))
# density map panel from sample (log counts) for work/
samp = pd.read_parquet(os.path.join(OUT, "sample.parquet"))
fig2, axes2 = plt.subplots(1,2, figsize=(11,4.5), sharex=True, sharey=True)
for ax, (lo_m,hi_m,title) in zip(axes2, [(20.5,22.5,"F faint-old 20.5<mag<=22.5"),(18.5,20.5,"M RGB 18.5<mag<=20.5")]):
    sub = samp[(samp.mag>lo_m)&(samp.mag<=hi_m)]
    H, xe, ye = np.histogram2d(sub.xi, sub.eta, bins=[160,160])
    ax.imshow(np.log10(H.T+1), origin="lower", extent=[xe[0],xe[-1],ye[0],ye[-1]], aspect="equal", cmap="viridis")
    ax.set_title(title); ax.set_xlabel("xi (arcsec)"); ax.set_ylabel("eta (arcsec)")
fig2.suptitle("Program 1018 date-A point-source density by old-channel magnitude range")
fig2.tight_layout(); fig2.savefig(os.path.join(OUT, "density_maps.png"), dpi=110)
print("density_maps", os.path.getsize(os.path.join(OUT, "density_maps.png")))
