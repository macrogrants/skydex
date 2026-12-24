"""Flare rate by Galactic latitude, from binned.json (counts and simulated effective exposure).

Model: the number of flares per magnitude rises as 10**(slope * peak_g). One slope is fitted to
all latitudes together, then each latitude range gets its own normalisation. Intervals are
68% Poisson only; the write-up adds the simulation's sampling error for the 15-30 degree range.
"""
import json, os
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import chi2

d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "binned.json")))
grid, edges = np.array(d["peak_g_grid"]), np.array(d["count_bin_edges"])
f = np.linspace(16, 24, 161); step = f[1] - f[0]
which = np.digitize(f, edges) - 1; inside = (which >= 0) & (which < len(edges) - 1)
LIMIT = 21.5

def expected(eff, slope):
    e = 10 ** (slope * (f - 21)) * np.interp(f, grid, eff) * step
    return np.bincount(which[inside], e[inside], len(edges) - 1)

counts = np.sum([b["counts"] for b in d["latitude_bins"]], 0)
total = np.sum([b["effective_deg2_hours"] for b in d["latitude_bins"]], 0)
def nll(s):
    p = expected(total, s); return -(counts * np.log(p / p.sum() + 1e-300)).sum()
slope = minimize_scalar(nll, bounds=(0.1, 1.5), method="bounded").x

def rate(eff, n, s):
    return n / expected(eff, s).sum() * 10 ** (s * (LIMIT - 21)) / (s * np.log(10))

print(f"slope {slope:.2f}; flares {counts.sum()}; rates are per square degree per hour, peak g < {LIMIT}")
R = {}
for b in d["latitude_bins"]:
    n = b["n"]; r = rate(b["effective_deg2_hours"], n, slope)
    lo, hi = chi2.ppf(.16, 2 * n) / 2 / n, chi2.ppf(.84, 2 * n + 2) / 2 / n
    R[tuple(b["abs_b"])] = r
    print(f"|b| {b['abs_b'][0]:2d}-{b['abs_b'][1]:2d} deg  N={n:3d}  rate {r:.3f}  ({r*lo:.3f} to {r*hi:.3f})  area {b['area_deg2']:.0f} deg2")
print(f"plane (0-5) over high latitude (30-90): {R[(0,5)]/R[(30,90)]:.0f}")
