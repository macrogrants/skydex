"""Fold the light curve of TIC 158589156 and measure the dip. Run from this folder: python3 fold.py"""
import numpy as np
t, f, e, sec = np.loadtxt("lightcurve.csv", delimiter=",", skiprows=1, unpack=True)
P, T0, DUR = 2.900778, 1857.4669, 0.094          # days, BJD - 2457000, days
w = e**-2
phase = lambda p, t0: (t - t0 + p / 2) % p - p / 2
def depth(m): return np.sum(w[m] * (1 - f[m])) / w[m].sum() * 1e6, w[m].sum()**-0.5 * 1e6
i = np.abs(phase(P, T0)) < 0.4 * DUR; n = np.round((t - T0) / P)
for name, m in (("all", i), ("2019-2020", i & (sec < 30)), ("2022", i & (sec > 30)), ("odd", i & (n % 2 != 0)), ("even", i & (n % 2 == 0)), ("half an orbit later", np.abs(phase(P, T0 + P / 2)) < 0.4 * DUR)):
    print(f"{name:20s} depth %5.0f +- %3.0f ppm" % depth(m))
rng = np.random.default_rng(0); out = np.abs(phase(P, T0)) > 1.5 * DUR; best = 0
for p in rng.uniform(1.5, 8, 5000):
    m = out & (np.abs(phase(p, T0 + rng.uniform(0, p))) < 0.4 * DUR)
    if m.any(): d, s = depth(m); best = max(best, d / s)
d, s = depth(i); print(f"strength of the dip {d/s:.1f}; best of 5000 random folds without the dip {best:.1f}")
