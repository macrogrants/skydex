"""muse_1043flatpix 05_figs: census + exemplar figures from saved
products only (verdicts_prepixel.csv, crops). PNGs sized <=150 KB."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1043flatpix"
FIG = f"{W}/figs"
os.makedirs(FIG, exist_ok=True)


def size_check(p):
    sz = os.path.getsize(p)
    print(p, sz)
    assert sz <= 150000, f"figure over 150 KB: {p} {sz}"


def main():
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str})
    ok = V[[str(x).lower() in ("true", "1") for x in V.measurable]].copy()
    pas = set((r.filt, r.det) for r in V[V.verdict == "REPRODUCIBLE-PER-PIXEL-FLAT"].itertuples())
    # Fig1: A_repro_min vs sensitivity floor; A_pix vs noise floor
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for filt, mk, lab in (("F062", "o", "F062"), ("F158", "s", "F158")):
        s = ok[ok.filt == filt]
        axes[0].errorbar(s.sens_floor_1e3, s.A_repro_min_1e3, fmt=mk, ms=4, alpha=0.75, label=lab)
        axes[1].errorbar(s.noise_cons_1e3, s.A_pix_1e3, fmt=mk, ms=4, alpha=0.75, label=lab)
    for r in ok.itertuples():
        if (r.filt, r.det) in pas:
            axes[0].plot(r.sens_floor_1e3, r.A_repro_min_1e3, "*", ms=13, color="crimson")
            axes[1].plot(r.noise_cons_1e3, r.A_pix_1e3, "*", ms=13, color="crimson")
    lims = [0.3, 300]
    axes[0].plot(lims, lims, "k--", lw=0.8)
    axes[0].plot(lims, [3.1623 * x for x in lims], "k:", lw=0.8)
    axes[0].set_xscale("log"); axes[0].set_yscale("log")
    axes[0].set_xlim(lims); axes[0].set_ylim(0.3, 300)
    axes[0].set_xlabel("sensitivity floor sqrt(max(roll med, sigma_cov)) [1e-3]")
    axes[0].set_ylabel("A_repro_min (min epoch-pair cov)^0.5 [1e-3]")
    axes[0].set_title("(A) amplitude vs floor (dotted 3.16x)", fontsize=10)
    axes[1].plot(lims, lims, "k--", lw=0.8)
    axes[1].plot(lims, [2 * x for x in lims], "k:", lw=0.8)
    axes[1].set_xscale("log"); axes[1].set_yscale("log")
    axes[1].set_xlim(lims); axes[1].set_ylim(lims)
    axes[1].set_xlabel("noise (median pairdiff RMS/sqrt(6)) [1e-3]")
    axes[1].set_ylabel("A_pix (combined high-pass RMS) [1e-3]")
    axes[1].set_title("(B) combined RMS vs noise (dotted 2x)", fontsize=10)
    for ax in axes:
        ax.legend(fontsize=8); ax.grid(alpha=0.25)
    fig.tight_layout()
    p1 = f"{FIG}/fig_census.png"
    fig.savefig(p1, dpi=110)
    plt.close(fig)
    size_check(p1)
    # Fig2: exemplar crops
    crops = {}
    # display group only (planted group); other crops stay in work/ as
    # saved products but are not plotted (keeps the PNG <= 150 KB)
    for g in (("F158", "wfi07"),):
        p = f"{W}/crop_{g[0]}_{g[1]}.npz"
        if os.path.exists(p):
            crops[g] = np.load(p)
    if crops:
        names = ["E1", "E2", "E3", "Hall"]
        fig, axes = plt.subplots(len(crops), 4, figsize=(9, 2.6 * len(crops)))
        if len(crops) == 1:
            axes = axes[None, :]
        for ri, (g, z) in enumerate(sorted(crops.items())):
            for ci, nm in enumerate(names):
                ax = axes[ri, ci]
                # 8-px block-mean display only (figure rendering;
                # no statistic is computed from the display array)
                a = z[nm]
                hh, ww = (a.shape[0] // 16) * 16, (a.shape[1] // 16) * 16
                ad = np.nanmean(a[:hh, :ww].reshape(hh // 16, 16, ww // 16, 16), axis=(1, 3))
                im = ax.imshow(ad, cmap="RdBu_r", vmin=-0.02, vmax=0.02, origin="lower", interpolation="nearest")
                ax.set_title(nm, fontsize=9)
                ax.set_xticks([]); ax.set_yticks([])
        fig.suptitle("F158 wfi07 central-crop mean-f maps (16-px block-mean display)", fontsize=10)
        fig.subplots_adjust(right=0.88, top=0.82)
        cax = fig.add_axes([0.90, 0.15, 0.015, 0.7])
        fig.colorbar(im, cax=cax, label="fractional")
        p2 = f"{FIG}/fig_exemplar.png"
        fig.savefig(p2, dpi=70)
        plt.close(fig)
        size_check(p2)
    # Fig3: per-group r_epoch_min vs roll p95 + A_repro_b ratio
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    x = np.arange(len(ok))
    axes[0].plot(x, ok.r_epoch_min, "o", ms=4, label="r_epoch_min")
    axes[0].plot(x, ok.r_roll_p95, "s", ms=4, label="r_roll_p95")
    axes[0].axhline(0, color="k", lw=0.8)
    axes[0].set_ylabel("correlation")
    axes[0].set_title("(A) min epoch-pair r vs roll-shuffle p95")
    axes[0].legend(fontsize=8); axes[0].grid(alpha=0.25)
    ratio = ok.A_repro_b_1e3 / np.where(ok.A_repro_min_1e3 > 0, ok.A_repro_min_1e3, np.nan)
    axes[1].plot(x, ratio, "o", ms=4, label="A_repro_b/A_repro_min")
    axes[1].axhline(0.5, color="k", ls=":", lw=0.9)
    axes[1].set_ylabel("bright/primary ratio")
    axes[1].set_title("(B) bright amplitude ratio (dotted 0.5)", fontsize=10)
    axes[1].set_xlabel("group index (F062 wfi01-18, then F158 wfi01-18 as in verdicts table)")
    axes[1].grid(alpha=0.25); axes[1].legend(fontsize=8)
    fig.tight_layout()
    p3 = f"{FIG}/fig_controls.png"
    fig.savefig(p3, dpi=110)
    plt.close(fig)
    size_check(p3)
    print("FIGS DONE")


if __name__ == "__main__":
    main()
