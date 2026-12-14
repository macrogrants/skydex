#!/usr/bin/env python3
"""Figures (<=150 KB each): stacked normalised radial profiles per group,
stacked width slopes with scramble/split-half controls and the quoted
catalogue reference slope, growth curves."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacklib as S

WORK = "work/muse_bulgebfpixel"
EDGES = S.EDGES
RC = np.sqrt(EDGES[:-1] * EDGES[1:]); RC[0] = 0.75
BINCOL = {1: ("tab:red", "B1 17-18"), 2: ("tab:orange", "B2 18-19"),
          3: ("tab:green", "B3 19-20"), 4: ("tab:blue", "B4 20-21.5")}
CAT_REF = -0.141  # muse_bulgebf pooled ALL_F146 catalogue b(ln fwhm), quoted not refit

def main():
    os.makedirs(WORK, exist_ok=True)
    stacks = pd.read_csv(f"{WORK}/stacks.csv")
    widths = pd.read_csv(f"{WORK}/widths.csv")
    growth = pd.read_csv(f"{WORK}/growth.csv")
    stars = pd.read_csv(f"{WORK}/per_star_profiles.csv")
    groups = list(widths["group"]) if len(widths) else []
    binmag = {}
    if len(stars):
        for (filt, sf, b), sub in stars.groupby(["filt", "sf", "bin"]):
            binmag[(filt, int(sf), int(b))] = float(np.median(sub["mag"]))

    def mag_of(gname, filt, b):
        if gname == "ALL_F146":
            sub = stars[(stars["filt"] == "F146") & (stars["bin"] == b)]
            return float(np.median(sub["mag"])) if len(sub) else np.nan
        if gname.startswith("sf"):
            return binmag.get((filt, int(gname[2]), b), np.nan)
        sub = stars[(stars["filt"] == filt) & (stars["bin"] == b)]
        return float(np.median(sub["mag"])) if len(sub) else np.nan

    # fig1: stacked profiles bright vs faint, 14 panels
    fig, axes = plt.subplots(3, 5, figsize=(11, 6.2), constrained_layout=True)
    axes = axes.ravel()
    for ax, gname in zip(axes, groups):
        plotted = False
        for b in (1, 2, 3, 4):
            s = stacks[(stacks["group"] == gname) & (stacks["det"] == "pooled") & (stacks["bin"] == b)]
            if len(s) and s["n_stars"].iloc[0] >= 20:
                s = s.sort_values("k")
                col, lab = BINCOL[b]
                ax.plot(RC, s["sb_med"].to_numpy(dtype=float), "o-", ms=3, lw=1, color=col, label=lab)
                plotted = True
        if not plotted:
            ax.text(0.5, 0.5, "no bin with\n>=20 kept stars", transform=ax.transAxes,
                    ha="center", va="center", fontsize=7)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_title(gname, fontsize=8)
        ax.tick_params(labelsize=6)
    for ax in axes[len(groups):]:
        ax.axis("off")
    axes[0].legend(fontsize=6)
    fig.suptitle("Stacked normalised radial profiles (median SB / total r<14 pix) vs radius (pix), bulge 1054", fontsize=10)
    fig.savefig(f"{WORK}/fig_profiles.png", dpi=100)
    plt.close(fig)

    # fig2: lnW vs mag per group + forest of slopes
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), constrained_layout=True, gridspec_kw={"width_ratios": [1.4, 1]})
    for gname in groups:
        sub = stacks[(stacks["group"] == gname) & (stacks["det"] == "pooled")]
        filt = sub["filt"].iloc[0] if len(sub) else "F146"
        xs, ys = [], []
        for b in (1, 2, 3, 4):
            sb = sub[sub["bin"] == b].sort_values("k")
            if len(sb) and sb["n_stars"].iloc[0] >= 20:
                W, g = S.width_from_stack(sb["sb_med"].to_numpy(dtype=float))
                if np.isfinite(W):
                    xs.append(mag_of(gname, filt, b)); ys.append(np.log(W))
        if len(xs) >= 2:
            a1.plot(xs, ys, "o-", ms=4, lw=1, label=gname)
    a1.axhline(0, color="k", lw=0.5)
    a1.set_xlabel("bin median mag"); a1.set_ylabel("ln W_stack (pix)")
    a1.set_title("Stacked width vs flux bin", fontsize=10); a1.legend(fontsize=6, ncol=2)
    ypos = np.arange(len(widths))
    if len(widths):
        a2.errorbar(widths["b_lnW"], ypos, xerr=widths["se_boot_slope"], fmt="o", ms=4)
        a2.errorbar(widths["half0"], ypos + 0.18, fmt="^", ms=4, color="tab:green")
        a2.errorbar(widths["half1"], ypos - 0.18, fmt="v", ms=4, color="tab:purple")
        for i, r in enumerate(widths.itertuples()):
            if np.isfinite(r.scramble_abs_p99):
                a2.plot([-r.scramble_abs_p99, r.scramble_abs_p99], [i, i], color="tab:red", lw=2, alpha=0.5)
        a2.set_yticks(ypos); a2.set_yticklabels(list(widths["group"]), fontsize=7)
        a2.invert_yaxis()
    a2.axvline(0, color="k", lw=0.7)
    a2.axvline(CAT_REF, color="tab:gray", ls="--", lw=1.2)
    a2.annotate("catalogue ALL_F146 -0.141 quoted", xy=(CAT_REF, len(widths) - 1),
                xytext=(4, -10), textcoords="offset points", fontsize=6, color="tab:gray", clip_on=True)
    a2.set_xlabel("b_stack lnW per mag")
    a2.set_title("Stacked width slopes", fontsize=10)
    fig.savefig(f"{WORK}/fig_widths.png", dpi=100)
    plt.close(fig)

    # fig3: growth curves per group
    fig, axes = plt.subplots(3, 5, figsize=(11, 6.2), constrained_layout=True)
    axes = axes.ravel()
    for ax, gname in zip(axes, groups):
        for b in (1, 2, 3, 4):
            s = growth[(growth["group"] == gname) & (growth["det"] == "pooled") & (growth["bin"] == b)]
            if len(s) and s["n_stars"].iloc[0] >= 20:
                s = s.sort_values("r_edge")
                col, lab = BINCOL[b]
                ax.plot(s["r_edge"], s["G"], "o-", ms=3, lw=1, color=col, label=lab)
        ax.set_xscale("log"); ax.set_ylim(0, 1.02)
        ax.set_xticks([1.5, 2.5, 5, 10]); ax.set_xticklabels(["1.5", "2.5", "5", "10"])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_title(gname, fontsize=8); ax.tick_params(labelsize=6)
    for ax in axes[len(groups):]:
        ax.axis("off")
    axes[0].legend(fontsize=6)
    fig.suptitle("Growth curves G(r) = flux(<r)/flux(<14 pix) from stacked profiles, bulge 1054", fontsize=10)
    fig.savefig(f"{WORK}/fig_growth.png", dpi=100)
    plt.close(fig)
    for f in ("fig_profiles.png", "fig_widths.png", "fig_growth.png"):
        print(f, os.path.getsize(f"{WORK}/{f}"))
    print("FIGS_DONE")

if __name__ == "__main__":
    main()
