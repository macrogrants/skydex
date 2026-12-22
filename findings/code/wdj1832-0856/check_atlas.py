"""WDJ1832+0856 in ATLAS, added after the entry was posted. atlas.csv: change in flux on difference images, level per filter and 120 days removed, barycentric times.
(1) Which of the two periods does ATLAS want? (2) Is the wave there with the shape and timing found in ZTF, at the period of Gaia and ZTF?
Run: uv run --with numpy,pandas python check_atlas.py   (seconds)"""
import sys, numpy as np, pandas as pd
sys.argv = ['x', 'epochs.csv']; import check_period as C
D = pd.read_csv('atlas.csv'); A = [(g.mjd_tdb.values - C.T0, -g.flux_change_uJy.values, g.weight.values/g.weight.sum()) for _, g in D.groupby('filter')]
a, b = C.best(A, 352.734, .006), C.best(A, 353.456, .02); print(f'ATLAS: {len(D)} points; strength {a[0]:.0f} at {a[1]:.4f} s; best within 0.02 s of the published 353.456 s: {b[0]:.0f} at {b[1]:.4f} s')
F = np.arange(C.DAY/354.2, C.DAY/351.8, 3e-5); s = np.array([C.strength(A, q, (1, 2)) for q in F]); print(f'strongest between 351.8 and 354.2 s: {C.DAY/F[s.argmax()]:.4f} s ({s.max():.0f})')
g1 = C.strength(A, C.DAY/a[1], (2,)); print(f'the difference between the two humps adds {a[0]-g1:.0f}')
f = C.DAY/352.734242; X = lambda t, f: np.column_stack([np.ones(len(t))] + [g(2*np.pi*k*f*t) for k in (1, 2) for g in (np.cos, np.sin)]); Z = max(C.load('ZTF'), key=lambda q: len(q[0])); q = np.sqrt(Z[2])
c = np.linalg.lstsq(X(Z[0], f)*q[:, None], Z[1]*q, rcond=None)[0][1:]; t, y, w = D.mjd_tdb.values - C.T0, -D.flux_change_uJy.values, D.weight.values
def size(f, shift=0): m = X(t + shift, f)[:, 1:]@c; m = 2*m/np.ptp(X(np.linspace(0, 1/f, 200), f)[:, 1:]@c); m = m - np.average(m, weights=w); s = (w*m*m).sum(); a = (w*m*y).sum()/s; r = y - np.average(y, weights=w) - a*m; return a, np.sqrt((w*r*r).sum()/len(r)/s)
u, e = size(f); rng = np.random.default_rng(1); R = [np.divide(*size(f + rng.uniform(-9, 9), rng.random()/f)) for _ in range(2000)]
print(f'ATLAS at the shape and time given by ZTF: {u:.1f} +- {e:.1f} microjansky either way, {u/e:.0f} sigma; highest of 2,000 random periods and times {max(R):.1f}')
d = np.arange(-.05, .05, .001); v = [size(f, x/f)[0]/size(f, x/f)[1] for x in d]; print(f'best shift in time against ZTF: {-d[np.argmax(v)]*352.734:+.1f} s')
