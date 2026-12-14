#!/usr/bin/env python3
"""Figures (<=150 KB each): stacked normalised radial profiles per group,
stacked width slopes with scramble/split-half controls, growth curves.
Groups are (prog,tclass,filt); exposure-time classes are never pooled."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import stacklib as S

WORK = "work/muse_eclipticbfpixel"
EDGES = S.EDGES
RC = np.sqrt(EDGES[:-1] * EDGES[1:]); RC[0] = 0.75

def main():
    os.makedirs(WORK, exist_ok=True)
    stacks = pd.read_csv(f"{WORK}/stacks.csv")
    widths = pd.read_csv(f"{WORK}/widths.csv")
    growth = pd.read_csv(f"{WORK}/growth.csv")
    stars = pd.read_csv(f"{WORK}/per_star_profiles.csv")
    binmag = stars.groupby(["prog", "tclass", "filt", "bin"])["mag"].median().to_dict() if len(stars) else {}
    groups = sorted(widths[["prog", "tclass", "filt"]].drop_duplicates().itertuples(index=False, name=None)) if len(widths) else []

    # fig1: stacked profiles bright vs faint, 19 panels in 4x5
    fig, axes = plt.subplots(4, 5, figsize=(11, 7.6), constrained_layout=True)
    axes = axes.ravel()
    for ax, (prog, tclass, filt) in zip(axes, groups):
        for b, lab, col in [(1, "B1 17-18", "tab:red"), (2, "B2 18-19", "tab:orange"), (4, "B4 20-21.5", "tab:blue")]:
            s = stacks[(stacks["prog"] == prog) & (stacks["tclass"] == tclass) & (stacks["filt"] == filt) & (stacks["det"] == "pooled") & (stacks["bin"] == b)]
            if len(s):
                s = s.sort_values("k")
                ax.plot(RC, s["sb_med"].to_numpy(dtype=float), "o-", ms=3, lw=1, color=col, label=lab)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_title(f"{prog} {tclass} {filt}", fontsize=8)
        ax.tick_params(labelsize=6)
    for ax in axes[len(groups):]:
        ax.axis("off")
    axes[0].legend(fontsize=6)
    fig.suptitle("Ecliptic stacked normalised radial profiles (median SB / total r<14 pix) vs radius (pix); classes never pooled", fontsize=10)
    fig.savefig(f"{WORK}/fig_profiles.png", dpi=100)
    plt.close(fig)

    # fig2: lnW vs mag per group + forest of slopes
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.2), constrained_layout=True, gridspec_kw={"width_ratios": [1.3, 1]})
    for prog, tclass, filt in groups:
        sub = stacks[(stacks["prog"] == prog) & (stacks["tclass"] == tclass) & (stacks["filt"] == filt) & (stacks["det"] == "pooled")]
        xs, ys = [], []
        for b in (1, 2, 3, 4):
            sb = sub[sub["bin"] == b].sort_values("k")
            if len(sb) and sb["n_stars"].iloc[0] >= 20:
                W, g = S.width_from_stack(sb["sb_med"].to_numpy(dtype=float))
                if np.isfinite(W):
                    xs.append(binmag.get((prog, tclass, filt, b), np.nan)); ys.append(np.log(W))
        if len(xs) >= 2:
            a1.plot(xs, ys, "o-", ms=4, lw=1, label=f"{prog} {tclass} {filt}")
    a1.set_xlabel("bin median mag"); a1.set_ylabel("ln W_stack (pix)")
    a1.set_title("Stacked width vs flux bin (per class)", fontsize=10); a1.legend(fontsize=6, ncol=2)
    ypos = np.arange(len(widths))
    labels = [f"{r.prog} {r.tclass} {r.filt}" for r in widths.itertuples()] if len(widths) else []
    if len(widths):
        a2.errorbar(widths["b_lnW"], ypos, xerr=widths["se_boot_slope"], fmt="o", ms=4)
        a2.errorbar(widths["half0"], ypos + 0.18, fmt="^", ms=4, color="tab:green")
        a2.errorbar(widths["half1"], ypos - 0.18, fmt="v", ms=4, color="tab:purple")
        for i, r in enumerate(widths.itertuples()):
            if np.isfinite(r.scramble_abs_p99):
                a2.plot([-r.scramble_abs_p99, r.scramble_abs_p99], [i, i], color="tab:red", lw=2, alpha=0.5)
        a2.set_yticks(ypos); a2.set_yticklabels(labels, fontsize=7)
        a2.invert_yaxis()
    a2.axvline(0, color="k", lw=0.7)
    a2.set_xlabel("b_stack lnW per mag")
    a2.set_title("Stacked width slopes per class", fontsize=10)
    fig.savefig(f"{WORK}/fig_widths.png", dpi=100)
    plt.close(fig)

    # fig3: growth curves G(r) for B1/B2/B4 pooled, all groups in panels
    fig, axes = plt.subplots(4, 5, figsize=(11, 7.6), constrained_layout=True)
    axes = axes.ravel()
    for ax, (prog, tclass, filt) in zip(axes, groups):
        for b, col, lab in [(1, "tab:red", "B1"), (2, "tab:orange", "B2"), (4, "tab:blue", "B4")]:
            s = growth[(growth["prog"] == prog) & (growth["tclass"] == tclass) & (growth["filt"] == filt) & (growth["det"] == "pooled") & (growth["bin"] == b)]
            if len(s):
                s = s.sort_values("r_edge")
                ax.plot(s["r_edge"], s["G"], "o-", ms=3, lw=1, color=col, label=lab)
        ax.set_xscale("log"); ax.set_xlim(1.2, 12); ax.set_xticks([2, 5, 10])
        ax.xaxis.set_major_formatter(mticker.ScalarFormatter()); ax.xaxis.set_minor_formatter(mticker.NullFormatter())
        ax.set_ylim(0, 1.02)
        ax.set_title(f"{prog} {tclass} {filt}", fontsize=8); ax.tick_params(labelsize=6)
    for ax in axes[len(groups):]:
        ax.axis("off")
    axes[0].legend(fontsize=6)
    fig.suptitle("Growth curves G(r) = flux(<r)/flux(<14 pix) from stacked profiles; classes never pooled", fontsize=10)
    fig.savefig(f"{WORK}/fig_growth.png", dpi=100)
    plt.close(fig)
    for f in ("fig_profiles.png", "fig_widths.png", "fig_growth.png"):
        print(f, os.path.getsize(f"{WORK}/{f}"))
    print("FIGS_DONE")

if __name__ == "__main__":
    main()
