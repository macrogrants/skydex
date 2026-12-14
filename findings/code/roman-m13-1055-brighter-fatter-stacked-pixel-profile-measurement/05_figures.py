#!/usr/bin/env python3
"""Figures (<=150 KB each): stacked profiles per date x radial subgroup,
width slopes with controls and radial splits, growth curves."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import stacklib as S

WORK = "work/muse_m13bfpixel"
EDGES = S.EDGES
RC = np.sqrt(EDGES[:-1] * EDGES[1:]); RC[0] = 0.75
SUBS = ["pooled", "core60", "inner60_180", "mid180_540", "outer540p"]

def main():
    os.makedirs(WORK, exist_ok=True)
    stacks = pd.read_csv(f"{WORK}/stacks.csv")
    widths = pd.read_csv(f"{WORK}/widths.csv")
    splits = pd.read_csv(f"{WORK}/radial_splits.csv")
    growth = pd.read_csv(f"{WORK}/growth.csv")
    stars = pd.read_csv(f"{WORK}/per_star_profiles.csv")
    binmag = (stars.groupby(["date", "bin"])["mag"].median().to_dict() if len(stars) else {})

    # fig1: profiles, 2 dates x 5 subgroups
    fig, axes = plt.subplots(2, 5, figsize=(12, 5.2), constrained_layout=True)
    for ri, date in enumerate(sorted(stacks["date"].unique())):
        for ci, sub in enumerate(SUBS):
            ax = axes[ri, ci]
            for b, lab, col in [(1, "B1 17-18", "tab:red"), (2, "B2 18-19", "tab:orange"), (4, "B4 20-21.5", "tab:blue")]:
                s = stacks[(stacks["date"] == date) & (stacks["subgroup"] == sub) & (stacks["bin"] == b)]
                if len(s):
                    s = s.sort_values("k")
                    ax.plot(RC, s["sb_med"].to_numpy(dtype=float), "o-", ms=3, lw=1, color=col, label=lab)
            ax.set_xscale("log"); ax.set_yscale("log")
            ax.set_title(f"date{int(date)} {sub}", fontsize=8); ax.tick_params(labelsize=6)
            if ri == 1 and ci == 0: ax.set_xlabel("radius (pix)"); ax.set_ylabel("norm. SB")
    axes[0, 0].legend(fontsize=6)
    fig.suptitle("Stacked normalised radial profiles (median SB / total r<14 pix) by date and radial subgroup", fontsize=10)
    fig.savefig(f"{WORK}/fig_profiles.png", dpi=110); plt.close(fig)

    # fig2: lnW vs mag (pooled + radial) and slope forest with controls
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.0), constrained_layout=True, gridspec_kw={"width_ratios": [1.3, 1]})
    cols = {"pooled": "k", "core60": "tab:red", "inner60_180": "tab:orange", "mid180_540": "tab:green",
            "outer540p": "tab:blue", "r_ge180": "tab:purple", "isolated": "tab:brown", "iso_rge180": "gray"}
    for date in sorted(stacks["date"].unique()):
        # core60 excluded from this panel: NOT_MEASURED (2 bins, span <1.5 mag),
        # its two width points would dominate the axis; it is in fig_profiles,
        # fig_growth and the forest panel (right) as a nan row.
        for sub in [s for s in SUBS if s != "core60"] + ["r_ge180"]:
            xs, ys = [], []
            for b in (1, 2, 3, 4):
                s = stacks[(stacks["date"] == date) & (stacks["subgroup"] == sub) & (stacks["bin"] == b)]
                if len(s) and s["n_stars"].iloc[0] >= 20:
                    W, g = S.width_from_stack(s.sort_values("k")["sb_med"].to_numpy(dtype=float))
                    if np.isfinite(W):
                        xs.append(binmag.get((date, b), np.nan)); ys.append(np.log(W))
            if len(xs) >= 2:
                a1.plot(xs, ys, "o-", ms=4, lw=1, color=cols.get(sub), label=f"d{int(date)} {sub}")
    a1.set_xlabel("bin median mag (pooled)"); a1.set_ylabel("ln W_stack (pix)")
    a1.set_title("Stacked width vs flux bin, by radial subgroup", fontsize=10); a1.legend(fontsize=6, ncol=2)
    if len(splits):
        labels = [f"d{int(r.date)} {r.subgroup}" for r in splits.itertuples()]
        ypos = np.arange(len(splits))
        a2.errorbar(splits["b_lnW"], ypos, xerr=splits["se_boot_slope"], fmt="o", ms=4)
        a2.set_yticks(ypos); a2.set_yticklabels(labels, fontsize=7); a2.invert_yaxis()
        for i, r in enumerate(splits.itertuples()):
            if r.subgroup == "pooled" and np.isfinite(r.scramble_abs_p99):
                a2.plot([-r.scramble_abs_p99, r.scramble_abs_p99], [i, i], color="tab:red", lw=2, alpha=0.5)
                a2.plot([r.half0], [i + 0.3], marker="^", color="tab:green", ms=5)
                a2.plot([r.half1], [i - 0.3], marker="v", color="tab:purple", ms=5)
    a2.axvline(0, color="k", lw=0.7); a2.set_xlabel("b_stack lnW per mag")
    a2.set_title("Stacked slopes per date x subgroup (red = pooled scramble p99)", fontsize=10)
    fig.savefig(f"{WORK}/fig_widths.png", dpi=110); plt.close(fig)

    # fig3: growth curves per date x radial
    fig, axes = plt.subplots(2, 4, figsize=(12, 5.2), constrained_layout=True)
    for ri, date in enumerate(sorted(growth["date"].unique())):
        for ci, sub in enumerate(["core60", "inner60_180", "mid180_540", "outer540p"]):
            ax = axes[ri, ci]
            for b, col, lab in [(1, "tab:red", "B1"), (2, "tab:orange", "B2"), (4, "tab:blue", "B4")]:
                s = growth[(growth["date"] == date) & (growth["subgroup"] == sub) & (growth["bin"] == b)]
                if len(s):
                    s = s.sort_values("r_edge")
                    ax.plot(s["r_edge"], s["G"], "o-", ms=3, lw=1, color=col, label=lab)
            ax.set_xscale("log"); ax.set_ylim(0, 1.02)
            ax.set_title(f"date{int(date)} {sub}", fontsize=8); ax.tick_params(labelsize=6)
    axes[0, 0].legend(fontsize=6)
    fig.suptitle("Growth curves G(r) = flux(<r)/flux(<14 pix) from stacked profiles, by radial subgroup", fontsize=10)
    fig.savefig(f"{WORK}/fig_growth.png", dpi=110); plt.close(fig)
    for f in ("fig_profiles.png", "fig_widths.png", "fig_growth.png"):
        print(f, os.path.getsize(f"{WORK}/{f}"))
    print("FIGS_DONE")

if __name__ == "__main__":
    main()
