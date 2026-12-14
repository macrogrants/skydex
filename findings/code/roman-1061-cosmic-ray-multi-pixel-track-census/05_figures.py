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

WORK = "work/muse_1061tracks"
os.makedirs(f"{WORK}/figs", exist_ok=True)
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]
FILTS = ["f062", "f106", "f146", "f158", "f213"]

# fig1: headline net rates by filter x class
fig, ax = plt.subplots(figsize=(10, 4.2))
x = np.arange(len(FILTS)); w = 0.26
for k, (clsn, col) in enumerate([("TRACK", "tab:blue"), ("PAIR", "tab:orange"), ("COMPACT", "tab:green")]):
    rates, errs = [], []
    for f in FILTS:
        h = next(h for h in head if h["filt"] == f and h["cls"] == clsn)
        rates.append(h["rate"] if h["rate"] is not None else 0.0)
        errs.append(h["err"] if h["err"] is not None else 0.0)
    ax.bar(x + (k - 1) * w, rates, w, yerr=errs, capsize=2, label=clsn, color=col)
ax.axhline(0, color="k", lw=0.8)
ax.set_ylabel("net rate per 10^6 pixel-s")
ax.set_title("1061 multi-pixel cluster net rates by class and filter (real minus inverted)")
ax.set_xticks(x); ax.set_xticklabels([f.upper() for f in FILTS])
ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(f"{WORK}/figs/fig_rates.png", dpi=110); plt.close(fig)

# fig2: size net (pooled classes, per filter) + elongation net (pooled filters, npix3-6)
size_rows = list(csv.DictReader(open(f"{WORK}/size_distribution.csv")))
elong_rows = list(csv.DictReader(open(f"{WORK}/elong_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for k, f in enumerate(FILTS):
    vals = [sum(int(r["net"]) for r in size_rows if r["filt"] == f and int(r["npix"]) == npix) for npix in range(2, 7)]
    axes[0].bar(np.arange(5) + (k - 2) * 0.16, vals, 0.16, label=f.upper())
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_xticks(np.arange(5)); axes[0].set_xticklabels([2, 3, 4, 5, 6])
axes[0].set_xlabel("cluster npix (clean, all classes)"); axes[0].set_ylabel("net counts (real-inv)")
axes[0].set_title("Size distribution by filter"); axes[0].legend(fontsize=7, ncol=2)
elbins = ["0.0-1.5", "1.5-1.8", "1.8-2.5", "2.5-inf"]
for k, eb in enumerate(elbins):
    tot = sum(int(r["net"]) for r in elong_rows if r["elong_bin"] == eb)
    axes[1].bar([k], [tot], 0.6, color="tab:blue")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_xticks(range(4)); axes[1].set_xticklabels(elbins, fontsize=8)
axes[1].set_xlabel("elongation bin (npix 3-6, all filters)"); axes[1].set_ylabel("net counts")
axes[1].set_title("Elongation distribution (net)")
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_morph.png", dpi=110); plt.close(fig)

# fig3: orientation TRACK + PAIR pooled (ALL scope)
ori = list(csv.DictReader(open(f"{WORK}/orientation_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, clsn in zip(axes, ["TRACK", "PAIR"]):
    rr = [0] * 6; ii = [0] * 6
    for r in ori:
        if r["scope"] == "ALL" and r["cls"] == clsn:
            b = int(r["pa_bin30"].split("-")[0]) // 30
            rr[b] = int(r["n_real"]); ii[b] = int(r["n_inv"])
    x = np.arange(6)
    ax.bar(x - 0.2, rr, 0.4, label="real"); ax.bar(x + 0.2, ii, 0.4, label="inverted")
    ax.set_title(f"{clsn} (all filters)"); ax.set_xlabel("PA bin (deg)"); ax.set_xticks(x)
    ax.set_xticklabels(["0", "30", "60", "90", "120", "150"], fontsize=7)
axes[0].set_ylabel("clean counts"); axes[0].legend(fontsize=8)
fig.suptitle("Orientation histograms (detector PA, 30-deg bins), real vs inverted")
fig.tight_layout(rect=[0, 0, 1, 0.92]); fig.savefig(f"{WORK}/figs/fig_orientation.png", dpi=110); plt.close(fig)
for f in ("fig_rates.png", "fig_morph.png", "fig_orientation.png"):
    p = f"{WORK}/figs/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
