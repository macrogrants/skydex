"""Draw the timing figure from reproduce.py. Needs Matplotlib and Pillow."""
import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

INK, SOFT, GRID, AXIS, BLUE, ORANGE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0", "#f47230"


def draw(path, cfg, res, grid, power):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT,
                         "axes.edgecolor": AXIS, "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titlesize": 12, "axes.titlelocation": "left"})
    lab = cfg["figure"]; P = res["discovery"]["period"]
    fig = plt.figure(figsize=(12, 8), dpi=125, facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15], hspace=.42, wspace=.24, left=.07, right=.98, top=.845, bottom=.08)
    fig.text(.07, .945, cfg["name"].replace("-", "\u2212"), fontsize=17, weight="bold")
    fig.text(.07, .912, lab["subtitle"], fontsize=11.5, color=SOFT)

    ax = fig.add_subplot(gs[0, :]); ax.set_title(lab["scan_title"], pad=10)
    ax.plot(grid, power, color=BLUE, lw=.8 if len(grid) > 5000 else 1.2)
    ax.set(xscale="log", xlim=(grid.min(), grid.max()), ylim=(0, power.max() * 1.12), xlabel="Trial period (s, log scale)", ylabel="Power")
    ticks = [t for t in (20, 30, 50, 80, 100, 120, 150, 200, 300, 500, 700, 1000, 1500, 2000) if grid.min() <= t * 1.0001 and t <= grid.max() * 1.0001]
    ax.set_xticks(ticks, [f"{t:,}" for t in ticks]); ax.minorticks_off(); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
    ax.annotate(lab["peak"], (P, power.max()), xytext=(10, -4), textcoords="offset points", va="center", weight="bold")

    ax = fig.add_subplot(gs[1, 0]); ax.set_title(lab["fold_title"], pad=26)
    series = [(np.array(res["profile"]), BLUE, "o", lab["fold_label"], 0)]
    if lab.get("compare_label"):
        series.append((np.array(res["comparison_profile"]), ORANGE, "s", lab["compare_label"], .012))
    for p, color, mark, name, dx in series:
        q = np.vstack([p, p + [1, 0, 0]]); x = q[:, 0] + .5 + dx; h = .5 / len(p)
        ax.stairs(q[:, 1], np.r_[q[:, 0] - h, q[-1, 0] + h] + .5, color=color, lw=1.6, baseline=None)
        ax.errorbar(x, q[:, 1], q[:, 2], fmt=mark, color=color, ms=5, lw=1.1, mec="white", mew=.7, label=name)
    ax.axhline(1, color=AXIS, lw=1, zorder=0); ax.set(xlim=(0, 2), xlabel="Phase (two cycles, peak of fitted sine at 0.5)", ylabel="Rate / mean rate")
    ax.set_ylim(min(0, ax.get_ylim()[0])); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
    if len(series) > 1:
        ax.legend(frameon=False, fontsize=10, ncol=2, loc="lower left", bbox_to_anchor=(-.02, .995), borderaxespad=0, handletextpad=.3, columnspacing=1.2)

    ax = fig.add_subplot(gs[1, 1]); ax.set_title(lab["amp_title"], pad=26)
    if lab["amp"] == "visits":
        rows = sorted([(res["comparison"][v]["date"], res["comparison"][v], ORANGE) for v in cfg["comparison"]]
                      + [(lab["discovery_date"], res["discovery"], BLUE)], key=lambda r: r[0])
        names = [r[0][:7] for r in rows]
    else:
        rows = [(k, v, BLUE) for k, v in res["bands"].items()]
        names = [r[0].replace("-", "–").replace("10.01", "10") + " keV" for r in rows]
    y = np.arange(len(rows))[::-1]
    for yy, (_, r, c) in zip(y, rows):
        ax.errorbar(r["semi_amplitude"], yy, xerr=r["semi_amplitude_err"], fmt="o" if c == BLUE else "s", color=c, ms=7, lw=1.8, mec="white", mew=.8)
    ax.axvline(0, color=AXIS, lw=1); ax.set_yticks(y, names); ax.set_ylim(-.6, len(rows) - .4)
    ax.set_xlim(min(-.05, min(r[1]["semi_amplitude"] - r[1]["semi_amplitude_err"] for r in rows) - .05))
    ax.set_xlabel("Pulse semi-amplitude / mean rate"); ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True)
    if lab["amp"] == "visits":
        for c, m, n in [(BLUE, "o", "Period fitted here"), (ORANGE, "s", "Period held fixed")]:
            ax.plot([], [], m, color=c, ms=7, mec="white", label=n)
        ax.legend(frameon=False, fontsize=10, ncol=2, loc="lower left", bbox_to_anchor=(-.02, .995), borderaxespad=0, handletextpad=.1, columnspacing=1.2)
    b = io.BytesIO(); fig.savefig(b, format="png", facecolor="white"); plt.close(fig)
    Image.open(b).convert("RGB").save(path, "WEBP", quality=88, method=6)
