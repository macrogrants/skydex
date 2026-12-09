"""Plot the Ca II H and K region from ca_region.csv. Usage: python3 plot.py ca_region.csv OUT.png
(needs numpy and matplotlib). Points are single pixels; the shaded band is the 1-sigma pipeline error."""
import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

rows = list(csv.DictReader(open(sys.argv[1])))
EPOCHS = [("59897", "November 2022 (MJD 59897, SDSS DR19)", "#1f6f8b"), ("60615", "November 2024 (MJD 60615, SDSS DR20)", "#b4541a")]
fig, axes = plt.subplots(2, 1, figsize=(8, 5.2), sharex=True, sharey=True)
for ax, (mjd, label, colour) in zip(axes, EPOCHS):
    r = np.array([(float(x["vacuum_wavelength_A"]), float(x["flux_over_continuum"]), float(x["error"])) for x in rows if x["mjd"] == mjd])
    ax.fill_between(r[:, 0], r[:, 1] - r[:, 2], r[:, 1] + r[:, 2], step="mid", color=colour, alpha=0.18, linewidth=0)
    ax.step(r[:, 0], r[:, 1], where="mid", color=colour, linewidth=1.4)
    ax.axhline(1.0, color="#555555", linewidth=0.8, linestyle=":")
    for wl, name in ((3934.78, "Ca II K"), (3969.59, "Ca II H")):
        ax.axvline(wl, color="#555555", linewidth=0.8, linestyle="--")
        ax.text(wl, 1.78, name, ha="center", va="top", fontsize=9, color="#222222",
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.text(0.012, 0.06, label, transform=ax.transAxes, fontsize=9.5, color=colour, weight="bold")
    ax.set_ylim(-0.25, 1.85)
    ax.set_xlim(3880, 4020)
    ax.set_ylabel("Flux / continuum")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[1].set_xlabel("Vacuum wavelength (Å)")
fig.suptitle("Gaia DR4 2212797391765189760: Ca II H and K in two public SDSS-V spectra", fontsize=11, x=0.02, ha="left")
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=140, facecolor="white")
