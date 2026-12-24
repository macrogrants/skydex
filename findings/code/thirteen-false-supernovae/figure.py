"""Draws the figure of SN 1953L and SN 2019gwl.
Run: python3 figure.py [output folder]. Needs Python 3 with numpy, pandas and matplotlib; reads the tables beside this file.
Data: Digitized Sky Survey (STScI), ZTF public alerts (ALeRCE), Gaia DR4 positions, motions and epoch photometry (ESA)."""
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
year = lambda m: 2000 + (np.asarray(m, float) - 51544.5) / 365.25


def star_and_core():
    # SN 1953L: plate cut-outs in steps of 1 arcsecond around the reported place (north up, east left), star moved with its Gaia DR4 motion
    ra0, de0 = 78.943833, 71.461556                                     # place printed in IAU Circular 6510
    star = lambda y: (((78.9495433 + 97.59 * (y - 2017.5) / 3.6e6 / np.cos(np.radians(71.4587))) - ra0) * np.cos(np.radians(de0)) * 3600, ((71.4587372 - 152.58 * (y - 2017.5) / 3.6e6) - de0) * 3600)
    STAR, PLACE, CORE = "#C2410C", "#1D4ED8", "#334155"
    fig = plt.figure(figsize=(7.4, 6.6)); gs = fig.add_gridspec(3, 2, height_ratios=[2.15, 1, 1], hspace=.50, wspace=.06, left=.095, right=.985, top=.955, bottom=.08)
    for k, (f, y, t) in enumerate((("sn1953l_plate_1953.csv", 1953.785, "SN 1953L on a plate of 14 October 1953"), ("sn1953l_plate_1994.csv", 1994.83, "The same place on 31 October 1994"))):
        x = fig.add_subplot(gs[0, k]); im = pd.read_csv(D / f, index_col=0).values.astype(float); lo, hi = np.percentile(im, 2), np.percentile(im, 99.85)
        x.imshow(np.clip((im - lo) / (hi - lo), 0, 1) ** .6, origin="lower", cmap="gray_r", extent=(45.5, -45.5, -31.5, 31.5), vmin=0, vmax=1.05, interpolation="bilinear")
        x.set_xlim(44, -44); x.set_ylim(-30, 30); x.set_xticks([]); x.set_yticks([]); [s.set_visible(True) for s in x.spines.values()]; e, n = star(y)
        for a, b in (((6, 2.8), (0, 0)), ((-2.8, -6), (0, 0)), ((0, 0), (6, 2.8)), ((0, 0), (-2.8, -6))): x.plot(a, b, color=PLACE, lw=1.5, solid_capstyle="butt")
        x.add_patch(plt.Circle((e, n), 4.6, fill=False, ec=STAR, lw=1.5)); x.set_title(t, fontsize=10)
        note = lambda s, xy, at, c, va="center": x.annotate(s, xy=xy, xytext=at, color=c, ha="center", va=va, fontsize=9, arrowprops=dict(arrowstyle="-", color=c, lw=.9))
        if k == 0:
            note("the star", (e + 3.3, n + 3.3), (25, 17), STAR); note("place in\nthe report", (-6.4, .4), (-29, 11), PLACE); note("core of the galaxy\nUGC 3267", (6.3, -10.3), (26, -19), "k", "top")
            x.plot((-29, -39), (-26.5, -26.5), color="k", lw=1.6); x.text(-34, -25.2, "10 arcsec", ha="center", va="bottom", fontsize=8)
        else:
            note("the star, now\nin front of the core", (e + 3.4, n - 3.2), (26, -19), STAR, "top"); note("nothing here\nany more", (-5.8, 2), (-28, 13), PLACE); x.text(-42.5, -28.6, "north up, east left", ha="right", va="bottom", fontsize=8)
        print("SN 1953L star minus reported place in", y, "east %.2f north %.2f arcsec" % (e, n))
    # SN 2019gwl: Gaia passages (all light of the core) and ZTF nights (light above the reference image)
    a = fig.add_subplot(gs[1, :]); b = fig.add_subplot(gs[2, :], sharex=a)
    for x, f, t, top in ((a, "sn2019gwl_core_gaia.csv", "Core of the galaxy IC 1337: all its light, Gaia", 520), (b, "sn2019gwl_core_ztf.csv", "The same core: light above the reference image, ZTF red filter", 560)):
        q = rd(f); m = q.mjd.between(58604, 58818)                      # May to November 2019
        x.plot(year(q.mjd[~m]), q.microjansky[~m], "o", ms=3.6, color=CORE, mew=0); x.plot(year(q.mjd[m]), q.microjansky[m], "D", ms=4.8, color=STAR, mew=0)
        x.axvline(2019 + 151.5 / 365, color=STAR, lw=1, ls=(0, (4, 3)), zorder=0); x.set_xlim(2014.3, 2026.7); x.set_ylim(0, top); x.set_ylabel("microjansky"); x.set_title(t, fontsize=10)
        print("SN 2019gwl", f, "highest in the event", q.microjansky[m].max(), "highest at other times", q.microjansky[~m].max())
    a.tick_params(labelbottom=False); b.set_xticks(range(2015, 2027)); b.set_xlabel("year"); a.text(2019.55, 455, "1 June 2019: reported as SN 2019gwl", color=STAR, fontsize=9, va="center")
    fig.savefig(OUT / "a-star-and-a-core-listed-as-supernovae.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); star_and_core()
