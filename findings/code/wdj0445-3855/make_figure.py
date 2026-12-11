"""Figure fade.png: Gaia DR4 G, DECam g, r, i, z, Y (top) and ASAS-SN g (bottom) offsets of WD J0445-3855 against time, one shared time axis.
Reads only the CSV files in this folder.

Usage:  uv run --with numpy --with pandas --with matplotlib python make_figure.py [OUT_DIR]
Dependencies: numpy, pandas, matplotlib. Writes OUT_DIR/fade.png (default ../../assets/wdj0445-3855/ relative to this file).
Every instrument is plotted as an offset (mag, fainter downwards) from ITS OWN level before 2017.5:
  Gaia DR4 G: one point per visit (mean of the transit magnitudes of visits at most 1 day apart), minus the mean of the visits before
  2017.5; error bars are the formal errors of the visit means (the scatter between normal visits, 0.010 mag, is larger).
  DECam: one point per exposure, the median over the six aperture / colour-term configurations of the offset from the mean of the
  same band's exposures before 2017.5; error bars = s of quoted_numbers.py (the larger of the target's baseline scatter and the
  comparison-star scatter in that band; the configuration spread is not included). Points of the five bands are shifted in time by
  at most 0.03 yr so that exposures of one night do not overlap; the data are not changed.
Bottom panel: ASAS-SN g, from asassn_seasons.csv: season means (seasons split at x.42) against ITS OWN season 2018-19 (which is therefore 0 by
  construction), all cameras combined (four in 2017-18, six later; filled marker with error bar at the middle of the season), the single cameras as small faint markers, and
  a grey band for the range of the 12 comparison stars each treated as the target (same statistic). The partial season 2026-27 is not drawn.
  ASAS-SN is not put on the Gaia scale.
The zero points of the instruments are independent, so offsets of different instruments are not on one common zero point.
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from visit_metrics import visits

_here = os.path.dirname(os.path.abspath(__file__))
os.chdir(_here)
BASE_END = 2017.5
REFOCUS = 2017.0 + (31 + 28 + 31 + 30 + 31 + 30 + 10.5) / 365.0      # 2017-07-11
COL = {"Gaia": "#222222", "g": "#009E73", "r": "#D55E00", "i": "#CC79A7", "z": "#0072B2", "Y": "#E69F00"}
MARK = {"g": "D", "r": "s", "i": "^", "z": "v", "Y": "P"}
SHIFT = {"g": -0.03, "r": -0.015, "i": 0.0, "z": 0.015, "Y": 0.03}
CONFIGS = [f"off_{c}_{a}" for c in ("grey", "colour") for a in ("1.2", "1.6", "2.2")]


def main(outdir=None):
    outdir = outdir or os.path.normpath(os.path.join(_here, "..", "..", "assets", "wdj0445-3855"))
    os.makedirs(outdir, exist_ok=True)
    g = pd.read_csv("gaia_dr4_epoch.csv")
    g["g_ok"] = g.g_ok.astype(bool)
    v = visits(g)
    v["off"] = v.m - v[v.yr < BASE_END].m.mean()
    T = pd.read_csv("decam_target_offsets.csv")
    C = pd.read_csv("decam_checkstars.csv")
    T["off"] = T[CONFIGS].median(axis=1)
    cg = C[(C.colour_term == 0) & C.G.between(15.8, 17.9)]
    sig = {}
    for b in "grizY":
        t = T[(T.band == b) & (T.window == "before")]
        bsd = float(np.median([t[c].dropna().std() for c in CONFIGS]))
        sig[b] = max(bsd, float(cg[cg.band == b].offset.std()))

    A = pd.read_csv("asassn_seasons.csv")
    A = A[(A.band == "g") & A.window.str.match(r"season 20(1[7-9]|2[0-5])-")]
    A["y0"] = A.window.str.slice(7, 11).astype(int) + 0.42
    plt.rcParams.update({"font.size": 10.5, "axes.facecolor": "#fbfbf8", "figure.facecolor": "white", "axes.edgecolor": "#888888",
                         "axes.grid": True, "grid.color": "#e4e4de", "grid.linewidth": 0.6})
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9.0, 8.0), sharex=True, gridspec_kw={"height_ratios": [1.0, 0.85], "hspace": 0.08})
    ax.axhline(0, color="#666666", lw=0.8, zorder=1)
    ax.errorbar(v.yr, v.off, v.em, fmt="o", ms=4.2, color=COL["Gaia"], ecolor=COL["Gaia"], elinewidth=0.9, capsize=0, zorder=3,
                label="Gaia DR4, G band (mean of each visit)")
    lab = {"g": "DECam g", "r": "DECam r", "i": "DECam i", "z": "DECam z", "Y": "DECam Y (one image after the fade)"}
    for b in "grizY":
        x = T[T.band == b]
        ax.errorbar(x.decimal_year + SHIFT[b], x.off, sig[b], fmt=MARK[b], ms=7.5, mfc=COL[b], mec="white", mew=0.7, color=COL[b],
                    ecolor=COL[b], elinewidth=1.0, capsize=0, alpha=0.95, zorder=4, label=lab[b])
    ax.set_ylim(0.185, -0.085)
    ax.set_ylabel("Change in brightness (mag)\nfainter is downwards")
    ax.text(0.995, 0.97, "Zero = each instrument's own level before mid-2017.\nError bars: Gaia formal errors; DECam the larger of the star's own\nscatter before the fade and that of comparison stars.\nDECam points of one night are shifted slightly in time.",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color="#444444")
    ax.legend(loc="lower right", fontsize=9, ncol=1, frameon=True, framealpha=0.95, edgecolor="#cccccc", handletextpad=0.5, borderpad=0.7)
    # bottom: ASAS-SN g season means against their own 2018-19 season
    ax2.axhline(0, color="#666666", lw=0.8, zorder=1)
    cmb = A[A.camera == "all"].sort_values("y0")
    for r_ in cmb.itertuples():
        ax2.fill_between([r_.y0, r_.y0 + 1.0], r_.comp_min, r_.comp_max, color="#cfcfcf", alpha=0.75, lw=0, zorder=1,
                         label="comparison stars (range)" if r_.y0 < 2017.5 else None)
    cams = ["bi", "bj", "bm", "bn", "bE", "bF"]
    for k, c in enumerate(cams):
        x = A[A.camera == c]
        ax2.plot(x.y0 + 0.5 + (k - 2.5) * 0.04, x.dm, ls="none", marker="o", ms=3.2, color="#7fbf9f", alpha=0.8, mew=0, zorder=2,
                 label="single cameras" if k == 0 else None)
    ref = cmb[cmb.window == "season 2018-19"]
    oth = cmb[cmb.window != "season 2018-19"]
    ax2.errorbar(oth.y0 + 0.5, oth.dm, oth.err, fmt="o", ms=6.5, color=COL["g"], mec="white", mew=0.7, ecolor=COL["g"], elinewidth=1.3, capsize=0, zorder=4,
                 label="all cameras combined")
    ax2.plot(ref.y0 + 0.5, ref.dm, "o", ms=6.5, mfc="white", mec=COL["g"], mew=1.3, zorder=4, label="reference season (zero by construction)")
    ax2.text(0.012, 0.04, "ASAS-SN g, against its own 2018-19 season", transform=ax2.transAxes, ha="left", va="bottom", fontsize=10.5, fontweight="bold", color="#333333")
    ax2.text(0.995, 0.04, "Seasons split at year + 0.42 (early June, in the yearly gap).", transform=ax2.transAxes, ha="right", va="bottom", fontsize=8.5, color="#444444")
    ax2.set_ylim(0.05, -0.17)
    ax2.set_ylabel("Change in brightness (mag)\nfainter is downwards")
    ax2.set_xlabel("Year")
    ax2.legend(loc="upper right", fontsize=8.5, ncol=2, frameon=True, framealpha=0.95, edgecolor="#cccccc", handletextpad=0.4, borderpad=0.5, columnspacing=1.0)
    for a_ in (ax, ax2):
        a_.axvline(REFOCUS, color="#aaaaaa", lw=1.4, ls="--", zorder=1)
        a_.axvline(2020.0, color="#cccccc", lw=1.0, ls=":", zorder=1)
        for sp in ("top", "right"):
            a_.spines[sp].set_visible(False)
    ax.set_xlim(2013.8, 2027.0)
    ax.text(REFOCUS - 0.06, -0.075, "Gaia refocus\n2017-07-11", ha="right", va="top", fontsize=9, color="#555555")
    ax.text(2020.0 - 0.05, -0.075, "end of Gaia\nDR4 data", ha="right", va="top", fontsize=9, color="#777777")
    fig.subplots_adjust(left=0.135, right=0.985, top=0.985, bottom=0.075)
    path = os.path.join(outdir, "fade.png")
    fig.savefig(path, dpi=100)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main(*sys.argv[1:2])
