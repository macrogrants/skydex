"""Blind injected-knot sheets: control F158 stamps with 2 synthetic off-centre knots
(injected in 02_stamps.py, stored as stamps/<code>_injknot.npz), shuffled seed 20261212.
Codes INJKC-<nn>; mapping only in work/muse_knotclusters/injkey.csv (not on sheets).
usage: 04_inject_sheets.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HALF = 90
os.makedirs("work/muse_knotclusters/inj_sheets", exist_ok=True)
files = sorted(glob.glob("work/muse_knotclusters/stamps/KC-*_injknot.npz"))
print("injected control stamps", len(files), flush=True)
rng = np.random.default_rng(20261212)
order = rng.permutation(len(files))
key = []
for i, idx in enumerate(order):
    code = "INJKC-%02d" % (i + 1)
    src = files[idx].split("/")[-1].replace("_injknot.npz", "")
    key.append(dict(injcode=code, srccode=src))
K = pd.DataFrame(key); K.to_csv("work/muse_knotclusters/injkey.csv", index=False)
def show(ax, arr, title):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    ax.imshow(arr, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=10 * sg, interpolation="nearest")
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
per = 6
for si in range(0, len(K), per):
    chunk = K.iloc[si:si + per]
    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    for j, r in enumerate(chunk.itertuples()):
        z = np.load("work/muse_knotclusters/stamps/%s_injknot.npz" % r.srccode)
        show(axes.flat[j], z["s_f158"], "%s F158 knot-injected" % r.injcode)
    for ax in axes.flat[len(chunk):]:
        ax.axis("off")
    fig.suptitle("muse_knotclusters blind knot-injection sheet %d" % (si // per + 1), fontsize=10)
    fig.tight_layout()
    fig.savefig("work/muse_knotclusters/inj_sheets/sheet_%02d.png" % (si // per + 1), dpi=100)
    plt.close(fig)
print("inj sheets done", len(K))
