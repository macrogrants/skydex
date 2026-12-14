#!/usr/bin/env python3
"""Figures from summary.json + distribution CSVs (RULES.md). PNG <150KB each. Tier A primary."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WORK = "work/muse_1026tracks"
os.makedirs(f"{WORK}/figs", exist_ok=True)
S = json.load(open(f"{WORK}/summary.json"))
headA = [h for h in S["headline"] if h["tier"] == "A"]
perdetA = [r for r in S["perdetector"] if r["tier"] == "A"]
CLASSES = ["TRACK", "PAIR", "COMPACT"]
COLS = {"TRACK": "tab:blue", "PAIR": "tab:orange", "COMPACT": "tab:green"}

# fig1: pooled Tier-A headline net rates by class (left); per-detector TRACK net rates (right)
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
rates = []; errs = []
for clsn in CLASSES:
    h = next(h for h in headA if h["cls"] == clsn)
    rates.append(h["rate"] if h["rate"] is not None else 0.0)
    errs.append(h["err"] if h["err"] is not None else 0.0)
axes[0].bar(CLASSES, rates, yerr=errs, capsize=3,
            color=[COLS[c] for c in CLASSES])
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_ylabel("Tier-A net rate per 10^6 pixel-s")
axes[0].set_title("1026 multi-pixel net rates by class (pooled, F146)")
td = [next(r for r in perdetA if r["det"] == d and r["cls"] == "TRACK") for d in range(1, 19)]
axes[1].errorbar(range(1, 19), [r["rate"] or 0 for r in td], yerr=[r["err"] or 0 for r in td],
                 fmt="o", ms=4, capsize=2, color=COLS["TRACK"])
axes[1].axhline(0, color="k", lw=0.8)
axes[1].axhline(rates[0], color=COLS["TRACK"], ls="--", lw=0.9, label="pooled")
axes[1].set_xlabel("detector"); axes[1].set_ylabel("TRACK Tier-A net rate per 10^6 pixel-s")
axes[1].set_title("Per-detector TRACK net rates"); axes[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_rates.png", dpi=110); plt.close(fig)

# fig2: size net by class (left) + elongation net pooled npix3-6 (right), Tier A
size_rows = list(csv.DictReader(open(f"{WORK}/size_distribution.csv")))
elong_rows = list(csv.DictReader(open(f"{WORK}/elong_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for k, clsn in enumerate(CLASSES):
    vals = [sum(int(r["net"]) for r in size_rows if r["cls"] == clsn and int(r["npix"]) == npix) for npix in range(2, 7)]
    axes[0].bar(np.arange(5) + (k - 1) * 0.26, vals, 0.26, label=clsn, color=COLS[clsn])
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_xticks(np.arange(5)); axes[0].set_xticklabels([2, 3, 4, 5, 6])
axes[0].set_xlabel("cluster npix (Tier-A clean)"); axes[0].set_ylabel("net counts (real-inv)")
axes[0].set_title("Size distribution by class"); axes[0].legend(fontsize=8)
elbins = ["0.0-1.5", "1.5-1.8", "1.8-2.5", "2.5-inf"]
for k, eb in enumerate(elbins):
    tot = sum(int(r["net"]) for r in elong_rows if r["elong_bin"] == eb)
    axes[1].bar([k], [tot], 0.6, color="tab:blue")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_xticks(range(4)); axes[1].set_xticklabels(elbins, fontsize=8)
axes[1].set_xlabel("elongation bin (npix 3-6, Tier A)"); axes[1].set_ylabel("net counts")
axes[1].set_title("Elongation distribution (net)")
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_morph.png", dpi=110); plt.close(fig)

# fig3: orientation TRACK + PAIR Tier A
ori = list(csv.DictReader(open(f"{WORK}/orientation_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, clsn in zip(axes, ["TRACK", "PAIR"]):
    rr = [0] * 6; ii = [0] * 6
    for r in ori:
        if r["tier"] == "A" and r["cls"] == clsn:
            b = int(r["pa_bin30"].split("-")[0]) // 30
            rr[b] = int(r["n_real"]); ii[b] = int(r["n_inv"])
    x = np.arange(6)
    ax.bar(x - 0.2, rr, 0.4, label="real"); ax.bar(x + 0.2, ii, 0.4, label="inverted")
    ax.set_title(f"{clsn} (Tier A)"); ax.set_xlabel("PA bin (deg)"); ax.set_xticks(x)
    ax.set_xticklabels(["0", "30", "60", "90", "120", "150"], fontsize=7)
axes[0].set_ylabel("clean counts"); axes[0].legend(fontsize=8)
fig.suptitle("Orientation histograms (detector PA, 30-deg bins), real vs inverted")
fig.tight_layout(rect=[0, 0, 1, 0.92]); fig.savefig(f"{WORK}/figs/fig_orientation.png", dpi=110); plt.close(fig)
for f in ("fig_rates.png", "fig_morph.png", "fig_orientation.png"):
    p = f"{WORK}/figs/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
