import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
# Figures: (1) prism stacked spectra for the 18 (flux and S/N, expected wavelength marked);
# (2) median 2-D prism cutouts for a list of cids given in work/muse_prism/fig_cutouts.txt (one per line, optional lam).
C = pd.read_csv("work/muse_prism/confirmation18.csv")
fig, axes = plt.subplots(6, 3, figsize=(15, 18))
for ax, r in zip(axes.ravel(), C.itertuples()):
    ax.set_title("%s %s" % (r.cid, r.verdict), fontsize=9)
    try:
        z = np.load("work/muse_prism/spec/stack/PRISM_%s.npz" % r.cid, allow_pickle=False)
        lam = z["lam"] / 1000.0; fl = z["flux"] * 1e17; sg = z["sigma"] * 1e17
        m = np.isfinite(fl) & (lam >= 0.75) & (lam <= 1.85)
        ax.plot(lam[m], fl[m], lw=0.8, color="k"); ax.fill_between(lam[m], -sg[m], sg[m], color="gray", alpha=0.3)
        ax.axvline(r.lam_grism / 1000.0, color="r", lw=1)
        if np.isfinite(getattr(r, "lam_peak_prism", np.nan)): ax.axvline(r.lam_peak_prism / 1000.0, color="b", lw=0.8, ls="--")
    except Exception as e:
        ax.text(0.5, 0.5, "no prism stack", ha="center")
    ax.tick_params(labelsize=7); ax.set_xlabel("micron", fontsize=7); ax.set_ylabel("1e-17 erg/s/cm2", fontsize=7)
fig.tight_layout(); fig.savefig("work/muse_prism/fig_prism18.png", dpi=60); plt.close(fig)
print("wrote fig_prism18.png")
lst = "work/muse_prism/fig_cutouts.txt"
if os.path.exists(lst):
    for line in open(lst):
        line = line.strip()
        if not line: continue
        cid, lam0 = line.split()[:2]; lam0 = float(lam0)
        cuts = []
        for f in sorted(glob.glob("work/muse_prism/spec/ext/PRISM/%s__*.npz" % cid)):
            z = np.load(f, allow_pickle=False)
            if "cut" not in z.files: continue
            lam = z["lam"]; sel = np.abs(lam - lam0) <= 90
            if sel.sum() < 10: continue
            cuts.append((lam[sel], z["cut"][sel]))
        if not cuts: continue
        # median over exposures on the first cut's row grid restricted to common length
        n = min(c[0].shape[0] for c in cuts)
        med = np.nanmedian(np.array([c[1][:n] for c in cuts]), axis=0)
        fig, ax = plt.subplots(figsize=(5, 6))
        v = np.nanpercentile(med, 99.5)
        ax.imshow(med, origin="lower", aspect="auto", cmap="gray", vmin=-0.05 * v, vmax=v,
                  extent=(-20, 20, cuts[0][0][0], cuts[0][0][n - 1]))
        ax.axvline(0, color="r", lw=0.8); ax.axhline(lam0, color="b", lw=0.8); ax.set_title("%s prism cut (median %d exp)" % (cid, len(cuts)), fontsize=10)
        ax.set_xlabel("cross-dispersion px"); ax.set_ylabel("nm")
        fig.tight_layout(); fig.savefig("work/muse_prism/fig_cut_%s.png" % cid, dpi=70); plt.close(fig)
        print("wrote fig_cut_%s.png" % cid)
