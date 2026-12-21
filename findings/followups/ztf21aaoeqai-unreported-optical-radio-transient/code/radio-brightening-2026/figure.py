"""Draw the follow-up figure from the attached tables. Needs numpy, matplotlib and pillow. Usage: python figure.py OUT.webp"""
import csv, io, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda n: list(csv.DictReader(open(os.path.join(HERE, n))))
BLUE, ORANGE, AQUA, INK, MUTED, GRID, AXIS = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10.5,
                     "axes.edgecolor": AXIS, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK})
fig, ax = plt.subplots(1, 3, figsize=(14.4, 4.7), gridspec_kw={"wspace": 0.24, "left": 0.045, "right": 0.99, "top": 0.86, "bottom": 0.12})
for a in ax:
    a.spines[["top", "right"]].set_visible(False)
    a.grid(axis="y", color=GRID, lw=0.8)
    a.set_axisbelow(True)
    a.tick_params(length=0)
year = lambda m: 2000 + (m - 51544.5) / 365.25
pt = dict(ls="none", ms=8, mec="white", mew=1.2, elinewidth=1.6, capsize=0)

a = ax[0]
rad = read("radio_flux.csv")
for lab, lo, hi, col, mk in (("0.86–0.94 GHz", 800, 1000, BLUE, "o"), ("1.37 GHz", 1300, 1400, ORANGE, "s")):
    v = np.array([[year(float(r["mjd"])), float(r["flux_scaled_mJy"]), float(r["flux_scaled_err_mJy"])] for r in rad if lo < float(r["freq_MHz"]) < hi])
    a.errorbar(v[:, 0], v[:, 1], v[:, 2], color=col, marker=mk, label=lab, **pt)
a.axvline(year(59290), color=MUTED, lw=1.2, ls=(0, (4, 3)))
a.text(year(59290) + 0.07, 5.75, "2021 flare", color=MUTED, va="center")
a.axhline(0, color=AXIS, lw=1)
a.set(xlim=(2020.7, 2026.6), ylim=(-0.9, 6.2), ylabel="Flux density (mJy)")
a.set_xticks(range(2021, 2027))
a.set_title("Radio brightness since 2021", loc="left", fontsize=12.5, fontweight="bold", pad=12)
a.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.14, 0.9), handletextpad=0.3)

a = ax[1]
band = read("band_flux.csv")
for sb, src, lab, col, mk in (("SB82309", "target", "ZTF21aaoeqai, 16 Feb 2026", "#6aabf1", "o"), ("SB82358", "target", "ZTF21aaoeqai, 18 Feb 2026", "#1757ac", "o"),
                              ("SB82358", "neighbor", "Steady source 3.9′ away, 18 Feb", "#9c9c9c", "D")):
    v = np.array([[float(r["freq_MHz"]), float(r["flux_mJy"]), float(r["err_mJy"])] for r in band if r["sbid"] == sb and r["source"] == src])
    a.errorbar(v[:, 0], v[:, 1], v[:, 2], color=col, marker=mk, label=lab, **{**pt, "ls": "-", "lw": 1.6})
a.set(xlim=(795, 1092), ylim=(2.8, 11.2), xlabel="Frequency (MHz)", ylabel="Flux density (mJy)")
a.set_title("Spectrum across the 0.94 GHz band", loc="left", fontsize=12.5, fontweight="bold", pad=12)
a.legend(frameon=False, loc="upper right", handletextpad=0.5)

a = ax[2]
opt = [r for r in read("optical_nightly.csv") if 59240 < float(r["mjd"]) < 59362 and float(r["err_uJy"]) < 15]
mod = read("optical_model.csv")
x = np.array([float(r["mjd"]) for r in mod])
for key, sv, b, col, ls in (("ztfg", "ZTF", "g", AQUA, "-"), ("atlasc", "ATLAS", "c", AQUA, "--"), ("atlaso", "ATLAS", "o", ORANGE, "--"), ("ztfr", "ZTF", "r", ORANGE, "-")):
    a.plot(x - 59270, [float(r[key]) for r in mod], color=col, lw=1.6, ls=ls, alpha=0.8)
    v = np.array([[float(r["mjd"]) - 59270, float(r["flux_uJy"]), float(r["err_uJy"])] for r in opt if r["survey"] == sv and r["band"] == b])
    a.errorbar(v[:, 0], v[:, 1], v[:, 2], color=col, marker="o" if sv == "ZTF" else "s", label=f"{sv} {b}", **{**pt, "ms": 7 if sv == "ZTF" else 6.5, "elinewidth": 1.1})
a.plot([], [], color=MUTED, lw=1.6, label="SN 1998bw, z = 0.1")
a.axhline(0, color=AXIS, lw=1)
a.set(xlim=(-30, 92), ylim=(-28, 158), xlabel="Days after 25 February 2021", ylabel="Flux density (μJy)")
a.set_title("The 2021 flare and a supernova template", loc="left", fontsize=12.5, fontweight="bold", pad=12)
a.legend(frameon=False, loc="upper right", handletextpad=0.4, labelspacing=0.35, ncol=2, columnspacing=1.2)

b = io.BytesIO()
fig.savefig(b, dpi=130, facecolor="white")
Image.open(b).convert("RGB").save(sys.argv[1], "WEBP", quality=84, method=6)
