"""muse_eclipticskyflat 05_figs: figures (NOT viewed by text-only agent)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_eclipticskyflat"
TEXPS = ["P1020_T307", "P1020_T120", "P1083_T294"]


def fmt_size(p):
    import subprocess
    return os.path.getsize(p)


def fig_maps_full():
    M = pd.read_csv(f"{W}/maps_summary.csv")
    Z = np.load(f"{W}/maps_store.npz")
    fig, axes_all = plt.subplots(3, 18, figsize=(16, 6))
    for ri, texp in enumerate(TEXPS):
        sub_all = M[M.texp_class == texp]
        repc = sub_all[sub_all.verdict == "REPRODUCIBLE-PATTERN"].groupby("filt").size()
        measc = sub_all.groupby("filt")["measurable"].sum()
        cand = sorted(sub_all.filt.unique(),
                      key=lambda f: (-int(repc.get(f, 0)), -int(measc.get(f, 0)), f))
        filt = cand[0] if cand else "?"
        prog = int(sub_all.prog.iloc[0]) if len(sub_all) else 0
        utype = str(sub_all.unit_type.iloc[0]) if len(sub_all) else ""
        for ci, det in enumerate([f"wfi{d:02d}" for d in range(1, 19)]):
            ax = axes_all[ri, ci]
            k = f"{prog}_{texp}_{filt}_{det}"
            row = sub_all[(sub_all.filt == filt) & (sub_all.det == det)]
            star = "*" if len(row) and row.iloc[0].verdict == "REPRODUCIBLE-PATTERN" else ""
            if k in Z:
                ax.imshow(np.ma.masked_invalid(Z[k] * 1e3), cmap="RdBu_r", vmin=-10, vmax=10)
            ax.set_title(f"{det}{star}", fontsize=6)
            ax.set_xticks([]); ax.set_yticks([])
        axes_all[ri, 0].set_ylabel(f"{texp}\n{filt}\n({utype})", fontsize=7)
    fig.suptitle("Mean post-plane fractional residual x1e3 per detector (arcmin bins); * = REPRODUCIBLE-PATTERN in that panel filter", fontsize=9)
    fig.tight_layout()
    p = f"{W}/fig_maps.png"
    fig.savefig(p, dpi=80); plt.close(fig)
    return p


def fig_rms_split():
    M = pd.read_csv(f"{W}/maps_summary.csv")
    S = pd.read_csv(f"{W}/shuffle_dists.csv")
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    sub = M[M.measurable == True]
    colors = {"P1020_T307": "C0", "P1020_T120": "C1", "P1083_T294": "C2"}
    ax = axes[0]
    for texp, g in sub.groupby("texp_class"):
        ok = g[g.verdict == "REPRODUCIBLE-PATTERN"]
        ax.scatter(g.A8_shuffle_med_1e3, g.A8_1e3, s=14, alpha=0.6, color=colors.get(texp, "k"), label=texp)
        if len(ok):
            ax.scatter(ok.A8_shuffle_med_1e3, ok.A8_1e3, s=90, marker="*", color="k")
    lim = [0, max(8, float(sub.A8_1e3.max()) * 1.1 if len(sub) else 8)]
    ax.plot(lim, [2 * x for x in lim], "k--", lw=0.8)
    ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel("shuffle floor median A8 x1e-3"); ax.set_ylabel("real A8 x1e-3")
    ax.set_title("A: amplitude vs shuffle (2x gate dashed)"); ax.legend(fontsize=7)
    ax = axes[1]
    for texp, g in sub.groupby("texp_class"):
        ax.scatter(g.r_shuffle_p95, g.r_split, s=14, alpha=0.6, color=colors.get(texp, "k"))
        ok = g[g.verdict == "REPRODUCIBLE-PATTERN"]
        if len(ok):
            ax.scatter(ok.r_shuffle_p95, ok.r_split, s=90, marker="*", color="k")
    ax.axhline(0.5, color="k", ls="--", lw=0.8); ax.axhline(0, color="gray", lw=0.5)
    ax.set_xlabel("shuffle r p95"); ax.set_ylabel("real r_split")
    ax.set_title("B: split-half r vs null (0.5 gate dashed)")
    ax = axes[2]
    if len(S):
        ax.hist(S.r_sh.dropna(), bins=30, alpha=0.5, label="shuffle")
        ax.hist(sub.r_split.dropna(), bins=30, alpha=0.5, label="real")
    ax.axvline(0.5, color="k", ls="--", lw=0.8)
    ax.set_xlabel("r"); ax.set_ylabel("maps"); ax.set_title("C: r distributions"); ax.legend(fontsize=8)
    fig.tight_layout()
    p = f"{W}/fig_rms_split.png"
    fig.savefig(p, dpi=100); plt.close(fig)
    return p


def fig_focalplane():
    FP = pd.read_csv(f"{W}/focalplane_summary.csv")
    Z = np.load(f"{W}/focalplane_store.npz")
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, texp in zip(axes, TEXPS):
        sub = FP[FP.texp_class == texp]
        if not len(sub):
            ax.set_title(texp); continue
        r = sub.sort_values("C_fp", ascending=False).iloc[0]
        k = f"{int(r.prog)}_{texp}_{r.filt}"
        if f"{k}_dbar" in Z:
            dbar = Z[f"{k}_dbar"] * 1e3
            xy = Z[f"{k}_xy"]
            sc = ax.scatter(xy[0] / 3600.0, xy[1] / 3600.0, c=dbar, cmap="RdBu_r", vmin=-5, vmax=5, s=60)
            for i, d in enumerate([f"wfi{j:02d}" for j in range(1, 19)]):
                ax.annotate(d[3:], (xy[0][i] / 3600.0, xy[1][i] / 3600.0), fontsize=5)
            fig.colorbar(sc, ax=ax, shrink=0.8)
        ax.set_title(f"{texp} {r.filt}: C_fp={r.C_fp:.2f} (p99 {r.C_fp_null_p99:.2f})", fontsize=8)
        ax.set_xlabel("slot x (deg)"); ax.set_ylabel("slot y (deg)")
    fig.suptitle("Focal-plane unit-mean level offsets x1e3 (best-C_fp filter per texp class)", fontsize=9)
    fig.tight_layout()
    p = f"{W}/fig_focalplane.png"
    fig.savefig(p, dpi=100); plt.close(fig)
    return p


def main():
    paths = [fig_maps_full(), fig_rms_split(), fig_focalplane()]
    for p in paths:
        print(p, fmt_size(p), "bytes")


if __name__ == "__main__":
    main()
