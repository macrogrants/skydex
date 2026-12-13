import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = "work/muse_smoothpfsc"
os.makedirs(f"{OUT}/figs", exist_ok=True)
counts = pd.read_csv(f"{OUT}/results/counts.csv", dtype={"prog": str})
cells = pd.read_csv(f"{OUT}/results/cells.csv", dtype={"prog": str, "cell": str})
W6CELLS = set(f"261p72x{x}y{y}" for x in range(34, 38) for y in range(64, 68))
ext_counts = counts[~counts.cell.isin(W6CELLS)]
ded = ext_counts[ext_counts.kernel == "dedup"]
fig, ax = plt.subplots(figsize=(7, 4.5)); ax.set_yscale("log")
for mode, col in (("real", "k"), ("rot180", "b"), ("invert", "r")):
    d = ded[ded["mode"] == mode].groupby("thresh")["n"].sum()
    assert len(d) > 0 and (d.values > 0).all(), (mode, "empty counts series")
    print("PLOT extension", mode, "x=", list(d.index), "y=", list(d.values), flush=True)
    ax.plot(d.index, d.values, "o-", label=mode, color=col)
ax.set_title("1084 extension (excluding wave-6 16 cells) deduped peaks")
ax.set_xlabel("S/N threshold"); ax.set_ylabel("count"); ax.legend(); ax.grid(alpha=0.3, which="both")
fig.tight_layout(); fig.savefig(f"{OUT}/figs/counts_real_vs_control.png", dpi=130); plt.close(fig)
# Wave-6 cited injection grid (for the entry figure; source cited in entry)
try:
    inj = pd.read_csv("work/muse_smoothdwarfs/results/injections.csv")
    piv = inj.pivot_table(index="Re", columns="mu_e", values="rec5", aggfunc="mean")
    fig, ax = plt.subplots(figsize=(7, 4))
    im = ax.imshow((1 - piv.values) * 100, vmin=0, vmax=100, cmap="viridis_r")
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            ax.text(j, i, f"{piv.values[i, j]:.2f}", ha="center", va="center", color="w", fontsize=11)
    ax.set_xticks(range(len(piv.columns)), piv.columns); ax.set_xlabel("mu_e F158 mag/arcsec2")
    ax.set_yticks(range(len(piv.index)), piv.index); ax.set_ylabel("Re arcsec")
    ax.set_title("Wave-6 injection recovery at S/N>=5 (cited; 10/config pooled)")
    fig.colorbar(im, label="missed %")
    fig.tight_layout(); fig.savefig(f"{OUT}/figs/recovery_grid.png", dpi=130); plt.close(fig)
except Exception as e:
    print("recovery fig skipped:", type(e).__name__, str(e)[:120], flush=True)
print("figs done")
