"""Plot the 49 measurements with trend-frame offsets and mass sensitivity."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator

D = Path(__file__).resolve().parent
rv = pd.read_csv(D / "radial_velocities.csv")
p = json.loads((D / "posterior.json").read_text())
slope = p["slope_msyr"]
ink = "#102d40"
grey = "#425e72"
teal = "#007876"
orange = "#b54e18"
blue = "#3a57a6"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": grey,
        "xtick.color": grey,
        "ytick.color": grey,
        "axes.edgecolor": "#9ab1bb",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)
fig = plt.figure(figsize=(11, 6), dpi=160, facecolor="#f7faf9")
fig.text(0.055, 0.918, "HIP 11000 b", fontsize=22, weight="bold")
fig.text(
    0.946,
    0.928,
    "UNCONFIRMED PLANET CANDIDATE",
    ha="right",
    fontsize=11.3,
    color=teal,
    weight="bold",
)
fig.text(
    0.055,
    0.85,
    "The star’s velocity rises over 23 years without a clear turnover.",
    fontsize=15,
)
ax = fig.add_axes([0.091, 0.235, 0.48, 0.46])
ax.set_facecolor("#f7faf9")
ax.set_axisbelow(True)
ax.grid(axis="y", color="#d9e2e4", lw=0.85)
ax.set(
    xlim=(2000.9, 2025.6),
    ylim=(-96, 100),
    xticks=[2002, 2007, 2012, 2017, 2022],
    xlabel="Year",
    ylabel="Relative velocity (m/s)",
)
ax.yaxis.set_major_locator(MultipleLocator(40))
ax.tick_params(length=0, pad=6)
ax.set_xlabel("Year", labelpad=5)
t = np.array([2001.4, 2025.0])
ax.plot(t, slope * (t - p["zero_epoch_yr"]), color=ink, lw=2.2, zorder=2, label="Trend")
for name, match, marker, color in [
    ("CORALIE", "COR", "o", teal),
    ("HIRES", "HIRES", "s", orange),
    ("HARPS", "HARPS", "^", blue),
]:
    g = rv[rv.inst.str.startswith(match)]
    ax.errorbar(
        g.epoch_yr,
        g.rv_trend_frame_ms,
        np.hypot(g.err_ms, p["rv_jitter_ms"]),
        fmt=marker,
        color=color,
        ms=6.2,
        mew=0.7,
        mec="white",
        elinewidth=1.02,
        ecolor=matplotlib.colors.to_rgba(color, 0.62),
        label=name,
        zorder=3,
    )
ax.legend(
    loc="lower center",
    bbox_to_anchor=(0.5, 1.01),
    ncol=4,
    frameon=False,
    handlelength=1.4,
    handletextpad=0.45,
    columnspacing=1.35,
    fontsize=10,
)
fig.text(0.638, 0.748, "If one companion causes the signal", weight="bold", fontsize=12)
fig.text(
    0.638,
    0.691,
    "Share of orbital fits below 13 Jupiter masses",
    fontsize=10.7,
    color=grey,
)
b = fig.add_axes([0.638, 0.22, 0.303, 0.43])
b.set(xlim=(0, 1), ylim=(-0.45, 2.7))
b.axis("off")
for y, lab, z in [
    (2, "All measurements", p["pooled_7_8"]),
    (1, "Without Hipparcos–Gaia motion", p["runs"]["11"]),
    (0, "Without 2019 Gaia data", p["runs"]["41"]),
]:
    frac = z["below_13"] / z["n"]
    b.barh(y, 1, height=0.195, color="#dce7e7")
    b.barh(y, frac, height=0.195, color=teal if y == 2 else "#588196")
    b.text(0, y + 0.24, lab, fontsize=10.4, va="bottom")
    b.text(
        1,
        y + 0.24,
        format(frac, ".1%" if y == 2 else ".0%"),
        ha="right",
        weight="bold",
        fontsize=11.5,
        color=ink,
    )
fig.text(
    0.638,
    0.187,
    "These fractions assume an orbit. They cannot",
    fontsize=10.4,
    color=grey,
)
fig.text(0.638, 0.146, "tell us whether a planet exists.", fontsize=10.4, color=grey)
fig.text(
    0.054,
    0.049,
    "49 velocities  /  58 Gaia DR4 transits  /  Hipparcos–Gaia proper motion",
    fontsize=10,
    color=grey,
)
fig.text(0.946, 0.049, "A. Mitra  &  P. M. Cao", fontsize=10, color=grey, ha="right")
fig.savefig(
    D.parents[1] / "assets" / "hip-11000-b" / "discovery_figure.webp",
    format="webp",
    dpi=160,
    pil_kwargs={"quality": 92, "method": 6},
)
