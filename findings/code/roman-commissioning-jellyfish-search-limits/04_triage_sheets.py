import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TH = "work/muse_jellyfish/figs/inspect/thumbs"
P = []
for prog in ("1061", "1049", "1062", "1084"):
    for suffix in ("rendered", "edge_rendered"):
        try:
            d = pd.read_csv(f"work/muse_jellyfish/results/passers_{prog}_{suffix}.csv", dtype={"prog": str})
            P.append(d)
        except FileNotFoundError:
            pass
P = pd.concat(P, ignore_index=True).sort_values("passer_id")
P.to_csv("work/muse_jellyfish/results/passers_rendered_all.csv", index=False)
print("rendered total", len(P), "peak<=2:", int((P.peak_offset_arcsec <= 2.0).sum()))

def make(ids, per, ncol, pathfmt, title):
    nrow = int(np.ceil(per / ncol))
    for si in range(0, len(ids), per):
        chunk = ids[si:si + per]
        fig, axes = plt.subplots(nrow, ncol, figsize=(ncol * 3.0, nrow * 3.1))
        axes = np.atleast_1d(axes).ravel()
        for ax in axes:
            ax.axis("off")
        for k, pid in enumerate(chunk):
            ax = axes[k]
            ax.imshow(plt.imread(f"{TH}/thumb_{int(pid):04d}.png")); ax.axis("off")
            ax.set_title(f"#{int(pid)}", fontsize=11)
        fig.suptitle(title + f" sheet {si//per+1}: ids {chunk[0]}-{chunk[-1]}", fontsize=12)
        fig.tight_layout()
        fig.savefig(pathfmt.format(si // per + 1), dpi=100); plt.close(fig)
        print(pathfmt.format(si // per + 1), flush=True)

centred = P.loc[P.peak_offset_arcsec <= 2.0, "passer_id"].values
offset = P.loc[P.peak_offset_arcsec > 2.0, "passer_id"].values
make(centred, 20, 5, "work/muse_jellyfish/figs/inspect/centred_sheet_{:02d}.png",
     "CENTRED peak<=2arcsec (cyan=away, red=toward)")
make(offset, 40, 8, "work/muse_jellyfish/figs/inspect/offset_sheet_{:02d}.png",
     "OFFSET peak>2arcsec")
print("centred sheets", int(np.ceil(len(centred) / 20)), "offset sheets", int(np.ceil(len(offset) / 40)))
