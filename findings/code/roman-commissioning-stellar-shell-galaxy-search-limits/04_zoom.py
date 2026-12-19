"""Native-resolution zooms (centre 11 arcsec, ds1) for codes given on the command line:
F158 bright+faint stretch, second-filter bright+faint, plus radial profile panel.
usage: 04_zoom.py SG-1049-01 SG-1062-03 ..."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

HALF = 180; PX = 0.055; ZH = 100  # zoom half-width px => 11 arcsec square
os.makedirs("work/muse_shellgal/zoom", exist_ok=True)

def stretch(arr, k_hi):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    return -2 * sg, k_hi * sg

for code in sys.argv[1:]:
    path = "work/muse_shellgal/stamps/%s.npz" % code
    if not os.path.exists(path):
        print(code, "NO STAMP"); continue
    z = np.load(path)
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    panels = []
    if "s_f158" in z: panels.append(("F158 bright", z["s_f158"], 10))
    if "s_f158" in z: panels.append(("F158 faint", z["s_f158"], 3))
    sec = "s_f106" if "s_f106" in z else ("s_f062" if "s_f062" in z else None)
    if sec:
        panels.append((sec[2:].upper() + " bright", z[sec], 10))
        panels.append((sec[2:].upper() + " faint", z[sec], 3))
    for ax, (title, arr, k) in zip(axes.flat, panels):
        c = arr[HALF - ZH:HALF + ZH + 1, HALF - ZH:HALF + ZH + 1]
        lo, hi = stretch(c, k)
        ax.imshow(c, origin="lower", cmap="gray_r", vmin=lo, vmax=hi, interpolation="nearest")
        ax.add_patch(plt.Circle((ZH, ZH), 1.0 / PX, fill=False, color="tab:red", lw=0.8))
        ax.add_patch(plt.Circle((ZH, ZH), 2.5 / PX, fill=False, color="tab:orange", lw=0.8))
        ax.add_patch(plt.Circle((ZH, ZH), 4.0 / PX, fill=False, color="tab:green", lw=0.8))
        ax.set_title("%s %s" % (code, title), fontsize=10); ax.set_xticks([]); ax.set_yticks([])
    for ax in axes.flat[len(panels):]:
        if ax is axes.flat[-1]:
            # radial profile panel last
            st = z["s_f158"]; yy, xx = np.mgrid[0:st.shape[0], 0:st.shape[1]]
            r = np.hypot(xx - HALF, yy - HALF) * PX
            bg = np.nanmedian(st[(r >= 8) & (r <= 9.9)])
            bins = np.arange(0, 9.01, 0.15); prof = []
            for i in range(len(bins) - 1):
                m = (r >= bins[i]) & (r < bins[i + 1]); prof.append(np.nanmean(st[m] - bg))
            ax.plot(0.5 * (bins[:-1] + bins[1:]), prof, ".-", ms=3)
            ax.set_yscale("symlog", linthresh=np.nanmax(np.abs(prof)) * 0.01 + 1e-9)
            ax.set_xlabel("r (arcsec)"); ax.set_ylabel("F158 mean SB (bg-sub)")
            ax.set_title("%s radial profile" % code, fontsize=10)
        else:
            ax.axis("off")
    fig.suptitle("%s zoom (red=1in orange=2.5in green=4in)" % code, fontsize=11)
    fig.tight_layout()
    fig.savefig("work/muse_shellgal/zoom/%s.png" % code, dpi=100)
    plt.close(fig)
    print(code, "zoom done", flush=True)
