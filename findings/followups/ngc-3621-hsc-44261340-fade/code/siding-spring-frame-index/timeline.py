"""Plot exact UTC calendar matches. Run audit.py first to verify dates.csv."""
import csv
from datetime import date
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
ASSET = ROOT.parents[1] / "assets" / ROOT.name / "coverage.webp"
INK, GRAY, RULE = "#162F46", "#475F70", "#D5DFE5"
BOTH, CAL, MPC = "#046F70", "#BC4517", "#5A4CA2"
months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
with (ROOT / "dates.csv").open() as handle:
    rows = [(date.fromisoformat(r["date_utc"]), int(r["mpc_entries"]) > 0,
             int(r["caltech_ids"]) > 0) for r in csv.DictReader(handle)]


def x(d):
    end = date(d.year + (d.month == 12), d.month % 12 + 1, 1)
    return d.month - 1 + (d.day - .5) / (end - date(d.year, d.month, 1)).days


fig = plt.figure(figsize=(12, 7.2), facecolor="white")
fig.text(.045, .935, "HSC 44261340    /    NGC 3621     •     SIDING SPRING SURVEY     •     E12",
         size=10, color=BOTH, weight="bold")
fig.text(.045, .866, "Which dates appear in both archives?", weight="bold", size=22, color=INK)
fig.text(.045, .812, "79 dates agree. Caltech lists 4 other dates and the Minor Planet Center lists 15.",
         size=13, color=GRAY)
ax = fig.add_axes([.105, .141, .695, .51])
ax.set(xlim=(0, 12), ylim=(2013.5, 2003.5))
ax.set_axis_off()
for col, label in enumerate(months):
    ax.text(col + .5, 2003.26, label, ha="center", color=GRAY, size=11, weight="bold")
for col, title in [(12.82, "MPC"), (14.02, "Caltech")]:
    ax.text(col, 2003.26, title, ha="center", color=INK, size=11, weight="bold")
for yr in range(2004, 2014):
    here = [(d, m, c) for d, m, c in rows if d.year == yr]
    if yr % 2 == 0:
        ax.fill_between([0, 12], yr - .5, yr + .5, color="#F3F6F8", lw=0)
    ax.text(-.24, yr, str(yr), ha="right", va="center", size=11, weight="bold", color=INK)
    for i, col in [(1,12.82), (2,14.02)]:
        ax.text(col, yr, str(sum(r[i] for r in here)), ha="center", va="center",
                size=11, color=INK)
    for d, m, c in here:
        if m and c:
            ax.vlines(x(d), yr - .265, yr + .265, color=BOTH, lw=1.55, zorder=3)
        elif m:
            ax.scatter(x(d), yr - .17, marker="^", color=MPC, s=39, lw=0, zorder=4)
        else:
            ax.scatter(x(d), yr + .17, marker="D", color=CAL, s=33, lw=0, zorder=4)
ax.vlines(range(13), 2003.5, 2013.5, color=RULE, lw=.7)
ax.hlines([2003.5, 2013.5], 0, 12, color=RULE, lw=.7)
legend = [Line2D([], [], ls="", marker=s, color=c, markersize=z, markeredgewidth=b, label=t)
          for s,c,t,z,b in [("|", BOTH, "Both", 14, 2), ("D", CAL, "Caltech only", 7, 0),
                            ("^", MPC, "MPC only", 8, 0)]]
fig.legend(handles=legend, loc="center left", bbox_to_anchor=(.04,.752), frameon=False,
           ncol=3, fontsize=12, labelcolor=INK, handlelength=1, columnspacing=2.1, handletextpad=.45)
fig.text(.045,.072,"10 Jun 2004 – 25 Apr 2009     /     53 dates in each list, 49 in common",
         color=INK, weight="bold", size=12)
fig.text(.045,.029,"Each mark represents one UTC date. The records describe coverage only. No stellar flux is plotted.",
         size=10, color=GRAY)
fig.savefig(ASSET, dpi=144, pil_kwargs={"lossless":True})
