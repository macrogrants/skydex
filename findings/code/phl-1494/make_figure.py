"""Figure fade.png: brightness of PHL 1494 (WD J0315-1645) against time in Gaia DR4, ZTF, DECam (NOIRLab Source Catalog), SkyMapper and ASAS-SN.
Reads only the CSV files in this folder.

Usage:  uv run --with numpy --with pandas --with matplotlib python make_figure.py [OUT_DIR]
Dependencies: numpy, pandas, matplotlib. Writes OUT_DIR/fade.png (default ../../assets/phl-1494/ relative to this file).
Every instrument is plotted as an offset (mag, fainter downwards) from ITS OWN reference level, so zero points differ:
  Gaia DR4 G: one point per visit (median of the visit's transits) minus the median of the 13 visits of 2016.5-2018.2; bars = visit-to-visit
    scatter of those reference visits (0.007 mag), the same for every point.
  ZTF g and r: nightly differences against the comparison-star ensemble, averaged in 45-day bins (bins with fewer than 3 nights are not drawn), minus the median of the 2021-2024 seasons;
    bars = standard error of the bin.
  DECam (NOIRLab Source Catalog DR2): the star in one exposure minus its mean over the earlier exposures, after a zero point from the other stars of
    the exposure; bars on the three 2018 points = robust scatter of the other stars in that exposure. Earlier exposures are small markers.
  SkyMapper g: the star in one image minus its mean over the images before 2016.5, after a per-image zero point from comparison stars; bars = catalogue errors.
    Only the images before 2016.5 and those of 2018.5-2019.2 (the ones the comparison uses) are drawn.
  ZTF image photometry (open circles, g and r): target minus check stars, season mean (seeing <= 2.4 arcsec) minus the 2024 season mean, for 2025-10-23 to 2026-02-04
    and 2026-08-29 to 2026-10-07; bars = standard errors. Against 2024, which is 0.014 (g) and 0.007 (r) brighter than the 2021-24 median.
  ASAS-SN g (Sky Patrol V3, violet pentagons): the window offsets of asassn_window_offsets.csv (camera "all", against 2023-07-01 to 2025-03-31), one point per window at the
    mid-date of the window: the 2018-19 window, the seasons 2019-20 to 2022-23, the two halves of the reference, and the two windows after 2025-08-13;
    bars = standard deviation of the 12 comparison stars' offsets in that window (the error quoted in the entry).
  DECam image-level point of 2025-11-02: hollow, bar = the 0.02-0.04 mag systematic floor of that pipeline (one exposure, about 2 sigma).
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import analysis as A
import quoted_numbers as QN

# ASAS-SN windows as (start, end) dates: the label in asassn_window_offsets.csv -> dates (decimal-year ends of seasons are 0.37 = mid-May)
ASASSN_DATES = {"2018-07-05..2019-05-15": ("2018-07-05", "2019-05-15"), "2019-20 season": ("2019-05-15", "2020-05-15"), "2020-21 season": ("2020-05-15", "2021-05-15"),
                "2021-22 season": ("2021-05-15", "2022-05-15"), "2022-23 season": ("2022-05-15", "2023-05-15"),
                "2023-07-01..2024-05-15 (REF part 1)": ("2023-07-01", "2024-05-15"), "2024-05-16..2025-03-31 (REF part 2)": ("2024-05-16", "2025-03-31"),
                "2025-08-13..2026-03-31 (TEST-A)": ("2025-08-13", "2026-03-31"), "2026-07-01..2026-11-18 (TEST-B)": ("2026-07-01", "2026-11-18")}
COL = {"Gaia": "#222222", "g": "#009E73", "r": "#D55E00", "i": "#CC79A7", "z": "#0072B2", "sm": "#777777", "asassn": "#7b3294"}


def ztf_bins(night, width=45.0):
    n = night.copy()
    base = n[n.season.isin(A.ZTF_BASE)]["diff"].median()
    n["off"] = n["diff"] - base
    n["bin"] = np.floor((n.mjd - n.mjd.min()) / width).astype(int)
    g = n.groupby("bin")
    out = pd.DataFrame({"y": A.year_mjd(g.mjd.mean()), "off": g.off.mean(), "n": g.size(),
                        "se": g.off.apply(lambda x: x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 2 else np.nan)})
    return out[out.n >= 3]


def main(outdir=None):
    outdir = outdir or os.path.normpath(os.path.join(A.HERE, "..", "..", "assets", "phl-1494"))
    os.makedirs(outdir, exist_ok=True)
    d = A.csv("gaia_dr4_epoch.csv")
    v = A.gaia_visits(d)
    ref = A.window(v, A.REF)
    v["off"] = v.m - np.median(ref)
    gerr = float(ref.std(ddof=1))
    z = A.csv("ztf_target_epochs.csv")
    N = A.csv("decam_nsc_2018_exposures.csv")
    S = A.csv("skymapper_epochs.csv")
    D = A.csv("decam_image_level_target.csv")
    end_gaia = A.yr_tcb(d.time_tcb_d.max())

    plt.rcParams.update({"font.size": 11, "axes.facecolor": "#fbfbf8", "figure.facecolor": "white", "axes.edgecolor": "#888888",
                         "axes.grid": True, "grid.color": "#e4e4de", "grid.linewidth": 0.6})
    fig, ax = plt.subplots(figsize=(7.4, 7.2))
    ax.axhline(0, color="#666666", lw=0.8, zorder=1)
    ax.axvline(end_gaia, color="#aaaaaa", lw=1.3, ls=":", zorder=1)
    ax.axvspan(2025.5, 2026.8, color="#f1e4d8", alpha=0.7, zorder=0)
    # ZTF
    for b, lab in (("g", "ZTF g"), ("r", "ZTF r")):
        n = A.ztf_nightly(z[z.band == b])
        t = ztf_bins(n)
        ax.errorbar(t.y + (0.0 if b == "g" else 0.04), t.off, t.se, fmt="o-" if False else "o", ms=4.3, color=COL[b], ecolor=COL[b], elinewidth=0.8, alpha=0.85, mec="white", mew=0.4, zorder=3, label=lab + " (45-day means)")
    # SkyMapper g
    R, E, Y, X, tid, cand = A.skymapper_offsets(S)
    zp = R.loc[cand].median(axis=0)
    tv = R.loc[tid] - zp
    pre = [i for i in R.columns if Y[i] < 2016.5]
    tv = tv - tv[pre].mean()
    use = [i for i in R.columns if Y[i] < 2016.5 or 2018.5 < Y[i] < 2019.2]       # the images the comparison in quoted_numbers.py uses
    ax.errorbar([Y[i] for i in use], tv[use].values, [E.loc[tid, i] for i in use], fmt="s", ms=5.5, mfc="white", mec=COL["sm"], color=COL["sm"], elinewidth=0.9, zorder=3, label="SkyMapper g (one image each)")
    # Gaia
    ax.errorbar(v.y, v.off, gerr, fmt="o", ms=5.5, color=COL["Gaia"], ecolor=COL["Gaia"], elinewidth=0.9, zorder=5, label="Gaia DR4 G (one point per visit)")
    # DECam NSC
    for flt, mk in (("g", "D"), ("i", "^"), ("z", "v")):
        x = N[(N["filter"] == flt) & (N.is_target == 1)]
        pre_ = x[x.is_post == 0]
        post = x[x.is_post == 1]
        ax.plot(pre_.year, pre_.offset_vs_ensemble, mk, ms=4, color=COL[flt], alpha=0.55, mec="none", zorder=4)
        nul = N[(N["filter"] == flt) & (N.is_post == 1) & (N.is_target == 0) & ((N.pre_median_mag - post.target_median_mag_all_exposures.iloc[0]).abs() < 1.5)]
        sd = 1.4826 * float(np.median(np.abs(nul.offset_vs_ensemble - nul.offset_vs_ensemble.median())))
        ax.errorbar(post.year, post.offset_vs_ensemble, sd, fmt=mk, ms=8.5, color=COL[flt], mec="white", mew=0.8, elinewidth=1.0, zorder=6, label=f"DECam {flt} (one exposure each)")
    g25 = D[(D.year > 2025) & (D.ccd == 14)].iloc[0]
    ax.errorbar([g25.year], [g25.offset_from_pre2018_mean], [0.03], fmt="D", ms=8, mfc="white", mec=COL["g"], color=COL["g"], elinewidth=1.0, zorder=6, label="DECam g, 2025-11-02 (about 2 sigma)")
    # ZTF image photometry against the 2024 season, seeing <= 2.4 arcsec: the two season means after 2025-10-20 (open circles)
    PX = A.csv("ztf_pixel_2024_26_diffmags.csv")
    for b, bl in (("zg", "g"), ("zr", "r")):
        B = PX[PX.band == b]
        xs, ys, es = [], [], []
        for wn in ("oct2025_feb2026", "aug_oct_2026"):
            lo, hi = QN.WINDOWS[wn]
            off, err, n = QN._offset(B[B.star == "T"], lo, hi, 2.4)
            dd = pd.to_datetime(B[(B.star == "T") & (B.date >= lo) & (B.date <= hi) & (B.seeing <= 2.4)].date)
            xs.append(2000.0 + (dd.mean() - pd.Timestamp("2000-01-01 12:00")).total_seconds() / 86400 / 365.25)
            ys.append(off)
            es.append(err)
        ax.errorbar(np.array(xs) + (0.0 if bl == "g" else 0.04), ys, es, fmt="o", ms=8, mfc="white", mec=COL[bl], color=COL[bl], elinewidth=1.2, mew=1.5, zorder=7,
                    label=f"ZTF {bl} images vs 2024 (seeing <= 2.4\")")
    # ASAS-SN g window means (camera "all"), at the mid-date of each window; bars = scatter of the 12 comparison stars
    AT = A.csv("asassn_window_offsets.csv")
    AT = AT[AT.camera == "all"]
    ax_, ay_, ae_ = [], [], []
    for lab, (d0, d1) in ASASSN_DATES.items():
        g = AT[AT.window == lab]
        mid = pd.Timestamp(d0) + (pd.Timestamp(d1) - pd.Timestamp(d0)) / 2
        ax_.append(2000.0 + (mid - pd.Timestamp("2000-01-01 12:00")).total_seconds() / 86400 / 365.25)
        ay_.append(float(g[g.role == "target"].offset_mag.iloc[0]))
        ae_.append(float(g[g.role == "comparison"].offset_mag.std(ddof=1)))
    ax.errorbar(ax_, ay_, ae_, fmt="p", ms=7, color=COL["asassn"], mec="white", mew=0.6, elinewidth=1.3, capsize=2.5, zorder=8,
                label="ASAS-SN g windows (bars: comparison scatter)")
    ax.set_xlim(2014.4, 2026.9)
    ax.set_ylim(0.125, -0.055)
    ax.set_xticks(range(2015, 2027, 2))
    ax.set_xlabel("Year")
    ax.set_ylabel("Change in brightness (mag); fainter is downwards")
    ax.text(end_gaia - 0.1, -0.05, "end of Gaia\nDR4 data", ha="right", va="top", fontsize=9, color="#666666")
    ax.text(2025.54, 0.115, "2025-26 fade:\nZTF and ASAS-SN", ha="left", va="bottom", fontsize=8.5, color="#7a5a3a", rotation=90)
    ax.text(2025.3, 0.125, "Gaia: 0.066 mag fainter between\nvisits at 2018.20 and 2018.51", ha="right", va="bottom", fontsize=8.5, color="#333333")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=8.6, frameon=True, framealpha=0.95, edgecolor="#cccccc", borderpad=0.5, labelspacing=0.3, handletextpad=0.4)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    path = os.path.join(outdir, "fade.png")
    fig.savefig(path, dpi=120)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main(*sys.argv[1:2])
