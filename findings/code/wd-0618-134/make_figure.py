"""Figure brightening.png for WD 0618+134.  Reads only asassn_nightly.csv and ztf_nightly.csv in this folder.

Usage:  uv run --with numpy --with pandas --with matplotlib python make_figure.py [OUT_DIR]
Writes OUT_DIR/brightening.png (default ../../assets/wd-0618-134/).  Magnitudes, fainter is DOWNWARDS.

Every series is an offset in magnitudes from its own usual level: ZTF g and r from the median of the nightly (star minus comparison ensemble) values
2018.0-2022.48; each ASAS-SN g camera from the median of its nightly means 2018.0-2022.0 (five cameras bC, bG, bk, bo, bs, then combined).
Top panel: ZTF 30-day means (at least 3 nights), ASAS-SN 60-day means of all camera-nights (at least 4), standard errors.
Bottom panel: ZTF nightly points, ASAS-SN 15-day means (at least 2 camera-nights).  Grey bands: stretches of more than 45 days with no night from either survey (the star is behind the Sun).
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
CG, CR, CA = "#0072B2", "#D55E00", "#222222"
EV = (2022.48, 2023.48)


def binned(df, col, width, minn, t0):
    k = np.floor((df.year - t0) * 365.25 / width).astype(int)
    g = df.groupby(k)
    B = pd.DataFrame({"year": g.year.mean(), "m": g[col].mean(), "se": g[col].std(ddof=1) / np.sqrt(g.size()), "n": g.size()})
    return B[B.n >= minn]


def load():
    a = pd.read_csv("asassn_nightly.csv", dtype={"camera": str, "band": str})
    a = a[a.band == "g"].copy()
    a["dm"] = a.mag - a.camera.map(a[(a.year >= 2018.0) & (a.year < 2022.0)].groupby("camera").mag.median())
    z = pd.read_csv("ztf_nightly.csv")
    z["dm"] = z.dmag - z.band.map(z[(z.year >= 2018.0) & (z.year < 2022.48)].groupby("band").dmag.median())
    return a, z


def gaps(a, z, lo, hi, minlen=45):
    t = np.sort(np.unique(np.concatenate([a.year.values, z.year.values])))
    t = np.concatenate([[lo], t[(t > lo) & (t < hi)], [hi]])
    d = np.diff(t) * 365.25
    return [(t[i], t[i + 1]) for i in np.where(d > minlen)[0]]


def main(outdir=None):
    outdir = outdir or os.path.normpath(os.path.join(HERE, "..", "..", "assets", "wd-0618-134"))
    os.makedirs(outdir, exist_ok=True)
    a, z = load()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.7, 8.0), gridspec_kw={"height_ratios": [1, 1.15], "hspace": 0.42})
    # ---- top: 2018 to 2026
    lo, hi = 2018.1, 2026.95
    ax1.axhline(0, color="#777777", lw=0.8, zorder=1)
    ax1.axvspan(*EV, color="#eadfc4", alpha=0.7, lw=0, zorder=0)
    Ba = binned(a, "dm", 60, 4, 2018.0)
    ax1.errorbar(Ba.year, Ba.m, Ba.se, fmt="s", ms=4.2, color=CA, mfc="white", mew=1.1, elinewidth=0.9, capsize=0, label="ASAS-SN g, 60-day means, five cameras combined", zorder=3)
    for band, col, mk in (("g", CG, "o"), ("r", CR, "o")):
        B = binned(z[z.band == band], "dm", 30, 3, 2018.0)
        ax1.errorbar(B.year, B.m, B.se, fmt=mk, ms=3.8, color=col, elinewidth=0.9, capsize=0, label=f"ZTF {band}, 30-day means", zorder=4)
    ax1.set_xlim(lo, hi)
    ax1.set_ylim(0.06, -0.15)
    ax1.set_ylabel("Offset from usual level (mag)\nfainter is downwards")
    ax1.set_title("2018 to 2026: each series against its own usual level (2018 to 2022)", loc="left", fontsize=10, color="#222222")
    ax1.text(sum(EV) / 2, 0.035, "2022.48 to\n2023.48", ha="center", va="center", fontsize=8, color="#6b5a2e")
    ax1.legend(loc="upper left", fontsize=8, frameon=False, ncol=1, borderaxespad=0.2)
    # ---- bottom: zoom
    z0, z1 = 2022.2, 2024.0
    for g0, g1 in gaps(a, z, z0, z1):
        ax2.axvspan(g0, g1, color="#cfcfcf", alpha=0.55, lw=0, zorder=0)
        if g1 - g0 > 0.2:
            ax2.text((g0 + g1) / 2, 0.98, "no data\n(behind the Sun)", ha="center", va="top", fontsize=8, color="#555555", linespacing=1.0, transform=ax2.get_xaxis_transform())
    ax2.axhline(0, color="#777777", lw=0.8, zorder=1)
    for band, col in (("g", CG), ("r", CR)):
        x = z[(z.band == band) & (z.year >= z0) & (z.year < z1)]
        ax2.plot(x.year, x.dm, "o", ms=3.4, color=col, alpha=0.85, zorder=3, label=f"ZTF {band}, one point per night")
    xa = a[(a.year >= z0) & (a.year < z1)]
    B = binned(xa, "dm", 15, 2, z0)
    ax2.errorbar(B.year, B.m, B.se, fmt="s", ms=5.0, color=CA, mfc="white", mew=1.2, elinewidth=1.0, capsize=0, zorder=4, label="ASAS-SN g, 15-day means")
    ax2.set_xlim(z0, z1)
    ax2.set_ylim(0.06, -0.15)
    ax2.set_xlabel("Year")
    ax2.set_ylabel("Offset from usual level (mag)\nfainter is downwards")
    ax2.set_title("2022 to 2024 close up", loc="left", fontsize=10, color="#222222")
    ax2.legend(loc="upper center", fontsize=8, frameon=False, ncol=3, bbox_to_anchor=(0.5, -0.17), columnspacing=1.2, handletextpad=0.3)
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=9)
    fig.savefig(os.path.join(outdir, "brightening.png"), dpi=100, bbox_inches="tight", facecolor="white")
    print("wrote", os.path.join(outdir, "brightening.png"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
