"""muse_kepflatpix 05_figs: figures from frozen summaries/products.
No new statistics beyond display choices stated here (common scales)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_kepflatpix"
PROD = f"{W}/detprod"


def save_fig(fig, path, dpi):
    """Save PNG then palette-quantise (display only; noisy per-pixel
    maps otherwise exceed the 150 KB image staging limit)."""
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.convert("P", palette=Image.ADAPTIVE, colors=128).save(path, optimize=True)
DET = [f"wfi{d:02d}" for d in range(1, 19)]


def main():
    M = pd.read_csv(f"{W}/maps_summary.csv")
    rep = set(M.loc[M["verdict"] == "REPRODUCIBLE-PER-PIXEL-FLAT", "det"]) if "verdict" in M else set()
    meas = M[M["measurable"] == True] if "measurable" in M else M
    thumbs = {}
    allv = []
    for d in DET:
        z = np.load(f"{PROD}/{d}.npz")
        thumbs[d] = np.asarray(z["thumb_Hall"], dtype=float)
        allv.append(thumbs[d].ravel())
    allv = np.concatenate(allv)
    vmax = float(np.nanpercentile(np.abs(allv[np.isfinite(allv)]), 98)) * 1e3
    if not np.isfinite(vmax) or vmax <= 0:
        vmax = 1.0
    fig, axes = plt.subplots(3, 6, figsize=(9.5, 5.2))
    im = None
    for ax, d in zip(axes.ravel(), DET):
        im = ax.imshow(thumbs[d] * 1e3, cmap="RdBu_r", vmin=-vmax, vmax=vmax, origin="lower")
        ax.set_title(d + ("*" if d in rep else ""), fontsize=9)
        ax.set_xticks([]); ax.set_yticks([])
        if d in rep:
            for s in ax.spines.values():
                s.set_edgecolor("red"); s.set_linewidth(2)
    fig.suptitle("Kepler 1087 F146 per-pixel flat high-pass maps (16-px bins), x1e3 (* = passes all frozen gates)")
    if im is not None:
        cax = fig.add_axes([0.935, 0.18, 0.018, 0.64])
        fig.colorbar(im, cax=cax, label="fractional x1e3")
    fig.tight_layout(rect=[0, 0, 0.92, 0.94])
    save_fig(fig, f"{W}/fig_maps.png", 68)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    ax = axes[0]
    ax.scatter(meas["noise_rms_1e3"], meas["A_pix_1e3"], s=35)
    lim = [0, max(float(meas["noise_rms_1e3"].max()), float(meas["A_pix_1e3"].max())) * 1.15]
    ax.plot(lim, lim, color="grey", ls="--", label="A = noise floor")
    ax.plot(lim, [2 * x for x in lim], color="red", ls=":", label="frozen gate 2x floor")
    rr = meas[meas["det"].isin(rep)]
    if len(rr):
        ax.scatter(rr["noise_rms_1e3"], rr["A_pix_1e3"], marker="*", s=220, color="red", label="passes all gates")
    ax.set_xlabel("epoch-difference noise RMS x1e3"); ax.set_ylabel("A_pix x1e3")
    ax.set_title("A per-pixel amplitude vs noise floor"); ax.legend(fontsize=8)
    ax = axes[1]
    ax.scatter(meas["r_shuffle_p95"], meas["r_epoch"], s=35)
    ax.plot([-0.2, 1], [-0.2, 1], color="grey", ls="--")
    ax.axhline(0.5, color="red", ls=":", label="frozen r>=0.5")
    if len(rr):
        ax.scatter(rr["r_shuffle_p95"], rr["r_epoch"], marker="*", s=220, color="red")
    ax.set_xlabel("spatial-shuffle r_epoch p95"); ax.set_ylabel("real r_epoch (H)")
    ax.set_title("B epoch split-half vs shuffle"); ax.legend(fontsize=8)
    ax = axes[2]
    ax.scatter(meas["r_rand"], meas["r_epoch"], s=35)
    ax.plot([-0.2, 1], [-0.2, 1], color="grey", ls="--")
    ax.axhline(0.5, color="red", ls=":", label="frozen r>=0.5")
    ax.axvline(0.5, color="red", ls=":")
    if len(rr):
        ax.scatter(rr["r_rand"], rr["r_epoch"], marker="*", s=220, color="red")
    ax.set_xlabel("r_rand (stratified random halves)"); ax.set_ylabel("r_epoch")
    ax.set_title("C random split vs epoch split"); ax.legend(fontsize=8)
    fig.suptitle("Kepler 1087 F146 per-pixel flat amplitude and reproducibility vs frozen controls")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save_fig(fig, f"{W}/fig_rms_split.png", 90)

    # example crop: first passing detector, else wfi07, else first measurable
    meas_dets = sorted(meas["det"].astype(str)) if len(meas) else sorted(M["det"].astype(str))
    focal = sorted(rep)[0] if rep else meas_dets[0]
    z = np.load(f"{PROD}/{focal}.npz")
    def bin2(a):
        a = np.asarray(a, dtype=float)
        h = (a.shape[0] // 2) * 2; w = (a.shape[1] // 2) * 2
        return np.nanmean(a[:h, :w].reshape(h // 2, 2, w // 2, 2), axis=(1, 3))
    Hall = bin2(z["crop_Hall"]); HA = bin2(z["crop_HA"]); HB = bin2(z["crop_HB"])
    v = float(np.nanpercentile(np.abs(Hall[np.isfinite(Hall)]), 98)) * 1e3 if np.isfinite(Hall).any() else 1.0
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.4))
    for ax, arr, ttl in zip(axes, [Hall, HA, HB, HA - HB],
                            [f"{focal} combined H", "epoch A H", "epoch B H", "A - B"]):
        im = ax.imshow(arr * 1e3, cmap="RdBu_r", vmin=-v, vmax=v, origin="lower")
        ax.set_title(ttl, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"Kepler 1087 F146 per-pixel high-pass crop 1024x1024 px shown in 2-px bins ({focal}), x1e3, common scale")
    cax = fig.add_axes([0.935, 0.2, 0.015, 0.6])
    fig.colorbar(im, cax=cax, label="fractional x1e3")
    fig.tight_layout(rect=[0, 0, 0.92, 0.9])
    save_fig(fig, f"{W}/fig_example.png", 75)
    for fn in ("fig_maps.png", "fig_rms_split.png", "fig_example.png"):
        print(fn, os.path.getsize(f"{W}/{fn}"))


if __name__ == "__main__":
    main()
