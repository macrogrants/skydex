"""muse_eclipticflatpix 05_figs: figures (sizes checked; viewed)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_eclipticflatpix"
os.makedirs(f"{W}/figs", exist_ok=True)
COL = {"P1020_T120": "#2471a3", "P1020_T307": "#7d3c98", "P1083_T294": "#b7950b"}


def main():
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str, "texp_class": str})
    mm = V[[str(x).lower() in ("true", "1") for x in V.measurable]]
    pas = V[V.verdict == "REPRODUCIBLE-PIXEL-GAIN"]
    # fig1: covRMS vs floor (per texp class, never pooled in stats; plot colours only)
    #        + significance r*sqrt(N) histogram with frozen gate at 5
    fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.8))
    for texp, sub in mm.groupby("texp_class"):
        ax[0].scatter(sub.floor_amp_1e3, sub.covRMS_h_1e3, s=13, label=str(texp), color=COL.get(str(texp)))
    if len(pas):
        ax[0].scatter(pas.floor_amp_1e3, pas.covRMS_h_1e3, s=70, marker="*", color="crimson", label="gate passers")
    lim = max(float(np.nanmax(mm.covRMS_h_1e3)) if len(mm) else 1.0, 1.0) * 1.15
    ax[0].set_xscale("log"); ax[0].set_yscale("log")
    xs = np.logspace(np.log10(max(float(np.nanmin(mm.floor_amp_1e3)) * 0.8, 1e-3)) if len(mm) else -3,
                     np.log10(lim), 50) if len(mm) else np.array([0.1, 1, 10])
    ax[0].plot(xs, np.sqrt(10) * xs, "k--", lw=1, label="gate 1 line (cov > 10x floor cov)")
    ax[0].axhline(1.0, color="gray", lw=1, ls=":", label="1e-3 materiality floor")
    ax[0].set_xlabel("per-group floor amplitude sqrt(max(null med, sigma_cov)) (x1e-3)")
    ax[0].set_ylabel("split-half covRMS_h (x1e-3, H8)")
    ax[0].set_title("A: ecliptic per-pixel flat amplitude vs null floor")
    ax[0].legend(fontsize=7)
    sig = mm.r_h * np.sqrt(mm.common_h.astype(float))
    ax[1].hist(sig.dropna(), bins=40, color="#2471a3", alpha=0.85)
    ax[1].axvline(5.0, color="k", ls="--", lw=1, label="gate 3 line (r*sqrt(N)=5)")
    if len(pas):
        ax[1].scatter(pas.r_h * np.sqrt(pas.common_h.astype(float)), np.zeros(len(pas)) + max(sig.max() * 0.92, 1), marker="*", s=100, color="crimson")
    ax[1].set_xlabel("r_h * sqrt(N_h)  (split-half significance)")
    ax[1].set_ylabel("measurable groups")
    ax[1].set_title("B: split-half significance distribution")
    ax[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"{W}/figs/fig_cov.png", dpi=110)
    plt.close(fig)
    # fig2: primary vs bright covRMS
    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    for texp, sub in mm.groupby("texp_class"):
        ax.scatter(sub.covRMS_h_1e3, sub.covRMS_bh_1e3, s=15, label=str(texp), color=COL.get(str(texp)))
    if len(mm):
        lim2 = max(float(np.nanmax(mm.covRMS_h_1e3)), float(np.nanmax(mm.covRMS_bh_1e3))) * 1.1
        ax.plot([0, lim2], [0, lim2], "k--", lw=1, label="equal")
        ax.plot([0, lim2], [0, 0.5 * lim2], "gray", lw=1, ls=":", label="gate 4 line (bright >= 0.5 primary)")
    if len(pas):
        ax.scatter(pas.covRMS_h_1e3, pas.covRMS_bh_1e3, s=80, marker="*", color="crimson", label="gate passers")
    ax.set_xlabel("primary covRMS_h (x1e-3)")
    ax.set_ylabel("bright-dilation covRMS_bh (x1e-3)")
    ax.set_title("Ecliptic per-pixel flat amplitude: primary vs bright variant")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/figs/fig_bright.png", dpi=110)
    plt.close(fig)
    # fig3: target crop (real Fh, differential Dh, planted Ph) + histogram
    tp = f"{W}/target_crop.npz"
    if os.path.exists(tp):
        z = np.load(tp)
        Fh, Dh, Ph = z["Fh"], z["Dh"], z["Ph"]
        PL = pd.read_csv(f"{W}/planted.csv")
        t = PL[PL.case == "planted"].iloc[0]
        lab = f"{int(t.prog)} {t.texp_class} {t.filt} {t.det}"
        vals = Fh[np.isfinite(Fh)]
        med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med))); sigv = 1.4826 * mad
        # display downsampled x6 (mechanics: keeps PNG under the 150 KB image limit;
        # statistics are unaffected, this panel is illustrative)
        Fd, Dd, Pd = Fh[::8, ::8], Dh[::8, ::8], Ph[::8, ::8]
        fig, ax = plt.subplots(1, 3, figsize=(9, 2.8))
        im = ax[0].imshow(Fd, cmap="RdBu_r", vmin=med - 3 * sigv, vmax=med + 3 * sigv, interpolation="nearest")
        ax[0].set_title("full H8 map (crop /8)")
        fig.colorbar(im, ax=ax[0], shrink=0.85)
        im2 = ax[1].imshow(Dd, cmap="RdBu_r", vmin=-0.03, vmax=0.03, interpolation="nearest")
        ax[1].set_title("planted differential D_h (crop /8)")
        fig.colorbar(im2, ax=ax[1], shrink=0.85)
        im3 = ax[2].imshow(Pd, cmap="RdBu_r", vmin=-0.03, vmax=0.03, interpolation="nearest")
        ax[2].set_title("planted H8(P) (crop /8)")
        fig.colorbar(im3, ax=ax[2], shrink=0.85)
        fig.suptitle(f"planted target {lab}", fontsize=10)
        fig.tight_layout(rect=[0, 0, 1, 0.92])
        fig.savefig(f"{W}/figs/fig_map.png", dpi=75)
        plt.close(fig)
    for f in sorted(os.listdir(f"{W}/figs")):
        print(f, os.path.getsize(f"{W}/figs/{f}"))


if __name__ == "__main__":
    main()
