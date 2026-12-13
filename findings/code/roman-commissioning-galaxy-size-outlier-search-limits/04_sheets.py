import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Contact sheets: ALL quantitative pixel passers (candidate classes) + frozen
# 10% random spot-check of quantitative failures per prog x tail (RULES §8).
import glob
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
rng = np.random.default_rng(20261212)
os.makedirs("work/muse_sizeoutliers/results/sheets", exist_ok=True)
sel_rows = []
for f in sorted(glob.glob("work/muse_sizeoutliers/results/pixel_*.csv")):
    P = pd.read_csv(f); prog = str(P.prog.iloc[0])
    for tail in ("large", "compact"):
        T = P[P["tail"] == tail]
        pas = T[T.pixel_class.str.contains("candidate", na=False)]
        fail = T[~T.pixel_class.str.contains("candidate", na=False)]
        nf = int(np.ceil(0.10 * len(fail))) if len(fail) else 0
        spot = fail.sample(n=nf, random_state=20261212) if nf else fail.iloc[0:0]
        S = pd.concat([pas.assign(grp="passer"), spot.assign(grp="spotcheck-failure")])
        S.to_csv(f"work/muse_sizeoutliers/results/sheet_sel_{prog}_{tail}.csv", index=False)
        sel_rows.append(S)
        # paginate 12 per sheet
        for pg in range(int(np.ceil(len(S) / 12)) if len(S) else 0):
            chunk = S.iloc[pg * 12:(pg + 1) * 12]
            fig, axes = plt.subplots(3, 4, figsize=(16, 12)); axes = axes.ravel()
            for ax, (_, r) in zip(axes, chunk.iterrows()):
                stamp = f"work/muse_sizeoutliers/stamps/{prog}/stamp_{prog}_{tail}_{r.cell}_{float(r.ra):.4f}_{float(r.dec):.4f}.png"
                try:
                    im = Image.open(stamp); ax.imshow(im)
                except Exception:
                    ax.text(0.5, 0.5, "MISSING STAMP", ha="center")
                ax.set_xticks([]); ax.set_yticks([])
                ax.set_title("%s\n%s%.4f %+.4f r50cat=%.2f g=%.2f e=%.2f nn=%.1f" % (
                    r.grp, prog, float(r.ra), float(r.dec), float(r.r50_cat),
                    float(r.growth) if np.isfinite(r.growth) else -1, float(r.extent) if np.isfinite(r.extent) else -1,
                    float(r.neighbour_min_arcsec) if np.isfinite(r.neighbour_min_arcsec) else -1), fontsize=9)
            for ax in axes[len(chunk):]: ax.axis("off")
            fig.tight_layout(); out = f"work/muse_sizeoutliers/results/sheets/sheet_{prog}_{tail}_p{pg+1}.png"
            fig.savefig(out, dpi=80); plt.close(fig); print(out, len(chunk), flush=True)
print("done")
