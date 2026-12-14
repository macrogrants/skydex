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

WORK = "work/muse_keptracks"
os.makedirs(f"{WORK}/figs", exist_ok=True)
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]

# fig1 headline rates
labels, rates, errs, classes = [], [], [], []
for h in head:
    lab = "pooled" if not h["date"] else h["date"][5:]
    labels.append(f"{h['cls']} {lab}"); rates.append(h["rate"]); errs.append(h["err"]); classes.append(h["cls"])
fig, ax = plt.subplots(figsize=(9, 4.0))
x = np.arange(len(labels))
cols = {"TRACK": "tab:blue", "PAIR": "tab:orange", "COMPACT": "tab:green"}
ax.bar(x, rates, 0.55, yerr=errs, capsize=3, color=[cols[c] for c in classes])
ax.axhline(0, color="k", lw=0.8)
ax.set_ylabel("net rate per 10^6 pixel-s")
ax.set_title("1087 F146 multi-pixel cluster net rates (frozen pooling rule)")
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_rates.png", dpi=110); plt.close(fig)

# fig2 per-detector TRACK + PAIR + COMPACT pooled net rates
perdet = S["perdetector"]
fig, ax = plt.subplots(figsize=(10, 4.0))
dets = np.arange(1, 19); w = 0.26
for k, (clsn, col) in enumerate([("TRACK", "tab:blue"), ("PAIR", "tab:orange"), ("COMPACT", "tab:green")]):
    vals = [next(r for r in perdet if r["det"] == d and r["cls"] == clsn) for d in dets]
    ax.bar(dets + (k - 1) * w, [v["rate"] for v in vals], w,
           yerr=[v["err"] for v in vals], capsize=2, label=clsn, color=col)
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("WFI detector"); ax.set_ylabel("pooled net rate per 10^6 pixel-s")
ax.set_title("1087 F146 per-detector multi-pixel net rates by morphology (pooled dates)")
ax.set_xticks(dets); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_perdetector.png", dpi=110); plt.close(fig)

# fig3 size + elongation
size_rows = list(csv.DictReader(open(f"{WORK}/size_distribution.csv")))
elong_rows = list(csv.DictReader(open(f"{WORK}/elong_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(10, 4.0))
vals = []
for npix in range(2, 7):
    vals.append(sum(int(r["net"]) for r in size_rows if int(r["npix"]) == npix))
axes[0].bar(np.arange(5), vals, 0.55, color="tab:blue")
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_xticks(np.arange(5)); axes[0].set_xticklabels([2, 3, 4, 5, 6])
axes[0].set_xlabel("cluster npix (clean, all classes)"); axes[0].set_ylabel("net counts (real-inv)")
axes[0].set_title("Size distribution")
elbins = ["0.0-1.5", "1.5-1.8", "1.8-2.5", "2.5-inf"]
vals2 = []
for eb in elbins:
    vals2.append(sum(int(r["net"]) for r in elong_rows if r["elong_bin"] == eb))
axes[1].bar(np.arange(4), vals2, 0.55, color="tab:orange")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_xticks(np.arange(4)); axes[1].set_xticklabels(elbins, fontsize=8)
axes[1].set_xlabel("elongation bin (npix 3-6)"); axes[1].set_ylabel("net counts")
axes[1].set_title("Elongation distribution")
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_morph.png", dpi=110); plt.close(fig)

# fig4 orientation
ori = list(csv.DictReader(open(f"{WORK}/orientation_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, clsn in zip(axes, ["TRACK", "PAIR"]):
    rr = [0] * 6; ii = [0] * 6
    for r in ori:
        if r["cls"] == clsn:
            b = int(r["pa_bin30"].split("-")[0]) // 30
            rr[b] = int(r["n_real"]); ii[b] = int(r["n_inv"])
    x = np.arange(6)
    ax.bar(x - 0.2, rr, 0.4, label="real"); ax.bar(x + 0.2, ii, 0.4, label="inverted")
    ax.set_title(f"1087 {clsn}"); ax.set_xlabel("PA bin (deg)"); ax.set_xticks(x)
    ax.set_xticklabels(["0", "30", "60", "90", "120", "150"], fontsize=7)
axes[0].set_ylabel("clean counts"); axes[0].legend(fontsize=8)
fig.suptitle("Orientation histograms (detector PA, 30-deg bins)")
fig.tight_layout(rect=[0, 0, 1, 0.92]); fig.savefig(f"{WORK}/figs/fig_orientation.png", dpi=110); plt.close(fig)

for f in ("fig_rates.png", "fig_perdetector.png", "fig_morph.png", "fig_orientation.png"):
    p = f"{WORK}/figs/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
