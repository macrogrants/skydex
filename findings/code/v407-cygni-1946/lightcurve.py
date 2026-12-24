"""Draws the light curve of one of the three stars from its two tables.

  python3 lightcurve.py MEASURED.csv NOT_SEEN.csv OUT.png [FROM TO]     (FROM and TO are dates like 1939-08-01)

Circles: the star, with its blue magnitude. Open triangles: plates without the star, at the faintest star they could show.
"""
import csv, sys
from datetime import datetime, timedelta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def when(s):
    d = s.split(" ")[0]
    if "." in d:
        day, part = d.split(".")
        return datetime.strptime(day, "%Y-%m-%d") + timedelta(days=float("0." + part))
    return datetime.strptime(s[:16], "%Y-%m-%d %H:%M")


def read(name, column):
    with open(name, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    t = next(k for k in rows[0] if k.startswith("mid_exposure"))
    m = next(k for k in rows[0] if k.startswith(column))
    return [(when(r[t]), float(r[m])) for r in rows]


seen, limits = read(sys.argv[1], "blue_magnitude"), read(sys.argv[2], "fainter_than")
if len(sys.argv) > 5:
    lo, hi = (datetime.strptime(s, "%Y-%m-%d") for s in sys.argv[4:6])
    seen, limits = ([p for p in q if lo <= p[0] <= hi] for q in (seen, limits))
fig, ax = plt.subplots(figsize=(7.2, 3.6), layout="constrained")
ax.plot(*zip(*limits), "v", mfc="none", mec="0.55", ms=5, label="not there, fainter than this")
ax.plot(*zip(*seen), "o", color="#C8102E", ms=5, label="the star")
ax.invert_yaxis()
ax.set_ylabel("Blue magnitude")
ax.legend(frameon=False)
fig.savefig(sys.argv[3], dpi=200)
print(len(seen), "plates show the star,", len(limits), "do not")
