"""Period of AT 2024rma from the ZTF brightness table beside this file. Needs Python 3 with numpy only.
Run: python3 period.py"""
import csv
from pathlib import Path
import numpy as np

rows = [r for r in csv.DictReader(open(Path(__file__).resolve().parent / "at2024rma_ztf_photometry.csv")) if r["used_for_period"] == "yes"]
t = np.array([float(r["bjd_tdb_minus_2400000_5"]) for r in rows]); y = np.array([float(r["microjansky"]) for r in rows]); e = np.array([float(r["error"]) for r in rows]); green = np.array([r["filter"] == "g" for r in rows])
for m in (green, ~green): mean = y[m].mean(); y[m] = y[m] / mean - 1; e[m] /= mean          # both colours on one scale
e = np.hypot(e, 0.05); y = np.array([y[i] - np.median(y[abs(t - t[i]) < 25]) for i in range(len(t))])   # slow changes over 50 days taken out


def power(freq, y, e, t):
    """Lomb-Scargle power with a free mean, 0 to 1"""
    w = 1 / e ** 2; w = w / w.sum(); d = y - (w * y).sum(); total = (w * d * d).sum(); out = np.empty(len(freq))
    for a in range(0, len(freq), 4000):
        ph = 2 * np.pi * np.outer(freq[a:a + 4000], t); c, s = np.cos(ph), np.sin(ph); C, S = c @ w, s @ w; yc, ys = c @ (w * d), s @ (w * d)
        cc, ss, cs = (c * c) @ w - C * C, (s * s) @ w - S * S, (c * s) @ w - C * S; out[a:a + 4000] = (ss * yc ** 2 + cc * ys ** 2 - 2 * cs * yc * ys) / (total * (cc * ss - cs ** 2))
    return out


span = t.max() - t.min(); f = np.arange(2, 30, 1 / (10 * span)); p = power(f, y, e, t); found = []
for i in np.argsort(p)[::-1]:
    if all(abs(f[i] - g) > 0.03 for g in found): found.append(f[i]); print("period %.2f minutes, power %.3f" % (1440 / f[i], p[i]))
    if len(found) == 4: break
rng = np.random.default_rng(3); coarse = np.arange(2, 30, 1 / (4 * span)); best = []
for _ in range(100): j = rng.permutation(len(t)); best.append(power(coarse, y[j], e[j], t).max())
print("highest power in 100 shuffled copies: %.3f" % max(best))
