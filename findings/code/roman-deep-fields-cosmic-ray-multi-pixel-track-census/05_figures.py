#!/usr/bin/env python3
"""Figures from summary.json + distribution CSVs (RULES.md). PNG <150KB each."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WORK = "work/muse_deepcosmictracks"
os.makedirs(f"{WORK}/figs", exist_ok=True)
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]

# --- fig1: headline net rates TRACK/PAIR/COMPACT ---
labels, rates, errs, classes = [], [], [], []
for h in head:
    lab = f"{h['prog']} {h['filt']}" + (f" {h['date'][5:]}" if h["date"] else "")
    labels.append(lab); rates.append(h["rate"]); errs.append(h["err"]); classes.append(h["cls"])
fig, ax = plt.subplots(figsize=(11, 4.2))
x = np.arange(len(labels)); w = 0.26
for k, (clsn, col) in enumerate([("TRACK", "tab:blue"), ("PAIR", "tab:orange"), ("COMPACT", "tab:green")]):
    idx = [i for i, c in enumerate(classes) if c == clsn]
    ax.bar([i + (k - 1) * w for i in idx], [rates[i] for i in idx], w,
           yerr=[errs[i] for i in idx], capsize=2, label=clsn, color=col)
ax.axhline(0, color="k", lw=0.8)
ax.set_ylabel("net rate per 10^6 pixel-s")
ax.set_title("Multi-pixel cluster net rates by class (frozen pooling rule)")
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=55, ha="right", fontsize=7)
ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(f"{WORK}/figs/fig_rates.png", dpi=110); plt.close(fig)

# --- fig2: size x elong net ---
size_rows = list(csv.DictReader(open(f"{WORK}/size_distribution.csv")))
elong_rows = list(csv.DictReader(open(f"{WORK}/elong_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
progs = [1049, 1084, 1062]
for k, prog in enumerate(progs):
    xs = np.arange(5)
    vals = []
    for npix in range(2, 7):
        tot = sum(int(r["net"]) for r in size_rows if int(r["prog"]) == prog and int(r["npix"]) == npix)
        vals.append(tot)
    axes[0].bar(xs + (k - 1) * 0.25, vals, 0.25, label=f"p{prog}")
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_xticks(np.arange(5)); axes[0].set_xticklabels([2, 3, 4, 5, 6])
axes[0].set_xlabel("cluster npix (clean, all classes)"); axes[0].set_ylabel("net counts (real-inv)")
axes[0].set_title("Size distribution"); axes[0].legend(fontsize=8)
elbins = ["0.0-1.5", "1.5-1.8", "1.8-2.5", "2.5-inf"]
for k, prog in enumerate(progs):
    vals = []
    for eb in elbins:
        tot = sum(int(r["net"]) for r in elong_rows if int(r["prog"]) == prog and r["elong_bin"] == eb)
        vals.append(tot)
    axes[1].bar(np.arange(4) + (k - 1) * 0.25, vals, 0.25, label=f"p{prog}")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_xticks(np.arange(4)); axes[1].set_xticklabels(elbins, fontsize=8)
axes[1].set_xlabel("elongation bin (npix 3-6)"); axes[1].set_ylabel("net counts")
axes[1].set_title("Elongation distribution"); axes[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_morph.png", dpi=110); plt.close(fig)

# --- fig3: orientation TRACK ---
ori = list(csv.DictReader(open(f"{WORK}/orientation_distribution.csv")))
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
for ax, prog in zip(axes, progs):
    rr = [0] * 6; ii = [0] * 6
    for r in ori:
        if int(r["prog"]) == prog and r["cls"] == "TRACK":
            b = int(r["pa_bin30"].split("-")[0]) // 30
            rr[b] = int(r["n_real"]); ii[b] = int(r["n_inv"])
    x = np.arange(6)
    ax.bar(x - 0.2, rr, 0.4, label="real")
    ax.bar(x + 0.2, ii, 0.4, label="inverted")
    ax.set_title(f"p{prog} TRACK"); ax.set_xlabel("PA bin (deg)"); ax.set_xticks(x)
    ax.set_xticklabels(["0", "30", "60", "90", "120", "150"], fontsize=7)
axes[0].set_ylabel("clean counts"); axes[0].legend(fontsize=8)
fig.suptitle("TRACK orientation (detector PA, 30-deg bins)")
fig.tight_layout(rect=[0, 0, 1, 0.92]); fig.savefig(f"{WORK}/figs/fig_orientation.png", dpi=110); plt.close(fig)
for f in ("fig_rates.png", "fig_morph.png", "fig_orientation.png"):
    p = f"{WORK}/figs/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
