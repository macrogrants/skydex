"""Lays the fade of July 1941 to January 1942 on the explosion of 2009. The curve of 2009 may move in time only, not in brightness.

  python3 compare.py measured.csv explosion_of_2009.csv not_seen.csv OUT.png
"""
import csv, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

read = lambda name: list(csv.DictReader(open(name, encoding="utf-8")))
star, old, empty = read(sys.argv[1]), read(sys.argv[2]), read(sys.argv[3])
JUL0 = 2430175.5                                                       # 30 June 1941, 0 h, so that 1 July is day 1
t = np.array([float(r["julian_date"]) for r in star]) - JUL0
B = np.array([float(r["blue_magnitude"]) for r in star])
e = np.hypot([float(r["error"]) for r in star], 0.3)                   # 0.3: how well neighbour stars set the scale
blue = [r for r in old if r["band"] == "B"]
d = np.array([float(r["days_after_discovery"]) for r in blue])
m = np.array([float(r["magnitude"]) for r in blue])
near = np.array([r["used_in_comparison"] == "1" for r in blue])        # the readings up to day 105
x, y = np.log(d[near]), m[near]


def curve(day):
    """Blue light of 2009, smoothed over a tenth of the time since the discovery."""
    u = x[None] - np.log(np.atleast_1d(day).astype(float))[:, None]
    k = np.exp(-0.5 * (u / 0.10) ** 2)
    s0, s1, s2, y0, y1 = k.sum(1), (k * u).sum(1), (k * u * u).sum(1), (k * y).sum(1), (k * u * y).sum(1)
    return (y0 * s2 - y1 * s1) / (s0 * s2 - s1 ** 2)


first, last = d[near].min(), d[near].max()
use = t < 90                                                           # July to September 1941 fix the day
best = (np.inf, None)
for day0 in np.arange(8.0, t.min(), 0.05):
    a = t[use] - day0
    if a.min() <= 0:
        continue
    model = np.where(a < first, 10.6 + (y[0] - 10.6) * a / first, curve(np.clip(a, first, last)))
    chi = (((B[use] - model) / np.hypot(e[use], np.where(a < first, 0.6, 0.0))) ** 2).sum()
    best = min(best, (chi, day0))
chi, day0 = best
a = t - day0
r = (B[use] - curve(np.clip(a[use], first, last)))[a[use] >= first]
late = (a > 100) & (a < 150)
n = B[late] - np.interp(a[late], d, m)
print(f"discovery day of 2009 matches {day0:.1f} July 1941; chi-square {chi:.1f} for {use.sum() - 1}")
print(f"July to September: 1941 minus 2009 {r.mean():+.2f} magnitudes on average, scatter {r.std(ddof=1):.2f}")
print(f"November, not used for the day: {n.mean():+.2f} on average, scatter {n.std(ddof=1):.2f}")

fig, ax = plt.subplots(figsize=(7.2, 3.8), layout="constrained")
ax.plot(d, m, "D", ms=4, mfc="none", mec="0.35", label="2009")
ax.errorbar(a, B, e, fmt="o", ms=5, color="#C8102E", label="1941 and 1942")
u = np.array([(float(q["julian_date"]) - JUL0 - day0, float(q["fainter_than"])) for q in empty])
u = u[(u[:, 0] > -80) & (u[:, 0] < 0)]
ax.plot(u[:, 0], u[:, 1], "v", ms=5, mfc="none", mec="0.6", label="not there yet, fainter than this")
ax.invert_yaxis()
ax.set_xlabel("Days after the discovery day of 2009")
ax.set_ylabel("Blue magnitude")
ax.legend(frameon=False)
fig.savefig(sys.argv[4], dpi=200)
