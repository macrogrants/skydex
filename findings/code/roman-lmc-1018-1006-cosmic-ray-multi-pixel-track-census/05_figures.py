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

WORK = "work/muse_lmctracks"
os.makedirs(f"{WORK}/figs", exist_ok=True)
S = json.load(open(f"{WORK}/summary.json"))
head = S["headline"]
GROUPS = ["A_1018epA_f146", "B_1018epB_f146", "C_1006_f062", "C_1006_f106", "C_1006_f146", "C_1006_f213"]
LAB = {"A_1018epA_f146": "1018A F146", "B_1018epB_f146": "1018B F146", "C_1006_f062": "1006 F062",
       "C_1006_f106": "1006 F106", "C_1006_f146": "1006 F146", "C_1006_f213": "1006 F213"}

# fig1 rates exact + dilated markers
fig, ax = plt.subplots(figsize=(11, 4.4))
x = np.arange(len(GROUPS)); w = 0.26
for k, (clsn, col) in enumerate([("TRACK", "tab:blue"), ("PAIR", "tab:orange"), ("COMPACT", "tab:green")]):
    rates, errs, dil = [], [], []
    for g in GROUPS:
        h = [hh for hh in head if hh["group"] == g and hh["cls"] == clsn][0]
        rates.append(h["rate"]); errs.append(h["err"]); dil.append(h["dilated_rate"])
    ax.bar(x + (k - 1) * w, rates, w, yerr=errs, capsize=2, label=clsn + " exact", color=col)
    ax.plot(x + (k - 1) * w, dil, "k_", ms=14, mew=2)
ax.axhline(0, color="k", lw=0.8)
ax.set_ylabel("net rate per 10^6 pixel-s")
ax.set_title("LMC multi-pixel cluster net rates (bars exact; black ticks dilated sensitivity)")
ax.set_xticks(x); ax.set_xticklabels([LAB[g] for g in GROUPS], rotation=20, fontsize=8)
ax.legend(fontsize=8, ncol=3); fig.tight_layout()
fig.savefig(f"{WORK}/figs/fig_rates.png", dpi=110); plt.close(fig)

# fig2 size + elongation net (EXACT)
size_rows = list(csv.DictReader(open(f"{WORK}/size_distribution.csv")))
elong_rows = list(csv.DictReader(open(f"{WORK}/elong_distribution.csv")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for k, g in enumerate(GROUPS):
    vals = [sum(int(r["net"]) for r in size_rows if r["group"] == g and int(r["npix"]) == npix) for npix in range(2, 7)]
    axes[0].bar(np.arange(5) + (k - 3) * 0.13, vals, 0.13, label=LAB[g])
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_xticks(np.arange(5)); axes[0].set_xticklabels([2, 3, 4, 5, 6])
axes[0].set_xlabel("cluster npix (EXACT clean)"); axes[0].set_ylabel("net counts (real-inv)")
axes[0].set_title("Size distribution"); axes[0].legend(fontsize=7)
elbins = ["0.0-1.5", "1.5-1.8", "1.8-2.5", "2.5-inf"]
for k, g in enumerate(GROUPS):
    vals = [sum(int(r["net"]) for r in elong_rows if r["group"] == g and r["elong_bin"] == eb) for eb in elbins]
    axes[1].bar(np.arange(4) + (k - 3) * 0.13, vals, 0.13, label=LAB[g])
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_xticks(np.arange(4)); axes[1].set_xticklabels(elbins, fontsize=8)
axes[1].set_xlabel("elongation bin (npix 3-6)"); axes[1].set_ylabel("net counts")
axes[1].set_title("Elongation distribution"); axes[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{WORK}/figs/fig_morph.png", dpi=110); plt.close(fig)

# fig3 orientation TRACK real vs inverted, 6 panels
ori = list(csv.DictReader(open(f"{WORK}/orientation_distribution.csv")))
fig, axes = plt.subplots(2, 3, figsize=(11, 5.2), sharey=True)
for ax, g in zip(axes.ravel(), GROUPS):
    rr = [0] * 6; ii = [0] * 6
    for r in ori:
        if r["group"] == g and r["cls"] == "TRACK":
            b = int(r["pa_bin30"].split("-")[0]) // 30
            rr[b] = int(r["n_real"]); ii[b] = int(r["n_inv"])
    x = np.arange(6)
    ax.bar(x - 0.2, rr, 0.4, label="real"); ax.bar(x + 0.2, ii, 0.4, label="inverted")
    ax.set_title(LAB[g]); ax.set_xlabel("PA bin (deg)"); ax.set_xticks(x)
    ax.set_xticklabels(["0", "30", "60", "90", "120", "150"], fontsize=7)
axes[0, 0].set_ylabel("EXACT clean counts"); axes[1, 0].set_ylabel("EXACT clean counts")
axes[0, 0].legend(fontsize=8)
fig.suptitle("TRACK orientation (detector PA, 30-deg bins)")
fig.tight_layout(rect=[0, 0, 1, 0.94]); fig.savefig(f"{WORK}/figs/fig_orientation.png", dpi=110); plt.close(fig)
for f in ("fig_rates.png", "fig_morph.png", "fig_orientation.png"):
    p = f"{WORK}/figs/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
