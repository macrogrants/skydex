import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters")
SD = os.path.join(ROOT, "skydex/muse_lmcclusters"); os.makedirs(SD, exist_ok=True)
cc = pd.read_csv(os.path.join(OUT, "control_counts.csv"))
inj = pd.read_csv(os.path.join(OUT, "injections.csv"))

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ax = axes[0]
labels, realv, ctrl_lo, ctrl_hi = [], [], [], []
for ch in ("A", "B"):
    for R in (15, 30, 60):
        col = f"R{R}"
        real = int(cc[(cc.label == "real") & (cc.channel == ch)][col].iloc[0])
        ctrl = cc[(cc.label.str.startswith("blockshuffle")) & (cc.channel == ch)][col].values
        if ch == "B":
            ctrl = np.concatenate([ctrl, cc[(cc.label.str.startswith("magshuffle"))][col].values])
        labels.append(f"{ch}{R}"); realv.append(real); ctrl_lo.append(ctrl.min()); ctrl_hi.append(ctrl.max())
x = np.arange(len(labels))
ax.bar(x, realv, color="#257de0", label="real (date A)")
ax.errorbar(x, [(a+b)/2 for a, b in zip(ctrl_lo, ctrl_hi)],
            yerr=(np.array(ctrl_hi)-np.array(ctrl_lo))/2, fmt="o", color="#d33", label="controls (range)")
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=45, ha="right")
ax.set_ylabel("peaks above frozen threshold"); ax.set_title("Real vs control peak counts")
ax.legend(fontsize=8); ax.grid(axis="y", alpha=0.3)

ax = axes[1]
for (ch, R), g in inj.groupby(["channel", "R_arcsec"]):
    if ch == "B" or R == 15:
        ax.plot(g.N_inj, g.frac, marker="o", label=f"{ch} R{int(R)}")
ax.set_xlabel("injected sources"); ax.set_ylabel("recovered fraction (20 trials)")
ax.set_title("Injection recovery"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(SD, "search_summary.png"), dpi=110)
_ED = os.path.join(SD, "roman-lmc-young-cluster-search-limits"); os.makedirs(_ED, exist_ok=True)
fig.savefig(os.path.join(_ED, "search_summary.png"), dpi=110)
print("saved", os.path.getsize(os.path.join(SD, "search_summary.png")))
