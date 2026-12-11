"""Is a short SB1 period real in per-transit RVs? Removes a free sinusoid at the long period, then compares
fits with and without the short period (F-test) and ranks the short period in a periodogram of the residuals.
Usage: python rv_inner_test.py rv.txt P_short P_long"""
import sys, numpy as np
t, v = np.loadtxt(sys.argv[1]).T; Ps, Pl = float(sys.argv[2]), float(sys.argv[3])
def design(P_list):
    cols = [np.ones_like(t)]
    for P in P_list: cols += [np.cos(2*np.pi*t/P), np.sin(2*np.pi*t/P)]
    return np.array(cols).T
def fit(P_list):
    X = design(P_list); b = np.linalg.lstsq(X, v, rcond=None)[0]; r = v - X @ b; return b, (r**2).sum(), X.shape[1]
b0, c0, k0 = fit([Pl]); b1, c1, k1 = fit([Pl, Ps]); n = len(t)
F = ((c0-c1)/(k1-k0)) / (c1/(n-k1))
from math import exp
try:
    from scipy.stats import f as fd; p = fd.sf(F, k1-k0, n-k1)
except Exception: p = float('nan')
K = np.hypot(b1[3], b1[4]); s = np.sqrt(c1/(n-k1)); Kerr = s*np.sqrt(2/n)
print(f"N={n}  rms(long only)={np.sqrt(c0/(n-k0)):.2f}  rms(+short)={s:.2f} km/s  K_short={K:.2f}+-{Kerr:.2f}  F={F:.2f} p={p:.2g}")
freqs = np.linspace(1/200, 1/0.5, 60000); r0 = v - design([Pl]) @ b0
pw = []
for f in freqs:
    X = np.array([np.ones_like(t), np.cos(2*np.pi*f*t), np.sin(2*np.pi*f*t)]).T
    rr = r0 - X @ np.linalg.lstsq(X, r0, rcond=None)[0]; pw.append(1 - (rr**2).sum()/((r0-r0.mean())**2).sum())
pw = np.array(pw); i = np.argmin(abs(freqs - 1/Ps)); loc = slice(max(i-30,0), i+30); ps = pw[loc].max()
# rank by independent peaks
from numpy import r_
peaks = np.where((pw[1:-1] > pw[:-2]) & (pw[1:-1] > pw[2:]))[0] + 1
rank = int((pw[peaks] > ps).sum()) + 1
best = peaks[np.argsort(pw[peaks])[::-1][:5]]
print(f"periodogram: power at {Ps} d = {ps:.3f}, rank {rank} of {len(peaks)} peaks; top periods " + ", ".join(f"{1/freqs[j]:.3f} d ({pw[j]:.2f})" for j in best))
