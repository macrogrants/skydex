"""muse_1061skyflat 05_figs: figures from computed tables (agent does not
view images; sizes verified by stat, coordinator views via scp).

fig_maps.png        per-filter 18-detector mean arcmin residual maps
fig_rms_split.png   real vs shuffle amplitude + split-half reproducibility
fig_focalplane.png  per-filter pointing x detector delta heatmaps (C_fp)
All kept <=150 KB each (checked by stat at end).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_1061skyflat"
DET_ORDER = [f"wfi{d:02d}" for d in range(1, 19)]
FILTERS = ["F062", "F106", "F146", "F158", "F213"]
plt.rcParams.update({"font.size": 7, "axes.titlesize": 7})


def fig_maps():
    M = pd.read_csv(f"{W}/maps_summary.csv")
    Z = np.load(f"{W}/maps_store.npz")
    fig, axes = plt.subplots(5, 18, figsize=(15, 8.5))
    vals = []
    for filt in FILTERS:
        for det in DET_ORDER:
            k = f"1061_{filt}_{det}"
            if k in Z and np.isfinite(Z[k]).any():
                vals.append(float(np.nanmax(np.abs(Z[k]))) * 1e3)
    vmax = np.nanmedian(vals) * 2.5 if len(vals) else 1.0
    if not np.isfinite(vmax) or vmax <= 0:
        vmax = 1.0
    im = None
    for fi, filt in enumerate(FILTERS):
        for di, det in enumerate(DET_ORDER):
            a = axes[fi, di]
            k = f"1061_{filt}_{det}"
            m = Z[k] * 1e3 if k in Z else np.full((8, 8), np.nan)
            im = a.imshow(m, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
            if di == 0:
                a.set_ylabel(filt, fontsize=7)
            a.tick_params(labelleft=False, labelbottom=False, length=0)
            row = M[(M.prog == 1061) & (M.filt == filt) & (M.det == det)]
            if len(row) and row.iloc[0]["verdict"] == "REPRODUCIBLE-PATTERN":
                a.text(0.5, 0.5, "R", transform=a.transAxes, fontsize=9,
                       ha="center", va="center", color="crimson", weight="bold")
    fig.suptitle("1061 mean fractional residual x1e3 (arcmin bins); R = passes all frozen gates", fontsize=9)
    if im is not None:
        fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.8, label="frac resid x1e3")
    fig.savefig(f"{W}/fig_maps.png", dpi=90, bbox_inches="tight")
    plt.close(fig)


def fig_rms_split():
    M = pd.read_csv(f"{W}/maps_summary.csv")
    S = pd.read_csv(f"{W}/shuffle_dists.csv")
    mm = M[M.measurable == True].copy()
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4))
    colors = {f: f"C{i}" for i, f in enumerate(FILTERS)}
    if len(mm) == 0:
        for a in axes:
            a.text(0.5, 0.5, "no measurable maps", ha="center", va="center")
        fig.tight_layout()
        fig.savefig(f"{W}/fig_rms_split.png", dpi=100, bbox_inches="tight")
        plt.close(fig)
        return
    for filt in FILTERS:
        s = mm[mm.filt == filt]
        rep = s[s.verdict == "REPRODUCIBLE-PATTERN"]
        nr = s[s.verdict != "REPRODUCIBLE-PATTERN"]
        axes[0].scatter(nr.A8_shuffle_med_1e3, nr.A8_1e3, s=8, alpha=0.5, color=colors[filt], label=f"{filt}")
        axes[0].scatter(rep.A8_shuffle_med_1e3, rep.A8_1e3, s=18, marker="*", color=colors[filt])
        axes[1].scatter(s.r_shuffle_p95, s.r_split, s=8, alpha=0.6, color=colors[filt], label=filt)
    lim = [0.5 * np.nanmin([*mm.A8_1e3, *mm.A8_shuffle_med_1e3]),
           2 * np.nanmax([*mm.A8_1e3, *mm.A8_shuffle_med_1e3])]
    axes[0].plot(lim, lim, "k--", lw=0.6)
    axes[0].plot(lim, [2 * lim[0], 2 * lim[1]], "k:", lw=0.6)
    axes[0].set_xscale("log"); axes[0].set_yscale("log")
    axes[0].set_xlabel("shuffle median A8 (1e-3)"); axes[0].set_ylabel("real A8 (1e-3)")
    axes[0].legend(fontsize=5); axes[0].set_title("amplitude vs shuffle floor")
    axes[1].axhline(0.5, color="crimson", lw=0.7, ls="--")
    axes[1].set_xlabel("shuffle r p95"); axes[1].set_ylabel("real r_split")
    axes[1].set_title("pointing-split reproducibility vs null")
    bins = np.linspace(-1, 1, 41)
    axes[2].hist(S.r_sh.dropna(), bins=bins, alpha=0.6, label="shuffled", density=True)
    axes[2].hist(mm.r_split.dropna(), bins=bins, alpha=0.6, label="real", density=True)
    axes[2].axvline(0.5, color="crimson", lw=0.7, ls="--")
    axes[2].set_xlabel("split-half r"); axes[2].legend(fontsize=5)
    axes[2].set_title("r distributions")
    fig.tight_layout()
    fig.savefig(f"{W}/fig_rms_split.png", dpi=100, bbox_inches="tight")
    plt.close(fig)


def fig_focalplane():
    FP = pd.read_csv(f"{W}/focalplane_summary.csv")
    Z = np.load(f"{W}/focalplane_store.npz")
    fig, axes = plt.subplots(1, 5, figsize=(12, 3.2), sharey=True)
    for ax, filt in zip(axes, FILTERS):
        k = f"1061_{filt}_vecs"
        row = FP[FP.filt == filt]
        if k not in Z or len(row) == 0:
            ax.set_title(f"{filt}: no FP data"); continue
        vecs = Z[k] * 1e3
        vmax = np.nanmax(np.abs(vecs)) if np.isfinite(vecs).any() else 1.0
        im = ax.imshow(vecs, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto")
        r = row.iloc[0]
        ax.set_title(f"{filt} C_fp={r.C_fp:.2f} (p99 {r.C_fp_null_p99:.2f})"
                     + (" FP" if r.fp_pattern else ""), fontsize=6)
        ax.set_xlabel("detector slot wfi01..18", fontsize=6)
        ax.tick_params(labelsize=5)
        fig.colorbar(im, ax=ax, shrink=0.8, label="delta x1e3")
    axes[0].set_ylabel("pointing P01..P09")
    fig.suptitle("Focal-plane fractional level offsets per pointing x detector", fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_focalplane.png", dpi=100, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig_maps()
    fig_rms_split()
    fig_focalplane()
    for f in ("fig_maps.png", "fig_rms_split.png", "fig_focalplane.png"):
        p = f"{W}/{f}"
        print(f, os.path.getsize(p), "bytes", "OK<=150KB" if os.path.getsize(p) <= 150 * 1024 else "TOO BIG")
