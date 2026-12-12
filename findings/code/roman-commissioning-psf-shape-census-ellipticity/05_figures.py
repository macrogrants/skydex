import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
# Step 5: two figures (<150 KB each).
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main():
    pd.set_option("display.width", 200)
    per = pd.read_csv("work/muse_psfshape/per_detector.csv", dtype={"prog": str})
    fig, axes = plt.subplots(2, 1, figsize=(8.0, 5.2), dpi=68, sharex=True)
    ax = axes[0]
    for (prog, filt), sub in per.groupby(["prog", "filt"]):
        sub = sub.sort_values("det")
        ax.plot(sub["det"], sub["e_med_abs"], marker="o", ms=3, lw=1.2, label=f"{prog} {filt}")
    ax.set_ylabel("|e_med| (sky)")
    ax.set_title("PSF ellipticity locus amplitude by detector (median vector, pooled exposures)")
    ax.legend(fontsize=7, ncol=3); ax.grid(alpha=0.3)
    ax = axes[1]
    for (prog, filt), sub in per.groupby(["prog", "filt"]):
        sub = sub.sort_values("det")
        ax.plot(sub["det"], sub["sigma_e"], marker="s", ms=3, lw=1.2, label=f"{prog} {filt}")
    ax.set_ylabel("sigma_e (robust, per component)")
    ax.set_xlabel("Detector (WFI number)")
    ax.legend(fontsize=7, ncol=3); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("work/muse_psfshape/fig_per_detector.png")
    plt.close(fig)

    fd = pd.read_csv("work/muse_psfshape/filter_dependence.csv", dtype={"prog": str})
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.4), dpi=88)
    ax = axes[0]
    order = ["F062", "F087", "F106", "F129", "F158", "F184"]
    sub2 = fd[fd["prog"] == "1062"]
    med = sub2.groupby("filt")["sigma_e_ratio"].median().reindex([f for f in order if f in sub2["filt"].unique()])
    print("fig_filter left (1062 sigma_e_ratio median by filter):", {str(k): float(v) for k, v in med.items()})
    assert len(med) >= 2, "empty left panel series"
    ax.plot(med.index, med.values, marker="o")
    ax.axhline(1.0, color="k", lw=0.8)
    ax.set_ylabel("sigma_e / sigma_e(F062), median over detectors")
    ax.set_title("1062 filter dependence (matched tile)")
    ax.tick_params(axis="x", rotation=30); ax.grid(alpha=0.3)
    ax = axes[1]
    for prog in ["1049", "1062"]:
        s = fd[fd["prog"] == prog]
        x = np.arange(len(s))
        print(f"fig_filter right ({prog}): n={len(s)} d_e_med_abs range [{s['d_e_med_abs'].min():.5f}, {s['d_e_med_abs'].max():.5f}] median {s['d_e_med_abs'].median():.5f}")
        assert len(s) > 0, f"empty right panel series for {prog}"
        ax.scatter(x, s["d_e_med_abs"], s=14, label=prog)
    ax.axhline(0.0, color="k", lw=0.8)
    ax.set_ylabel("d |e_med| vs F062 same detector")
    ax.set_xlabel("Detector-filter rows (1049: F158; 1062: all filters vs F062)")
    ax.set_title("Filter differences in locus amplitude")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("work/muse_psfshape/fig_filter.png")
    plt.close(fig)
    for f in ["fig_per_detector.png", "fig_filter.png"]:
        p = f"work/muse_psfshape/{f}"
        print(f, os.path.getsize(p), "bytes")

if __name__ == "__main__":
    main()
