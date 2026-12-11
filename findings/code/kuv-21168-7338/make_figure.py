"""Figure dimming.png: Gaia DR4 G visit means and ZTF r and g of KUV 21168+7338 on one time axis (top panel), and ASAS-SN camera br and bb (bottom panel). Reads only the CSV files and numbers.json in this folder
(run quoted_numbers.py first).

Usage:  uv run --with numpy --with pandas --with matplotlib python make_figure.py [OUT_DIR]
Writes OUT_DIR/dimming.png (default ../../assets/kuv-21168-7338/ relative to this file). Fainter is downwards.

Gaia: one point per visit (mean of the transit G magnitudes, visits 0.5 day or less apart), minus the mean of the visits 2015.55-2017.95.
  Error bars are the star's own visit-to-visit scatter in that baseline (about 5 mmag), not formal errors.
ZTF: nightly means of the star's offset from the comparison-star ensemble, minus the ZTF median (ZTF has no data before 2018.2). Both ZTF
  series are put on Gaia's scale with the straight line fitted to the Gaia visits that have ZTF nights within 15 days (numbers.json, ztf.r and
  ztf.g gaia_vs_ztf; r: slope 1.01, g: slope 0.77). So the ZTF points are Gaia-scale values, not independent zero points. Large points are
  means over 60-day bins (at least 4 nights) with the standard error of the mean.
ASAS-SN (bottom panel, from asassn_nightly_offsets.csv only): nightly means of the star against the sum of the 8 comparison stars, in 60-day bins
  (edges at MJD 58314 + 60k, so no bin straddles the drop; at least 3 nights; mean with the standard error of the nightly means), each camera
  relative to its OWN level up to 2018-07-12 (br: from 2017-10-01; bb: all its nights). Camera br (g) is shown from Oct 2017 to the end of 2021 only
  (from late 2022 it reads the star 0.02-0.05 mag brighter than ZTF g, probably a camera effect); camera bb (V) from 2014 to the end of 2018. Cameras differ by
  0.04-0.08 mag on this blue star, so only changes within a camera mean anything. Grey band: plus and minus the rms, over the 8 comparison stars
  and all bins of that camera, of the comparison star's own binned level relative to its own pre-drop level (each comparison star against the other 7).
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from visit_metrics import visits, tcb_date

_here = os.path.dirname(os.path.abspath(__file__))
os.chdir(_here)
PRE = (2015.55, 2017.95)
AS_DROP = 58312                                     # MJD of 2018-07-13: pre-drop ASAS-SN levels use nights before this
AS_BR_PRE0 = 58027                                  # camera br pre-drop window starts 2017-10-01
AS_END = {"br": 59580, "bb": 58484}                 # MJD 2022-01-01 and 2019-01-01
COL = {"Gaia": "#111111", "r": "#D55E00", "g": "#0072B2", "br": "#0072B2", "bb": "#009E73"}


def yr_of(mjd):
    return 2000.0 + (np.asarray(mjd) - 51544.5) / 365.25


def asassn_panel(ax, y0, y1):
    """Bottom panel: ASAS-SN camera br (g) and bb (V), 60-day bins, each against its own level up to 2018-07-12; fainter downwards."""
    T = pd.read_csv("asassn_nightly_offsets.csv")
    dm = [c for c in T.columns if c.startswith("dm_")]          # target, then 8 comparison stars
    T["yr"] = yr_of(T.mjd)
    ax.axhline(0, color="#666666", lw=0.8, zorder=1)
    ax.axvspan(y0, y1, color="#f0d9a8", alpha=0.7, lw=0, zorder=0)
    spec = {"br": ("ASAS-SN camera br (g), 60-day means", "o", AS_BR_PRE0), "bb": ("ASAS-SN camera bb (V), 60-day means", "s", 0)}
    for cam in ("bb", "br"):
        lab, mk, lo = spec[cam]
        C = T[(T.camera == cam) & (T.mjd >= lo) & (T.mjd < AS_END[cam])].copy()
        ref = C[C.mjd < AS_DROP][dm].mean()
        C[dm] = C[dm] - ref
        C["bin"] = np.floor((C.mjd - (AS_DROP + 2)) / 60).astype(int)
        g = C.groupby("bin")
        B = pd.DataFrame({"yr": g.yr.mean(), "n": g.size(), **{c: g[c].mean() for c in dm}})
        B["se"] = g[dm[0]].std(ddof=1) / np.sqrt(B.n)
        B = B[B.n >= 3]
        rms = float(np.sqrt(np.mean(B[dm[1:]].to_numpy() ** 2)))
        ax.fill_between([B.yr.min() - 0.1, B.yr.max() + 0.1], -rms, rms, color="#999999", alpha=0.20, lw=0, zorder=1)
        ax.errorbar(B.yr, B[dm[0]], B["se"], fmt=mk, ms=4.6, color=COL[cam], mfc=COL[cam] if cam == "br" else "white", mew=1.1, ecolor=COL[cam],
                    elinewidth=0.9, capsize=0, zorder=4, label=lab)
    ax.plot([], [], "s", ms=7, color="#999999", alpha=0.35, label="grey: scatter (rms) of the 8 comparison stars, each camera")
    ax.set_ylim(0.095, -0.05)
    ax.set_xlabel("Year")
    ax.set_ylabel("Change (mag); fainter is downwards")
    ax.set_title("ASAS-SN, each camera against its own level before the drop", loc="left", fontsize=10, color="#222222", pad=4)
    ax.text(0.995, 0.03, "camera br shown to end of 2021 only (later it departs from ZTF g)", transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color="#444444")


def main(outdir=None):
    outdir = outdir or os.path.normpath(os.path.join(_here, "..", "..", "assets", "kuv-21168-7338"))
    os.makedirs(outdir, exist_ok=True)
    N = json.load(open("numbers.json"))
    d = pd.read_csv("gaia_dr4_epoch.csv")
    t = d[d.g_ok == 1]
    v = visits(t)
    pre = v[(v.yr >= PRE[0]) & (v.yr < PRE[1])]
    v["off"] = v.m - pre.m.mean()
    sd = float(pre.m.std(ddof=1))
    E = pd.read_csv("ztf_target_exposures.csv")
    from quoted_numbers import amfit
    plt.rcParams.update({"font.size": 11, "axes.facecolor": "#fbfbf8", "figure.facecolor": "white", "axes.edgecolor": "#888888",
                         "axes.grid": True, "grid.color": "#e4e4de", "grid.linewidth": 0.6})
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.6, 9.6), sharex=True, gridspec_kw={"height_ratios": [3.2, 1.9], "hspace": 0.16})
    ax.axhline(0, color="#666666", lw=0.8, zorder=1)
    lo, hi = N["gaia_dr4"]["visits_around_drop"]["last_before"], N["gaia_dr4"]["visits_around_drop"]["first_after"]
    y0 = 2018 + (pd.Timestamp(lo) - pd.Timestamp("2018-01-01")).days / 365.25
    y1 = 2018 + (pd.Timestamp(hi) - pd.Timestamp("2018-01-01")).days / 365.25
    ax.axvspan(y0, y1, color="#f0d9a8", alpha=0.7, lw=0, zorder=0)
    ax.axvline(2020.0, color="#888888", lw=1.1, ls=":", zorder=1)
    for band, name in (("g", "ZTF g (fit to Gaia: slope 0.77)"), ("r", "ZTF r (fit to Gaia: slope 1.01)")):
        e = E[E.band == band].reset_index(drop=True)
        k, _ = amfit(e)
        e["v"] = e.dT - k * (e.X - 1.5)
        n = e.groupby("night").agg(v=("v", "mean"), mjd=("mjd", "mean"))
        n["yr"] = yr_of(n.mjd)
        z = 1e3 * (n.v - n.v.median())
        p = N["ztf"][band]["gaia_vs_ztf"]
        n["off"] = 1e-3 * (p["value"] * z + p["offset_mmag"])
        if band == "r":
            ax.plot(n.yr, n.off, ".", ms=2.6, color=COL[band], alpha=0.30, zorder=2, mew=0)
        b = np.floor((n.yr - 2018.0) / (60 / 365.25)).astype(int)
        g = n.groupby(b)
        B = pd.DataFrame({"yr": g.yr.mean(), "off": g.off.mean(), "sem": g.off.std(ddof=1) / np.sqrt(g.size()), "n": g.size()})
        B = B[B.n >= 4]
        ax.errorbar(B.yr, B.off, B["sem"], fmt="o" if band == "r" else "s", ms=5.2 if band == "r" else 4.6, color=COL[band], mfc=COL[band] if band == "r" else "white",
                    mew=1.2, ecolor=COL[band], elinewidth=0.9, capsize=0, zorder=4 if band == "r" else 3, label=name + ", 60-day means")
    ax.plot([], [], ".", ms=4, color=COL["r"], alpha=0.5, label="ZTF r, single nights")
    ax.errorbar(v.yr, v.off, sd, fmt="D", ms=5.4, color=COL["Gaia"], ecolor=COL["Gaia"], elinewidth=0.9, capsize=0, zorder=6, mec="white", mew=0.6,
                label="Gaia DR4 G, one point per visit")
    ax.set_xlim(2014.4, 2026.2)
    ax.set_ylim(0.075, -0.052)
    ax.set_ylabel("Brightness change (mag); fainter is downwards")
    ax.text((y0 + y1) / 2, -0.047, "dimming set in\nbetween these\nGaia visits", ha="center", va="top", fontsize=9, color="#6b5a2a")
    ax.text(2020.0 + 0.1, -0.047, "end of\nGaia DR4\ndata", ha="left", va="top", fontsize=9, color="#555555")
    ax.text(0.995, 0.012, "Zero = Gaia level 2015.55-2017.95. ZTF is put on Gaia's scale by a fit\nto the overlap (see caption). Gaia bars: the star's own scatter.",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color="#444444")
    asassn_panel(ax2, y0, y1)
    for a in (ax, ax2):
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    ax.tick_params(labelbottom=False)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    fig.legend(h1 + h2, l1 + l2, loc="lower center", ncol=1, fontsize=9, frameon=False, bbox_to_anchor=(0.5, 0.0), handletextpad=0.5)
    fig.subplots_adjust(left=0.13, right=0.98, top=0.985, bottom=0.235)
    path = os.path.join(outdir, "dimming.png")
    fig.savefig(path, dpi=110)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main(*sys.argv[1:2])
