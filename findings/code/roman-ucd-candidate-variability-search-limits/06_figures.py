"""Figures for muse_ucdvar limits draft. Small PNGs (<150KB each)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; OUT = f"{ROOT}/work/muse_ucdvar/results"
SKY = f"{ROOT}/skydex/muse_ucdvar/roman-ucd-candidate-variability-search-limits"
os.makedirs(SKY, exist_ok=True)
lc = pd.read_parquet(f"{OUT}/lightcurves.parquet")

# Fig1: B1 passers light curves
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2))
for ax, tid, filts in [(axes[0], "ucd_RUC J151649.6-033615.7", ["f129", "f158"]),
                       (axes[1], "ucd_RUC J222636.4-082550.3", ["f158"])]:
    for filt in filts:
        g = lc[(lc.target_id == tid) & (lc.filt == filt)].sort_values("mjd")
        t0 = g.mjd.min()
        ax.errorbar((g.mjd-t0)*24*60, g.flux, yerr=g.err, fmt="o-", ms=4, label=filt)
    ax.set_xlabel("minutes from first exposure")
    ax.set_ylabel("L4 psf_flux (nJy)")
    ax.set_title(tid.replace("ucd_RUC ", ""), fontsize=9)
    ax.legend(fontsize=8)
axes[0].annotate("_0003 exposures low\nin both filters", xy=(7.5, 2150), fontsize=8)
axes[1].annotate("catalogue dip;\npixel flux normal", xy=(6, 300), fontsize=8)
fig.tight_layout()
fig.savefig(f"{SKY}/b1_passers_lc.png", dpi=130)
plt.close(fig)

# Fig2: Kepler epoch ratios
rat = pd.read_csv(f"{OUT}/kepler_epoch_ratios.csv")
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for tier, lab in [("A4", "Kepler UCD candidates"), ("CTL_KEP_DISC", "Kepler disc-dwarf controls")]:
    v = rat[rat.tier == tier].ratio_ep1_ep0.values
    if len(v): ax.hist(v, bins=np.linspace(0.7, 5.8, 21), alpha=0.55, label=f"{lab} (n={len(v)})")
ax.axvline(1.0, color="k", lw=1)
ax.axvspan(0.85, 1.176, color="grey", alpha=0.15, label="within 15% band")
ax.set_xlabel("epoch1 / epoch0 weighted-mean F146 flux ratio (2026-11-03 / 2026-10-09-10)")
ax.set_ylabel("objects")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(f"{SKY}/kepler_epoch_ratios.png", dpi=130)
plt.close(fig)
print("FIGS done")
for f in ["b1_passers_lc.png", "kepler_epoch_ratios.png"]:
    print(f, os.path.getsize(f"{SKY}/{f}"))
