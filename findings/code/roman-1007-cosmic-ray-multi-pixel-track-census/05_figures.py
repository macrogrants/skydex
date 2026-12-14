#!/usr/bin/env python3
"""Figures from summary.json + distribution CSVs (RULES.md). PNG <150KB each.
Cells shown side by side; nothing pooled across cells or filters."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WORK = "work/muse_1007tracks"
os.makedirs(f"{WORK}/figs", exist_ok=True)
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]
CELLS = ["A", "B", "C", "D"]
def cell_lab(h):
    return f"{h['cell']} p{h['pointing']} {h['filt'].upper()}"

labels = []; rates = []; errs = []; classes = []
for h in head:
    labels.append(cell_lab(h)); rates.append(h["rate"]); errs.append(h["err"]); classes.append(h["cls"])
fig, ax = plt.subplots(figsize=(10, 4.2))
xpos = [CELLS.index(h["cell"]) for h in head]
for k, (clsn, col) in enumerate([("TRACK", "tab:blue"), ("PAIR", "tab:orange"), ("COMPACT", "tab:green")]):
    idx = [i for i, c in enumerate(classes) if c == clsn]
    ax.bar([xpos[i] + (k - 1) * 0.26 for i in idx], [rates[i] for i in idx], 0.26,
           yerr=[errs[i] for i in idx], capsize=2, label=clsn, color=col)
ax.axhline(0, color="k", lw=0.8)
ax.set_ylabel("apparent net rate per 10^6 pixel-s")
ax.set_title("1007 multi-pixel apparent net rates by class and cell (TRACK/PAIR are upper bounds on CR rates)")
uniq = []
for h in head:
    lab = cell_lab(h)
    if lab not in uniq:
        uniq.append(lab)
ax.set_xticks(range(4)); ax.set_xticklabels(uniq, fontsize=9)
ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(f"{WORK}/figs/fig_rates.png", dpi=110); plt.close(fig)

size_rows = list(csv.DictReader(open(f"{WORK}/size_distribution.csv")))
elong_rows = list(csv.DictReader(open(f"{WORK}/elongation_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for k, cell in enumerate(CELLS):
    vals = [sum(int(r["net"]) for r in size_rows if r["cell"] == cell and int(r["npix"]) == npix) for npix in range(2, 7)]
    axes[0].bar(np.arange(5) + (k - 1.5) * 0.18, vals, 0.18, label=f"cell {cell}")
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_xticks(np.arange(5)); axes[0].set_xticklabels([2, 3, 4, 5, 6])
axes[0].set_xlabel("cluster npix (clean, all classes)"); axes[0].set_ylabel("net counts (real-inv)")
axes[0].set_title("Size distribution by cell"); axes[0].legend(fontsize=8)
elbins = ["0.0-1.5", "1.5-1.8", "1.8-2.5", "2.5-inf"]
for k, cell in enumerate(CELLS):
    vals = [sum(int(r["net"]) for r in elong_rows if r["cell"] == cell and r["elong_bin"] == eb) for eb in elbins]
    axes[1].bar(np.arange(4) + (k - 1.5) * 0.18, vals, 0.18, label=f"cell {cell}")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_xticks(np.arange(4)); axes[1].set_xticklabels(elbins, fontsize=8)
axes[1].set_xlabel("elongation bin (npix 3-6)"); axes[1].set_ylabel("net counts")
axes[1].set_title("Elongation distribution by cell"); axes[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_morph.png", dpi=110); plt.close(fig)

ori = list(csv.DictReader(open(f"{WORK}/orientation_distribution.csv")))
fig, axes = plt.subplots(2, 2, figsize=(10, 5.2), sharey=True)
cellmeta = {"A": "p00 F062", "B": "p00 F146", "C": "p16 F062", "D": "p16 F146"}
for ax, cell in zip(axes.ravel(), CELLS):
    rr = [0] * 6; ii = [0] * 6
    for r in ori:
        if r["cell"] == cell and r["cls"] == "TRACK":
            b = int(r["pa_bin30"].split("-")[0]) // 30
            rr[b] = int(r["n_real"]); ii[b] = int(r["n_inv"])
    x = np.arange(6)
    ax.bar(x - 0.2, rr, 0.4, label="real"); ax.bar(x + 0.2, ii, 0.4, label="inverted")
    ax.set_title(f"cell {cell} {cellmeta[cell]}", fontsize=9)
    ax.set_xlabel("PA bin (deg)", fontsize=8); ax.set_xticks(x)
    ax.set_xticklabels(["0", "30", "60", "90", "120", "150"], fontsize=7)
axes[0, 0].set_ylabel("clean counts"); axes[1, 0].set_ylabel("clean counts")
axes[0, 0].legend(fontsize=8)
fig.suptitle("TRACK orientation (detector PA, 30-deg bins), per cell")
fig.tight_layout(rect=[0, 0, 1, 0.94]); fig.savefig(f"{WORK}/figs/fig_orientation.png", dpi=110); plt.close(fig)
for f in ("fig_rates.png", "fig_morph.png", "fig_orientation.png"):
    p = f"{WORK}/figs/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
