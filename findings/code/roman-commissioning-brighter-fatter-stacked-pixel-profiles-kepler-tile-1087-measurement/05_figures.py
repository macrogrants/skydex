#!/usr/bin/env python3
"""Figures (<=150 KB each): pooled stacked profiles/widths/growth for the single
(1087,F146) group plus per-detector descriptive panels."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import stacklib as S

WORK = "work/muse_kepbfpixel"
EDGES = S.EDGES
RC = np.sqrt(EDGES[:-1] * EDGES[1:]); RC[0] = 0.75

def main():
    os.makedirs(WORK, exist_ok=True)
    stacks = pd.read_csv(f"{WORK}/stacks.csv")
    widths = pd.read_csv(f"{WORK}/widths.csv")
    growth = pd.read_csv(f"{WORK}/growth.csv")
    stars = pd.read_csv(f"{WORK}/per_star_profiles.csv")
    binmag = stars.groupby(["bin"])["mag"].median().to_dict() if len(stars) else {}

    # fig1: pooled profiles (left) + per-detector B2/B4 (descriptive, right small)
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.8), constrained_layout=True)
    ax = axes[0]
    for b, lab, col in [(1, "B1 17-18", "tab:red"), (2, "B2 18-19", "tab:orange"), (3, "B3 19-20", "tab:green"), (4, "B4 20-21.5", "tab:blue")]:
        s = stacks[(stacks["det"] == "pooled") & (stacks["bin"] == b)]
        if len(s):
            s = s.sort_values("k")
            ax.plot(RC, s["sb_med"].to_numpy(dtype=float), "o-", ms=3, lw=1, color=col, label=lab)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_title("Pooled 1087 F146 (all dets)", fontsize=9)
    ax.set_xlabel("radius (pix)"); ax.set_ylabel("median SB / total r<14")
    ax.legend(fontsize=7)
    for axd, det in zip(axes[1:], [1, 9, 18]):
        for b, col, lab in [(1, "tab:red", "B1"), (2, "tab:orange", "B2"), (4, "tab:blue", "B4")]:
            sub = stars[(stars["det"] == det) & (stars["bin"] == b)] if len(stars) else stars
            if len(sub) >= 8:
                med = np.nanmedian(sub[[f"sb{k}" for k in range(S.NB)]].to_numpy(dtype=float), axis=0)
                axd.plot(RC, med, "o-", ms=3, lw=1, color=col, label=lab)
        axd.set_xscale("log"); axd.set_yscale("log")
        axd.set_title(f"det {det} (descriptive, n>=8)", fontsize=9)
        axd.set_xlabel("radius (pix)")
    fig.suptitle("Kepler tile 1087 F146 stacked normalised radial profiles vs radius (pix)", fontsize=11)
    fig.savefig(f"{WORK}/fig_profiles.png", dpi=110)
    plt.close(fig)

    # fig2: lnW vs mag pooled + slope forest (pooled + halves + per-det + scramble band)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), constrained_layout=True)
    sub = stacks[stacks["det"] == "pooled"]
    xs, ys = [], []
    for b in (1, 2, 3, 4):
        sb = sub[sub["bin"] == b].sort_values("k")
        if len(sb) and sb["n_stars"].iloc[0] >= 20:
            W, g = S.width_from_stack(sb["sb_med"].to_numpy(dtype=float))
            if np.isfinite(W):
                xs.append(binmag.get(b, np.nan)); ys.append(np.log(W))
    if len(xs) >= 2:
        a1.plot(xs, ys, "o-", ms=5, lw=1, color="tab:blue")
        if len(xs) >= 3 and np.isfinite(widths["b_lnW"].iloc[0]):
            xx = np.array([min(xs), max(xs)])
            a1.plot(xx, ys[0] + widths["b_lnW"].iloc[0] * (xx - xs[0]), "r--", lw=1, label="pooled slope fit")
            a1.legend(fontsize=8)
    a1.set_xlabel("bin median mag"); a1.set_ylabel("ln W_stack (pix)")
    a1.set_title("Stacked width vs flux bin (pooled)", fontsize=10)
    if len(widths):
        r = widths.iloc[0]
        rows = [("pooled", r["b_lnW"], r["se_boot_slope"]), ("half0", r["half0"], np.nan), ("half1", r["half1"], np.nan)]
        detsl = {}
        if isinstance(r.get("det_slopes", ""), str):
            for part in r["det_slopes"].split(";"):
                if ":" in part:
                    kk, vv = part.split(":")
                    try: detsl[int(kk)] = float(vv)
                    except Exception: pass
        for d, v in sorted(detsl.items()):
            rows.append((f"det{d}", v, np.nan))
        ypos = np.arange(len(rows))
        for i, (lab, v, e) in enumerate(rows):
            if np.isfinite(v):
                a2.errorbar(v, i, xerr=e if np.isfinite(e) else None, fmt="o", ms=5)
        if np.isfinite(r["scramble_abs_p99"]):
            a2.axvspan(-r["scramble_abs_p99"], r["scramble_abs_p99"], color="tab:red", alpha=0.25, label="scramble p99 band")
            a2.legend(fontsize=8)
        a2.set_yticks(ypos); a2.set_yticklabels([x[0] for x in rows], fontsize=8)
        a2.invert_yaxis()
    a2.axvline(0, color="k", lw=0.7)
    a2.set_xlabel("b_stack lnW per mag")
    a2.set_title("1087 F146 stacked width slope", fontsize=10)
    fig.savefig(f"{WORK}/fig_widths.png", dpi=110)
    plt.close(fig)

    # fig3: growth curves pooled
    fig, ax = plt.subplots(figsize=(7.5, 4.6), constrained_layout=True)
    for b, col, lab in [(1, "tab:red", "B1 17-18"), (2, "tab:orange", "B2 18-19"), (3, "tab:green", "B3 19-20"), (4, "tab:blue", "B4 20-21.5")]:
        s = growth[(growth["det"] == "pooled") & (growth["bin"] == b)]
        if len(s):
            s = s.sort_values("r_edge")
            ax.plot(s["r_edge"], s["G"], "o-", ms=4, lw=1, color=col, label=lab)
    ax.set_xscale("log"); ax.set_ylim(0, 1.02)
    ax.set_xlabel("radius (pix)"); ax.set_ylabel("G(r) = flux(<r)/flux(<14 pix)")
    ax.set_title("Growth curves from pooled stacked profiles, 1087 F146", fontsize=10)
    ax.legend(fontsize=8)
    fig.savefig(f"{WORK}/fig_growth.png", dpi=110)
    plt.close(fig)
    for f in ("fig_profiles.png", "fig_widths.png", "fig_growth.png"):
        print(f, os.path.getsize(f"{WORK}/{f}"))
    print("FIGS_DONE")

if __name__ == "__main__":
    main()
