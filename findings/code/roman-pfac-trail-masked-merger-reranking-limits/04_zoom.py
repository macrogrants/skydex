"""Enlarged F158 (+F106) zooms at two stretches for disturbed/clear candidates from the blind sheets.
usage: 04_zoom.py <code> [<code> ...]"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_mergers2/zoom", exist_ok=True)
for code in sys.argv[1:]:
    z = np.load("work/muse_mergers2/stamps/%s.npz" % code)
    filts = [f for f in ("s_f158", "s_f106") if f in z]
    fig, axes = plt.subplots(2, len(filts), figsize=(4.2 * len(filts), 7.6))
    axes = np.asarray(axes).reshape(2, len(filts))
    for j, f in enumerate(filts):
        arr = z[f]; sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
        for i, (lo, hi, lab) in enumerate([(-2, 10, "bright stretch"), (-1, 3.5, "faint stretch")]):
            ax = axes[i, j]
            ax.imshow(arr, origin="lower", cmap="gray_r", vmin=lo * sg, vmax=hi * sg, interpolation="nearest")
            ax.add_patch(plt.Circle((90, 90), 0.4 / 0.055, fill=False, color="tab:red", lw=1.0))
            ax.set_title("%s %s %s" % (code, f[2:].upper(), lab), fontsize=10); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig("work/muse_mergers2/zoom/%s.png" % code, dpi=110); plt.close(fig)
    print(code, "done", flush=True)
