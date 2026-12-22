"""ATLAS as a third survey. Period and time of maximum are fixed by Gaia and ZTF (epochs.csv); ATLAS gives one signed number, the size of the wave at that time.
Run: uv run --with numpy,pandas python check_atlas.py"""
import numpy as np, pandas as pd, glob
P = {'WDJ0724+2102': (382.68994, 18.7), 'WDJ0224+7030': (644.52076, 18.3), 'WDJ0411+6709': (1173.7053, 18.6), 'WDJ1948+2045': (2022.4626, 18.2), 'WDJ0630-0135': (427.25525, 18.7)}
E = pd.read_csv('epochs.csv'); T0 = 59000.; rng = np.random.default_rng(3)
def maximum(q, f):  # one wave for all bands, a free level per band
    A, Y = [], []; B = list(q.groupby('band'))
    for j, (_, g) in enumerate(B):
        t = g.mjd_tdb.values - T0; w = 1 / np.sqrt(g.err.values ** 2 + .01 ** 2); X = np.zeros((len(t), len(B) + 2)); X[:, j] = 1; X[:, -2] = np.cos(2 * np.pi * f * t); X[:, -1] = np.sin(2 * np.pi * f * t); A.append(X * w[:, None]); Y.append((g.mag.values - g.mag.median()) * w)
    c = np.linalg.lstsq(np.vstack(A), np.hstack(Y), rcond=None)[0]; return (np.arctan2(-c[-1], -c[-2]) / 2 / np.pi) % 1
def size(t, y, w, f, p): c = np.cos(2 * np.pi * (f * t - p)); c = c - np.average(c, weights=w); s = (w * c * c).sum(); a = (w * c * y).sum() / s; return a, a * np.sqrt(s)
for k, (sec, G) in P.items():
    a = pd.read_csv(f'atlas_{k[2:]}.csv'); f = 86400 / sec; p = maximum(E[E.star == k], f); t = a.mjd_tdb.values - T0; y = a.dflux_uJy.values; w = 1 / (a.err_uJy.values ** 2 + 25); star = 3631e6 * 10 ** (-.4 * G); s, z = size(t, y, w, f, p)
    R = np.array([size(t, y, w, f + d, q)[1] for d, q in zip(rng.uniform(-8, 8, 2000), rng.uniform(0, 1, 2000))]); b = {x: size(t[a['filter'] == x], y[a['filter'] == x], w[a['filter'] == x], f, p)[1] for x in 'oc'}
    print(f"{k}: {len(a)} points, {100 * s / star:.1f} +- {100 * s / star / z:.1f} % of the star, {z:.1f} sigma (o {b['o']:.1f}, c {b['c']:.1f}); 2,000 random periods and phases: highest {R.max():.1f}")
