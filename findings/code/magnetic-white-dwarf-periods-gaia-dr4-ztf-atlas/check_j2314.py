"""J2314-0642: is the listed period (242.37 minutes) one third of the true one (727.1 minutes)?
(1) K2, five waves fitted one at a time: each gives its own value of the basic period.
(2) Gaia and ZTF, years apart from K2: does adding a wave at 1, 1/2, 1/4 or 1/5 of the basic period help more than one at a random period nearby?
Run: uv run --with numpy --with pandas python check_j2314.py"""
import numpy as np, pandas as pd
K = pd.read_csv('k2.csv'); L = pd.read_csv('periods.csv').set_index('star')
def fit(t, y, w, F):
    X = np.c_[np.ones(len(t)), *[g(2 * np.pi * f * t) for f in F for g in (np.cos, np.sin)]]; c, r = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[:2]; return np.hypot(c[1::2], c[2::2]), r[0]
def one(star, H, lo, hi):
    d = K[K.star == star]; t = d.mjd_tdb.values - d.mjd_tdb.values[0]; y = d.change_percent.values; w = np.ones(len(t)); g = np.arange(lo, hi, .00002); r = np.array([fit(t, y, w, [f * h for h in H])[1] for f in g]); b = r.argmin(); e = np.ptp(g[r < r[b] * (1 + 1 / len(t))]) / 2; return g[b], e, fit(t, y, w, [g[b] * h for h in H])[0]
print('K2, J2314-0642'); 
for h in (1, 2, 3, 4, 5): f, e, a = one('J2314-0642', (h,), 1.9785, 1.9825); print(f'   wave at 1/{h} of the basic period: {1440 / f / h:7.2f} min, half-range {a[0]:.2f} %, basic period {1440 / f:.2f} +- {1440 / f / f * e:.2f} min')
f, e, a = one('J2314-0642', (1, 2, 3, 4, 5), 1.9795, 1.9815); print(f'   all five together: {1440 / f:.2f} +- {1440 / f / f * e:.2f} min')
E = pd.read_csv('j2314-0642_epochs.csv'); F3 = 1440 / L.period_min['J2314-0642']; rng = np.random.default_rng(2); B = [(g.mjd_tdb.values - 57400, g.mag_minus_median.values, 1 / np.hypot(g.err.values, .012)) for _, g in E.groupby('band')]; R0 = [fit(*b, [F3])[1] for b in B]
def gain(f): return sum(len(b[0]) * np.log(r / fit(*b, [F3, f])[1]) for b, r in zip(B, R0))
print('Gaia, ZTF g and ZTF r together, after the 242.37-minute wave')
for h in (1, 2, 4, 5): v = gain(F3 * h / 3); q = np.array([gain(F3 * h / 3 + x) for x in rng.uniform(-1.5, 1.5, 1000)]); print(f'   wave at {4320 / F3 / h:7.2f} min: gain {v:.1f}; {(q >= v).sum()} of 1,000 random periods do as well')
d = K[K.star == 'J1339-0713']; t = d.mjd_tdb.values - d.mjd_tdb.values[0]; F = 1440 / L.period_min['J1339-0713']; w = np.ones(len(t)); print('K2, J1339-0713: half-range at 1/2, 1, 3/2, 2 times the listed frequency:', ', '.join(f'{fit(t, d.change_percent.values, w, [F * h])[0][0]:.3f} %' for h in (.5, 1, 1.5, 2)))
