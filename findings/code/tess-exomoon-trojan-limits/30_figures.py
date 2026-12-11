"""Figures (PNG) for the exomoon / Trojan search. usage: python -I code/exomoon/30_figures.py (from the project root)
Outputs in work/exomoon/fig/."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import json, os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
sys.path.insert(0, "code/exomoon")
import xlib as X
F = X.W + "/fig"; os.makedirs(F, exist_ok=True)
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.titlecolor": INK, "axes.titlesize": 11, "axes.titleweight": "bold", "legend.frameon": False, "figure.dpi": 130})

# ---------- Channel B
TS = X.W + "/trojan_summary"
if os.path.exists(TS + "/planets.csv"):
    T = pd.read_csv(TS + "/planets.csv"); ok = T[T.planet_recovered]
    import glob
    wrong = []
    for fn in glob.glob(X.W + "/trojan/*.json"):
        o = json.load(open(fn))
        if o["planet_recovered"]: wrong += list(np.array(o["wrong_Z"]).ravel())
    real = np.concatenate([ok.Z_L4, ok.Z_L5]); cw = np.concatenate([ok.Z_C4, ok.Z_C5])
    bins = np.arange(0, 8.01, 0.25)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for v, c, lab in ((np.array(wrong), ORANGE, "wrong-period folds (%d)" % len(wrong)), (cw, INK2, "control windows (%d)" % len(cw)), (real, BLUE, "L4 and L5 windows (%d)" % len(real))):
        v = v[np.isfinite(v)]
        ax.hist(np.clip(v, 0, 7.99), bins=bins, density=True, histtype="step", color=c, lw=2 if c == BLUE else 1.4, label=lab)
    ax.axvline(5.0, color=INK, lw=1, ls=(0, (4, 3))); ax.text(5.05, ax.get_ylim()[1] * 0.92, "threshold", color=INK2, fontsize=9)
    ax.set_xlabel("largest matched-filter Z in the window"); ax.set_ylabel("density"); ax.set_yscale("log")
    ax.set_title("Trojan windows versus controls, %d TESS planets" % len(ok)); ax.legend(loc="lower left", fontsize=9)
    fig.tight_layout(); fig.savefig(F + "/trojan_Z_hist.png"); plt.close(fig)

    S = pd.read_csv(TS + "/stack.csv")
    fig, axs = plt.subplots(2, 1, figsize=(6.8, 5.6), sharex=True)
    for ax, unit, yl in ((axs[0], "flux", "stacked flux (ppm)"), (axs[1], "flux_harm", "after harmonic subtraction (ppm)")):
        s = S[(S.subset == "all") & (S.unit == unit)].sort_values("lam_deg")
        lam = s.lam_deg.values.reshape(-1, 3).mean(1); w = 1 / s.err.values.reshape(-1, 3) ** 2; v = s.value.values.reshape(-1, 3)
        good = np.isfinite(w) & np.isfinite(v); w = np.where(good, w, 0); v = np.where(good, v, 0)
        m = np.where(w.sum(1) > 0, (v * w).sum(1) / np.maximum(w.sum(1), 1e-300), np.nan); e = np.where(w.sum(1) > 0, 1 / np.sqrt(np.maximum(w.sum(1), 1e-300)), np.nan)
        for lo, hi in ((-80, -40), (40, 80)): ax.axvspan(lo, hi, color=BLUE, alpha=0.10, lw=0)
        ax.errorbar(lam, m, e, fmt="o", ms=3.5, color=BLUE, ecolor=BLUE, elinewidth=0.8, lw=0)
        ax.axhline(0, color=INK2, lw=0.8); ax.set_ylabel(yl)
        ax.text(-60, np.nanmax(m + e), "L4", ha="center", va="top", color=INK2); ax.text(60, np.nanmax(m + e), "L5", ha="center", va="top", color=INK2)
    axs[1].set_xlabel("longitude offset from the planet (deg; negative = ahead, transits earlier)")
    axs[0].set_title("Stack of %d planets, 6-degree bins, white-noise error bars" % len(ok))
    # the two deepest bins are traced to single systems (leave-one-out): label them
    axs[0].annotate("HR 858 b: its own transit,\ndisplaced by timing variations", xy=(-36, -2.7), xytext=(-150, -3.3), fontsize=8, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), va="center")
    axs[0].annotate("pi Men c: one event\nin sector 4", xy=(99, -2.15), xytext=(118, -3.1), fontsize=8, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), va="center")
    fig.tight_layout(); fig.savefig(F + "/trojan_stack.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for col, c, lab in (("lim_body", BLUE, "no libration"), ("lim_lib10", ORANGE, "10 deg libration")):
        v = ok[col].astype(float); m = v.notna()
        ax.scatter(ok.Rs[m] * (1.0 if col == "lim_body" else 1.03), v[m], s=16, color=c, label=lab, alpha=0.8, edgecolor="white", linewidth=0.5)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("stellar radius (R_sun)"); ax.set_ylabel("smallest Trojan radius recovered (R_earth)")
    ax.set_yticks([0.3, 0.5, 0.75, 1, 1.5, 2, 3]); ax.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter()); ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xticks([0.2, 0.3, 0.5, 1.0, 2.0]); ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter()); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_title("Per-planet Trojan radius limits from injections"); ax.legend(fontsize=9)
    fig.tight_layout(); fig.savefig(F + "/trojan_limits.png"); plt.close(fig)

# ---------- Channel A
MS = X.W + "/moon_summary"
if os.path.exists(MS + "/planets.csv"):
    T = pd.read_csv(MS + "/planets.csv"); T = T[T.D.notna()].sort_values("P").reset_index(drop=True); C = pd.read_csv(MS + "/controls.csv")
    fig, ax = plt.subplots(figsize=(7.2, 0.24 * len(T) + 1.4))
    for i, r in T.iterrows():
        c = C[C.pl_name == r.pl_name].D.values
        ax.scatter(np.maximum(c, 0.05), np.full(c.size, i), s=10, color=ORANGE, alpha=0.55, linewidth=0, label="shifted-phase controls" if i == 0 else None)
        ax.scatter(max(r.D, 0.05), i, s=34, color=BLUE, edgecolor="white", linewidth=0.6, zorder=3, label="real transit phase" if i == 0 else None)
    ax.axvline(25, color=INK, lw=1, ls=(0, (4, 3))); ax.set_xscale("log"); ax.set_yticks(range(len(T))); ax.set_yticklabels(T.pl_name, fontsize=8)
    ax.set_xlabel("D = chi2(planet) - chi2(planet + moon average), positive amplitude"); ax.set_title("Moon statistic: real versus controls (threshold 25)")
    ax.legend(fontsize=9, loc="lower right"); ax.grid(axis="y", visible=False); ax.set_ylim(-0.7, len(T) - 0.3)
    fig.tight_layout(); fig.savefig(F + "/moon_D_real_vs_control.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    v = T.lim_all.astype(float); m = v.notna(); v25 = T.lim25_all.astype(float); m25 = v25.notna() & ~m
    ax.scatter(T.P[m], v[m], s=30, color=BLUE, edgecolor="white", linewidth=0.6, label="smallest moon radius recovered, registered rule")
    ax.scatter(T.P[m25], v25[m25], s=30, color=ORANGE, marker="s", edgecolor="white", linewidth=0.6, label="recovered only with the fixed threshold D >= 25")
    none = ~m & ~m25
    ax.scatter(T.P[none], T.Rp_e[none], s=26, facecolor="none", edgecolor=INK2, linewidth=1.0, label="no tested radius recovered (plotted at planet radius)")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("orbital period (d)"); ax.set_ylabel("radius (R_earth)")
    ax.set_yticks([0.5, 1, 2, 4, 8, 12]); ax.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_title("Per-planet moon radius limits from injections"); ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1)
    fig.set_size_inches(6.4, 4.8); fig.tight_layout(); fig.savefig(F + "/moon_limits.png"); plt.close(fig)
print("figures written to", F)
