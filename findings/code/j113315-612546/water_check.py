"""water_check.py: both water bands measured another way: one smooth curve through all light from 1.0 to 2.4 um, a steady brightening and two boxes for the bands, fitted at once.
Run: uv run --with numpy,pandas python water_check.py"""
import numpy as np, pandas as pd
D = pd.read_csv('spherex_frames.csv'); D = D[(D.uJy > 0) & (D.err > 0) & (D.err < .3*D.uJy) & (D.chi2 < 25) & D.um.between(1.0, 2.4)]
mad = lambda v: 1.4826*np.median(abs(v-np.median(v)))
def fit(A, y, s):                                                   # least squares that gives outliers less weight, then none
    u = 1/s
    for _ in range(15): c = np.linalg.lstsq(A*u[:, None], y*u, rcond=None)[0]; r = y-A@c; u = np.sqrt(np.clip(1-(r/(4.7*max(mad(r), .008)))**2, 0, 1))/np.hypot(s, .01)
    return c[-2:]
def depth(q, order, tries=0):
    x = np.log(q.um.values/1.6); A = np.array([x**k for k in range(order+1)]+[(q.mjd.values-61050)/365.25, 1.*q.um.between(1.33, 1.50), 1.*q.um.between(1.76, 2.06)]).T; y = np.log(q.uJy.values); s = (q.err/q.uJy).values; n = len(q); rng = np.random.default_rng(0)
    B = np.array([fit(A[i], y[i], s[i]) for i in (rng.integers(0, n, n) for _ in range(tries))]); return 100*(1-np.exp(fit(A, y, s))), 100*np.array([mad(B[:, 0]), mad(B[:, 1])]) if tries else None
field = [q for k, q in D[D.src > 0].groupby('src') if len(q) >= 60]
for order in (2, 3, 4):                                             # a straight line does not follow the spectra over this range
    v, e = depth(D[D.src == 0], order, 200); F = np.array([depth(q, order)[0] for q in field])
    print(f'order {order}: 1.4 um {v[0]:.1f} +- {e[0]:.1f}, 1.9 um {v[1]:.1f} +- {e[1]:.1f} percent; {len(F)} field stars: middle {np.median(F[:, 0]):.1f} and {np.median(F[:, 1]):.1f}, deepest {F[:, 0].max():.1f} and {F[:, 1].max():.1f}, both bands as deep as the star: {(F >= v).all(1).sum()}, sum as deep: {(F.sum(1) >= v.sum()).sum()}')
