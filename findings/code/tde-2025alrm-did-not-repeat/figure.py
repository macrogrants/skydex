"""Draws the figure of the two flares in the galaxy of TDE 2025alrm.
Run: python3 figure.py [output folder]. Needs Python 3 with numpy, pandas and matplotlib; reads the tables beside this file.
Data: ZTF images (IRSA); the zero point of the places is the Gaia position of the centre of the galaxy."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else D
plt.rcParams.update({"font.size": 11, "axes.labelsize": 11, "axes.titlesize": 11, "axes.titlelocation": "left", "legend.fontsize": 9, "legend.frameon": False,
                     "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6, "savefig.bbox": "tight"})
G, R, I, BLUE, ORANGE = "#1B7F6B", "#B4472E", "#7A5AA8", "#3B5BA5", "#D9902F"
rd = lambda f: pd.read_csv(D / f)


def two_flares():
    # TDE 2025alrm: places measured on ZTF difference images, zero point = Gaia position of the centre of the galaxy; weekly light of the flare of 2020 above the normal level of the galaxy
    P, L = rd("tde2025alrm_places.csv"), rd("tde2025alrm_light_2020.csv"); q = P[P.signal_to_noise > 4]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.8), gridspec_kw=dict(width_ratios=[1, 1.2])); fig.subplots_adjust(left=.09, right=.985, top=.91, bottom=.14, wspace=.28)
    for ev, c, mk in (("January 2020", ORANGE, "o"), ("winter 2025-26", BLUE, "D")):
        g = q[q.event == ev]; a.errorbar(g.arcsec_east, g.arcsec_north, g.error_north, g.error_east, fmt=mk, color=c, ms=3.5, elinewidth=.7, alpha=.4, zorder=3); m, e = [], []
        for v, k in (("arcsec_east", "error_east"), ("arcsec_north", "error_north")):
            w = 1 / g[k] ** 2; m.append((g[v] * w).sum() / w.sum()); e.append(max(w.sum() ** -.5, (((g[v] - m[-1]) ** 2 * w).sum() / (len(g) - 1) / w.sum()) ** .5))
        a.errorbar(*m, xerr=e[0], yerr=e[1], fmt=mk, color=c, ms=10, mec="k", mew=1, ecolor="k", elinewidth=1.6, zorder=6)
        print("TDE 2025alrm", ev, len(g), "images, east %.2f +- %.2f, north %.2f +- %.2f, distance from the centre %.2f arcsec" % (m[0], e[0], m[1], e[1], np.hypot(*m)))
    a.plot(0, 0, "x", color="k", ms=11, mew=2, zorder=7); a.set_xlim(.95, -.95); a.set_ylim(-.8, 1.1); a.set_aspect("equal"); a.set_xlabel("arcseconds east"); a.set_ylabel("arcseconds north"); a.set_xticks([.5, 0, -.5]); a.set_yticks([-.5, 0, .5, 1])
    a.text(0, .86, "flare of January 2020", color="#8A5510", ha="center", fontsize=9); a.text(.9, -.72, "star torn apart,\nwinter 2025-26", color=BLUE, ha="left", va="bottom", fontsize=9)
    a.annotate("centre of\nthe galaxy", (-.03, -.05), xytext=(-.58, -.5), ha="center", va="top", fontsize=9, arrowprops=dict(arrowstyle="-", lw=.7, shrinkB=4)); a.set_title("Two flares, two places")
    b.axhline(0, color="#8A8A8A", lw=.8, zorder=0)
    for band, c, mk in (("green", G, "o"), ("red", R, "s")):
        g = L[L.band == band].sort_values("days_from_5_January_2020"); t, y = g.days_from_5_January_2020.values, g.microjansky.values
        b.errorbar(t, y, g.error, fmt=mk, color=c, ms=5.5, mec="k", mew=.4, elinewidth=.9, label=f"ZTF, {band} light")
        for i in range(len(t) - 1):
            if t[i + 1] - t[i] < 10: b.plot(t[i:i + 2], y[i:i + 2], color=c, lw=1, zorder=1)
    b.set_xlim(-43, 64); b.set_ylim(-8, 46); b.set_xlabel("days from 5 January 2020"); b.set_ylabel("extra light (microjansky)"); b.legend(loc="upper right", borderaxespad=.1); b.set_title("The flare of 2020 reddened quickly")
    fig.savefig(OUT / "one-galaxy-two-flares.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); two_flares()
