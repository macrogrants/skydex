# Draws figure.webp from sets.csv. Run: uv run --with matplotlib,pillow python make_figure.py
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
S = list(csv.DictReader(open("sets.csv")))
def pts(k):
    r = [s for s in S if s["class"] == k]
    return r, [min(float(s[f"comparison{i}_deg"]) for i in (1, 2, 3)) for s in r], [int(s["events_only_on_star"]) for s in r]

plt.rcParams.update({"font.size": 12, "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT})
fig, ax = plt.subplots(figsize=(9.6, 6.2), dpi=125)
ax.set_xscale("log")
ax.grid(axis="y", color=GRID, lw=1); ax.set_axisbelow(True)
for k in ("top", "right", "left"): ax.spines[k].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb"); ax.tick_params(length=0)
for k, c, z, a, lab in (("ordinary", "#9c9c9c", 16, .45, "ordinary sets"),
                     ("star_and_comparisons_mirrored", "#00b894", 70, 1, "star and comparison scans all mirrored (4)"),
                     ("some_comparisons_mirrored", "#f47230", 70, 1, "one or two comparison scans mirrored (7)"),
                     ("all_comparisons_mirrored", "#257de0", 90, 1, "all three comparison scans mirrored (7)")):
    r, x, y = pts(k)
    ax.scatter(x, y, s=z, c=c, alpha=a, edgecolors="none" if k == "ordinary" else "white", linewidths=0 if k == "ordinary" else 1.5, label=lab if k != "ordinary" else f"ordinary sets ({len(r)})", zorder=2 if k == "ordinary" else 4)
    if k == "all_comparisons_mirrored":
        for s, p, q in zip(r, x, y):
            left = s["star"] in ("HIP99572", "HIP100064", "HIP116758")
            up = 9 if s["star"] == "HIP116758" else 0
            ax.annotate("HIP " + s["star"][3:], (p, q), xytext=(-9 if left else 9, up), textcoords="offset points", ha="right" if left else "left", va="center", fontsize=11)
ax.set_xlim(0.35, 56); ax.set_ylim(-1, 40)
ax.set_xticks([.5, 1, 2, 3, 5, 10, 20, 30]); ax.set_xticklabels(["0.5", "1", "2", "3", "5", "10", "20", "30"]); ax.minorticks_off()
ax.set_xlabel("Distance from the star to the nearest of its three comparison scans (degrees)")
ax.set_ylabel("Events seen only on the star")
h, l = ax.get_legend_handles_labels()
fig.legend(h[::-1], l[::-1], loc="upper left", bbox_to_anchor=(0.055, 0.905), ncol=2, frameon=False, fontsize=11, handletextpad=.3, columnspacing=2)
fig.text(0.065, 0.955, "Seven sets had no comparison scan near the star: six have far more events", fontsize=14.5, fontweight="bold")
fig.text(0.065, 0.912, "Each dot is one six-scan L-band set of the 1,327-star Breakthrough Listen survey", fontsize=11.5, color=SOFT)
fig.subplots_adjust(left=.075, right=.985, top=.80, bottom=.1)
fig.savefig("figure.png"); plt.close(fig)
from PIL import Image
Image.open("figure.png").convert("RGB").save("figure.webp", quality=88, method=6)
import os; os.remove("figure.png")
