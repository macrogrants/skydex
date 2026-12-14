"""muse_bulgeflatpix 05_figs: figures (sizes checked; viewed)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgeflatpix"
os.makedirs(f"{W}/figs", exist_ok=True)


def main():
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str})
    mm = V[V.measurable == True] if str(V.measurable.dtype) == "bool" else V[[str(x).lower() in ("true", "1") for x in V.measurable]]
    pas = V[V.verdict == "PIXEL-FLAT-PATTERN"]
    # fig1: covRMS vs null max, and r_split
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    ax[0].scatter(mm.shmaxRMS_1e3, mm.covRMS_1e3, s=14, color="#2471a3", label="real groups")
    x = np.array([0, max(np.nanmax(mm.shmaxRMS_1e3) * 1.2, 1)])
    ax[0].plot(x, 2 * x, "k--", lw=1, label="gate 1 line (2x max null)")
    ax[0].axhline(1.0, color="gray", lw=1, ls=":", label="1e-3 materiality floor")
    if len(pas):
        ax[0].scatter(pas.shmaxRMS_1e3, pas.covRMS_1e3, s=60, marker="*", color="crimson", label="gate passers")
    ax[0].set_xlabel("max shift/shuffle null covRMS (x1e-3)")
    ax[0].set_ylabel("split-half covRMS (x1e-3)")
    ax[0].set_title("A: pixel-flat amplitude vs null floor")
    ax[0].legend(fontsize=7)
    ax[1].hist(mm.r_split.dropna(), bins=40, color="#2471a3", alpha=0.8)
    ax[1].axvline(0.01, color="k", ls="--", lw=1, label="gate 2 line (r>=0.01)")
    if len(pas):
        ax[1].scatter(pas.r_split, np.zeros(len(pas)) + 8, marker="*", s=90, color="crimson")
    ax[1].set_yticks(range(0, int(np.nanmax(np.histogram(mm.r_split.dropna(), bins=40)[0])) + 2))
    ax[1].set_xlabel("r_split (pixel split-half correlation)")
    ax[1].set_ylabel("groups")
    ax[1].set_title("B: split-half correlations")
    ax[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"{W}/figs/fig_cov.png", dpi=110)
    plt.close(fig)
    # fig2: primary vs bright covRMS
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.scatter(mm.covRMS_1e3, mm.covRMSB_1e3, s=14, color="#2471a3")
    if len(mm):
        lim = max(np.nanmax(mm.covRMS_1e3), np.nanmax(mm.covRMSB_1e3)) * 1.1
        ax.plot([0, lim], [0, lim], "k--", lw=1, label="equal")
        ax.plot([0, lim], [0, 0.5 * lim], "gray", lw=1, ls=":", label="gate 3 line (bright >= 0.5 primary)")
    if len(pas):
        ax.scatter(pas.covRMS_1e3, pas.covRMSB_1e3, s=70, marker="*", color="crimson", label="gate passers")
    ax.set_xlabel("primary covRMS (x1e-3)")
    ax.set_ylabel("bright-dilation covRMS (x1e-3)")
    ax.set_title("Per-pixel flat amplitude: primary vs bright-mask variant")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/figs/fig_bright.png", dpi=110)
    plt.close(fig)
    # fig3: full map of the strongest gate-passing group (Amendment M2:
    # presentation mechanics; the as-run fig showed the unmeasurable
    # planted-target group F146 wfi07 full-res map instead). Stride-4
    # subsampled full-primary map, so neighbouring shown pixels are
    # 4 native pixels apart.
    if len(pas):
        top = pas.loc[pas.covRMS_1e3.idxmax()]
        full = np.load(f"{W}/maps_stride4/{top.filt}_{top.det}.npz")["fullP4"]
        lab = f"{top.filt} {top.det} (stride4, strongest passer)"
    else:
        first = mm.iloc[0] if len(mm) else None
        full = np.load(f"{W}/maps_stride4/{first.filt}_{first.det}.npz")["fullP4"] if first is not None else None
        lab = f"{first.filt} {first.det} (stride4)" if first is not None else "none"
    if full is not None:
        vals = full[np.isfinite(full)]
        med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        crop = full[:1024, :1024] if full.shape[0] > 1024 else full
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.8))
        im = ax[0].imshow(crop, cmap="RdBu_r", vmin=med - 3 * sig, vmax=med + 3 * sig, interpolation="nearest")
        ax[0].set_title(f"full-mean map {lab}\n(+-3 robust sigma)", fontsize=10)
        fig.colorbar(im, ax=ax[0], shrink=0.8)
        sub = vals[::13]
        ax[1].hist(np.clip(sub, -5 * sig, 5 * sig), bins=60, color="#2471a3")
        ax[1].set_xlabel("fractional value (clipped +-5 sigma)")
        ax[1].set_ylabel("pixels (1/13 subsample)")
        ax[1].set_title("pixel value distribution")
        fig.tight_layout()
        fig.savefig(f"{W}/figs/fig_map.png", dpi=110)
        plt.close(fig)
    for f in sorted(os.listdir(f"{W}/figs")):
        print(f, os.path.getsize(f"{W}/figs/{f}"))


if __name__ == "__main__":
    main()
