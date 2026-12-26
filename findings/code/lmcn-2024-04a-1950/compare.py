"""Lays the fade of January 1950 on the explosion of 2024. The curve of 2024 may move in time only, not in brightness.

  python3 compare.py measured.csv explosion_of_2024.csv not_seen.csv OUT.png
"""
import csv, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

read = lambda name: list(csv.DictReader(open(name, encoding="utf-8")))
star, new, empty = read(sys.argv[1]), read(sys.argv[2]), read(sys.argv[3])
JAN1 = 2433282.5                                                       # 1 January 1950, 0 h
t = np.array([float(r["julian_date"]) for r in star]) - JAN1
B = np.array([float(r["blue_magnitude"]) for r in star])
e = np.array([float(r["error"]) for r in star])
new = [r for r in new if r["used_in_comparison"] == "1"]
d = np.array([float(r["days_after_brightest"]) for r in new])
m = np.array([float(r["magnitude"]) for r in new])

# law of decline of 2024: magnitude = a + b log10(days after the brightest night - s), from day 1.5
late, best = d > 1.5, None
for s in np.arange(-6, 1.4, 0.01):
    x = np.log10(d[late] - s)
    b, a = np.polyfit(x, m[late], 1)
    r = ((a + b * x - m[late]) ** 2).sum()
    if best is None or r < best[0]:
        best = (r, a, b, s)
_, a, b, s = best
law = lambda day: a + b * np.log10(np.clip(day - s, 1e-3, None))
shift = np.arange(0, 11.5, 0.01)
chi = np.array([(((law(t - q) - B) / e) ** 2).sum() for q in shift])
q = shift[chi.argmin()]
print(f"brightest night: {1 + q:.1f} January 1950; chi-square {chi.min():.1f} for {len(t) - 1}")

fig, ax = plt.subplots(figsize=(7.2, 3.8), layout="constrained")
x = np.linspace(1.5, 25, 200)
ax.plot(x, law(x), color="0.5", lw=1)
ax.plot(d, m, "D", mfc="none", mec="0.2", label="2024")
ax.errorbar(t - q, B, e, fmt="o", color="#C8102E", label="January 1950")
u = np.array([(float(r["julian_date"]) - JAN1 - q, float(r["fainter_than"])) for r in empty])
u = u[(u[:, 0] > -25) & (u[:, 0] < 25)]
ax.plot(u[:, 0], u[:, 1], "v", mfc="none", mec="0.5", label="not there, fainter than this")
ax.invert_yaxis()
ax.set_xlabel("Days after the brightest night")
ax.set_ylabel("Magnitude")
ax.legend(frameon=False)
fig.savefig(sys.argv[4], dpi=200)
