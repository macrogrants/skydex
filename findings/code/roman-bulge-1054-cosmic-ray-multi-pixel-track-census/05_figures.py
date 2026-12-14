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

WORK = "work/muse_bulgetracks"
os.makedirs(f"{WORK}/figs", exist_ok=True)
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]
order = ["f146", "f062", "f087", "f106", "f129", "f158", "f184", "f213"]
labels = [f.upper() for f in order]

def get(filt, cls):
    for h in head:
        if h["filt"] == filt and h["cls"] == cls:
            return h["rate"] or 0.0, h["err"] or 0.0
    return 0.0, 0.0

fig, axes = plt.subplots(2, 1, figsize=(11, 5.2), sharex=True)
x = np.arange(len(order)); w = 0.26
for k, (clsn, col) in enumerate([("TRACK", "tab:blue"), ("PAIR", "tab:orange")]):
    rates = [get(f, clsn)[0] for f in order]; errs = [get(f, clsn)[1] for f in order]
    axes[0].bar(x + (k - 0.5) * w, rates, w, yerr=errs, capsize=2, label=clsn, color=col)
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_ylabel("apparent net rate\nper 10^6 pixel-s")
axes[0].set_title("Bulge 1054 multi-pixel apparent net rates: TRACK/PAIR are upper bounds on cosmic-ray rates (frozen rule)")
axes[0].legend(fontsize=8)
rates = [get(f, "COMPACT")[0] for f in order]; errs = [get(f, "COMPACT")[1] for f in order]
axes[1].bar(x, rates, 0.5, yerr=errs, capsize=2, label="COMPACT", color="tab:green")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_ylabel("net rate per 10^6 pixel-s")
axes[1].set_xlabel("filter (F146 = A+B 216 det-exp; others C odd dets 9 each)")
axes[1].set_xticks(x); axes[1].set_xticklabels(labels)
axes[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_rates.png", dpi=110); plt.close(fig)

size_rows = list(csv.DictReader(open(f"{WORK}/size_distribution.csv")))
elong_rows = list(csv.DictReader(open(f"{WORK}/elong_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for ax, title in zip(axes, ["Size distribution, F146 A+B clean net", "Elongation distribution, F146 A+B clean net (3-6 px)"]):
    ax.set_title(title, fontsize=9)
vals = []
for npix in range(2, 7):
    vals.append(sum(int(r["net"]) for r in size_rows if r["filtgroup"] == "f146" and int(r["npix"]) == npix))
axes[0].bar(np.arange(5), vals, 0.6, color="tab:blue")
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_xticks(np.arange(5)); axes[0].set_xticklabels([2, 3, 4, 5, 6])
axes[0].set_xlabel("cluster npix"); axes[0].set_ylabel("net counts (real-inv)")
elbins = ["0.0-1.5", "1.5-1.8", "1.8-2.5", "2.5-inf"]
vals2 = [sum(int(r["net"]) for r in elong_rows if r["filtgroup"] == "f146" and r["elong_bin"] == eb) for eb in elbins]
axes[1].bar(np.arange(4), vals2, 0.6, color="tab:orange")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_xticks(np.arange(4)); axes[1].set_xticklabels(elbins, fontsize=8)
axes[1].set_xlabel("elongation bin (npix 3-6)"); axes[1].set_ylabel("net counts")
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_morph.png", dpi=110); plt.close(fig)

ori = list(csv.DictReader(open(f"{WORK}/orientation_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
for ax, clsn in zip(axes, ["TRACK", "PAIR"]):
    rr = [0] * 6; ii = [0] * 6
    for r in ori:
        if r["filtgroup"] == "f146" and r["cls"] == clsn:
            b = int(r["pa_bin30"].split("-")[0]) // 30
            rr[b] = int(r["n_real"]); ii[b] = int(r["n_inv"])
    x = np.arange(6)
    ax.bar(x - 0.2, rr, 0.4, label="real"); ax.bar(x + 0.2, ii, 0.4, label="inverted")
    ax.set_title(f"F146 {clsn} orientation"); ax.set_xlabel("PA bin (deg)")
    ax.set_xticks(x); ax.set_xticklabels(["0", "30", "60", "90", "120", "150"], fontsize=7)
axes[0].set_ylabel("clean counts"); axes[0].legend(fontsize=8)
fig.suptitle("Orientation histograms, F146 A+B (detector PA, 30-degree bins)")
fig.tight_layout(rect=[0, 0, 1, 0.92]); fig.savefig(f"{WORK}/figs/fig_orientation.png", dpi=110); plt.close(fig)
for f in ("fig_rates.png", "fig_morph.png", "fig_orientation.png"):
    p = f"{WORK}/figs/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
