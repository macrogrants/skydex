"""Zoom panels (centre 81px, bright+faint stretches, F158/F106) for tentative
clumpy/ambiguous/merger candidates listed below (from blind sheet inspection).
usage: 07_zoom.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HALF = 90
CODES = ["KC-1049-03", "KC-1049-06", "KC-1049-12", "KC-1049-17", "KC-1049-18", "KC-1049-24", "KC-1049-26",
         "KC-1062-07", "KC-1062-08", "KC-1062-11", "KC-1062-15", "KC-1062-19", "KC-1062-20", "KC-1062-22",
         "KC-1062-26", "KC-1062-28", "KC-1062-30",
         "KC-1084-06", "KC-1084-14", "KC-1084-22", "KC-1084-28"]
os.makedirs("work/muse_knotclusters/zoom", exist_ok=True)
def panel(ax, arr, title, vmax_mult):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    c = arr[HALF-40:HALF+41, HALF-40:HALF+41]
    ax.imshow(c, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=vmax_mult * sg, interpolation="nearest")
    ax.add_patch(plt.Circle((40, 40), 0.4 / 0.055, fill=False, color="tab:red", lw=0.9))
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
for si in range(0, len(CODES), 3):
    chunk = CODES[si:si+3]
    fig, axes = plt.subplots(3, 4, figsize=(14, 10))
    for j, code in enumerate(chunk):
        z = np.load("work/muse_knotclusters/stamps/%s.npz" % code)
        panels = [("s_f158", "F158")] + ([("s_f106", "F106")] if "s_f106" in z else [])
        for k, (pk, lab) in enumerate(panels):
            panel(axes[j, k*2], z[pk], "%s %s bright" % (code, lab), 10)
            panel(axes[j, k*2+1], z[pk], "%s %s faint" % (code, lab), 3.5)
        if len(panels) == 1:
            axes[j, 2].axis("off"); axes[j, 3].axis("off")
    for j in range(len(chunk), 3):
        for ax in axes[j]: ax.axis("off")
    fig.suptitle("knotclusters zoom sheet %d (centre 4.46 arcsec, red circle 0.4 arcsec)" % (si//3+1), fontsize=11)
    fig.tight_layout()
    fig.savefig("work/muse_knotclusters/zoom/zoom_%02d.png" % (si//3+1), dpi=100)
    plt.close(fig)
print("zooms done", len(CODES))
