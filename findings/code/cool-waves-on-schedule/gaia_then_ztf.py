"""Do Gaia and ZTF agree without being fitted together? The wave (period, moment, size) is fitted to Gaia ALONE, then looked for in ZTF green and red light.

usage: python gaia_then_ztf.py [--clocks 2000]     needs numpy, pandas; reads stars.csv and discovery.csv
Both surveys were used to find these stars, so this shows that they agree; it is not an independent discovery.
Prints: Gaia's own period; size in ZTF as a share of the size in Gaia (1 = the same), sigma, and how many random schedules do as well.
Random schedules: frequency 0.6 to 1.6 times the real one, not within 0.06 a day of it or its one-day copies, random moment.
Times: days, barycentric (TDB), counted from MJD 58600. J0134-3946 has no ZTF data."""
import argparse, os, numpy as np, pandas as pd
K = .4*np.log(10); here = os.path.dirname(os.path.abspath(__file__))
def gaia_wave(t, y, e, f0):
    def fit(f):
        a = 2*np.pi*f*t; X = np.c_[np.ones(len(t)), np.cos(a), np.sin(a)]/e[:, None]; k = np.linalg.lstsq(X, y/e, rcond=None)[0]; return ((y/e-X@k)**2).sum(), k[1:]
    g = f0+np.linspace(-6e-5, 6e-5, 121); c = np.array([fit(f)[0] for f in g]); g = g[c.argmin()]+np.linspace(-8e-6, 8e-6, 17); c = np.array([fit(f)[0] for f in g])
    p = np.polyfit(g-g.mean(), c, 2); f = g.mean()-p[1]/2/p[0]; return f, p[0]**-.5, fit(f)[1]
def size(d, f, k, shift=0.):
    top = bottom = 0.
    for _, s in d.groupby('set'):
        a = 2*np.pi*(f*s.t.values-shift); w = (K*s.err.values)**-2.; y = -K*s.mag.values; m = k[0]*np.cos(a)+k[1]*np.sin(a); m = m-np.average(m, weights=w); y = y-np.average(y, weights=w); top += (w*m*y).sum(); bottom += (w*m*m).sum()
    return top/bottom, bottom**-.5
A = argparse.ArgumentParser(); A.add_argument('--clocks', type=int, default=2000); n = A.parse_args().clocks
S = pd.read_csv(os.path.join(here, 'stars.csv')).set_index('star'); V = pd.read_csv(os.path.join(here, 'discovery.csv')); rng = np.random.default_rng(11)
for star in S.index:
    d = V[V.star == star]; G = d[d.set == 'G']; Z = d[d.set != 'G']
    if not len(Z): print(f'{star}: no ZTF data'); continue
    f, ef, k = gaia_wave(G.t.values, -K*G.mag.values, K*G.err.values, 86400/S.start_period_s[star]); a, b = size(Z, f, k); R = []
    while len(R) < n:
        x = rng.uniform(.6*f, 1.6*f)
        if min(abs(x-f-j) for j in range(-3, 4)) > .06 and min(abs(x-h*f) for h in (.5, 2/3, .75, 1.5)) > .3: r = size(Z, x, k, rng.random()); R.append(r[0]/r[1])
    R = np.array(R); m = max(1, R.std())
    print(f'{star}: Gaia alone {86400/f:.5f} +- {86400/f**2*ef:.5f} s, half-size {100*np.hypot(*k):.2f} %, {len(G)} points | ZTF at that clock: size {a:.2f} +- {b*m:.2f} = {a/b/m:.1f} sigma, {len(Z)} points; random schedules as good {(R >= a/b).sum()} of {n}')
