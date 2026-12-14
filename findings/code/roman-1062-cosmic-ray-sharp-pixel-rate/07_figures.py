#!/usr/bin/env python3
"""Figures (RULES.md): per-detector net rates by filter; sig-bin real vs inverted per filter."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

WORK = "work/muse_edfcosmic"
df = pd.read_csv(f"{WORK}/per_detexp.csv")
rates = pd.read_csv(f"{WORK}/rates.csv")
FILTS = ["f062", "f087", "f106", "f129", "f158", "f184"]
COLS = {"f062": "#2166ac", "f087": "#d95f02", "f106": "#1b9e4b", "f129": "#7570b3", "f158": "#e7298a", "f184": "#666666"}
OFF = {f: -0.375 + 0.15 * i for i, f in enumerate(FILTS)}

fig, ax = plt.subplots(figsize=(11, 4.4))
for filt in FILTS:
    sub = rates[(rates.level == "filter_det") & (rates.filt == filt)].sort_values("det")
    expt = df[df.filt == filt].exptime.median()
    ax.errorbar(sub.det + OFF[filt], sub.net_rate, yerr=sub.err_rate, fmt="o", ms=4, lw=1,
                capsize=2, color=COLS[filt], label=f"{filt.upper()} ({expt:.2f} s)")
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("WFI detector number")
ax.set_ylabel("Net sharp events per $10^6$ pixel-s")
ax.set_title("Program 1062 (EDF-S): net sharp single-pixel rate by detector and filter\n"
             "(each point pools 2 dates x 2 repeat exposures; error = Poisson sqrt(N_real+N_inv))")
ax.legend(frameon=False, fontsize=8, ncol=3)
ax.set_xticks(range(1, 19))
fig.tight_layout()
fig.savefig(f"{WORK}/fig_perdetector.png", dpi=130)
plt.close(fig)

fig, axes = plt.subplots(1, 6, figsize=(13, 3.8), sharey=True)
bins = ["12-20", "20-40", "40-100", ">100"]
for ax, filt in zip(axes, FILTS):
    g = df[df.filt == filt]
    rb = np.array([list(map(int, s.split(";"))) for s in g.sig_bins]).sum(axis=0)
    ib = np.array([list(map(int, s.split(";"))) for s in g.inv_sig_bins]).sum(axis=0)
    xx = np.arange(4)
    ax.bar(xx - 0.2, rb, 0.4, color="#2166ac", label="real")
    ax.bar(xx + 0.2, ib, 0.4, color="#d95f02", label="inverted")
    ax.set_yscale("log")
    ax.set_xticks(xx); ax.set_xticklabels(bins, fontsize=8)
    ax.set_title(filt.upper(), fontsize=10)
    ax.set_xlabel("peak sigN bin", fontsize=8)
axes[0].set_ylabel("kept clusters (72 det-exp per filter)")
axes[0].legend(frameon=False, fontsize=8)
fig.suptitle("Kept clean clusters by peak significance: real vs inverted control, program 1062")
fig.tight_layout()
fig.savefig(f"{WORK}/fig_sigbins.png", dpi=130)
plt.close(fig)
for f in ["fig_perdetector.png", "fig_sigbins.png"]:
    p = f"{WORK}/{f}"
    print(f, os.path.getsize(p), flush=True)
print("FIGS_DONE", flush=True)
