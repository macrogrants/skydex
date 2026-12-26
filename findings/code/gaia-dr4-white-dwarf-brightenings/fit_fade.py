"""Fade of WDJ1918+5839 after its brightening of October 2019 (ZTF), and its energy. Run: uv run --with numpy,scipy python fit_fade.py"""
import csv, sys, numpy as np
from scipy.optimize import least_squares
T1 = 58763.1152  # first bright point
R = list(csv.DictReader(open('wdj1918_ztf.csv'))); t, m = [np.array([float(r[k]) for r in R]) for k in ('mjd_heliocentric', 'mag')]; f, o = [np.array([r[k] for r in R]) for k in ('filter', 'ztf_object')]
quiet = (t < T1 - .2) | (t > T1 + 30); y = np.full(len(t), np.nan)
for k in set(o):  # each field and chip against its own quiet level
    if ((o == k) & quiet).sum() >= 5: y[o == k] = m[o == k] - np.median(m[(o == k) & quiet])
ex = 10**(-.4*y) - 1; ok = np.isfinite(y)
def nights(sel):
    X = []
    for n in np.unique(np.floor(t[sel])):
        for b in 'gr':
            k = sel & (np.floor(t) == n) & (f == b)
            if k.any(): X.append((t[k].mean() - T1, b == 'g', ex[k].mean()))
    return np.array(X)
q = nights(quiet & ok); mad = lambda v: 1.4826*np.median(np.abs(v - np.median(v))); err = {b: mad(q[q[:, 1] == b, 2]) for b in (1, 0)}
a = nights((t > T1 + .5) & (t < T1 + 20) & ok); d, g, Y = a[:, 0], a[:, 1] == 1, a[:, 2]; e = np.where(g, err[1], err[0]); gap = T1 - t[(t < T1 - .01) & ok].max()
def fits():
    amp = lambda p: np.where(g, p[0], p[1])
    M = {'power law, start free within the gap': (lambda p: amp(p)*(d + p[3])**-p[2], [.4, .3, 1, .1], [0, 0, .1, 0], [9, 9, 6, gap]),
         'power law, start at the first bright point': (lambda p: amp(p)*d**-p[2], [.4, .3, 1], [0, 0, .1], [9, 9, 6]),
         'one exponential': (lambda p: amp(p)*np.exp(-(d - 1)/p[2]), [.4, .3, 2], [0, 0, .1], [9, 9, 60]),
         'two exponentials': (lambda p: amp(p)*(np.exp(-(d - 1)/p[2]) + p[3]*np.exp(-(d - 1)/p[4])), [.3, .2, .7, .3, 5], [0, 0, .05, 0, 1], [9, 9, 3, 9, 60])}
    out = {}
    for k, (fn, p0, lo, hi) in M.items():
        r = least_squares(lambda p: (Y - fn(p))/e, p0, bounds=(lo, hi), x_scale='jac'); c = 2*r.cost
        s = np.sqrt(np.diag(np.linalg.pinv(r.jac.T @ r.jac))*max(1, c/(len(d) - len(p0)))); out[k] = (c, r.x, s, fn)
    return out
if __name__ == '__main__':
    n = (t >= T1) & (t < T1 + .3) & ok; print(f'last quiet point {gap:.2f} days before the first bright one; first night: {n.sum()} points in {24*np.ptp(t[n]):.1f} h, up to {-y[n].min():.2f} mag ({100*ex[n].max():.0f} percent) brighter')
    for k, (c, p, s, _) in fits().items(): print(f'  {k}: chi2 {c:.1f} for {len(d)} nightly means, {len(p)} parameters;', ', '.join(f'{x:.2f}+-{z:.2f}' for x, z in zip(p, s)))
    print('  nightly means (days, filter, percent brighter, error):'); [print(f'   {x[0]:6.2f} {"r" if x[1] == 0 else "g"} {100*x[2]:6.1f} {100*err[int(x[1])]:.1f}') for x in a[a[:, 0] < 10]]
    # energy: whole star, constant radius (0.0126 suns), black body, 10,956 K when quiet
    T0, Tg = 10956., np.arange(10956., 40000, 5); L0 = 4*np.pi*(.0126*6.957e10)**2*5.6704e-5*T0**4; pl = lambda w, T: 1/(np.exp(1.4388e7/w/T) - 1)
    lum = lambda x, w: L0*((Tg[np.argmin(np.abs(pl(w, Tg)/pl(w, T0) - 1 - x))]/T0)**4 - 1); print(f'quiet luminosity {L0:.1e} erg/s')
    for b, w in (('g', 475), ('r', 640)):
        k = n & (f == b); s = np.argsort(t[k]); x1, l1 = t[k][s] - T1, [lum(v, w) for v in ex[k][s]]; night = np.trapezoid(l1, x1)*86400
        j = (a[:, 1] == (b == 'g')) & (a[:, 0] < 8.5) & (a[:, 2] > 0); xn, ln = np.r_[x1[-1], a[j, 0]], np.r_[l1[-1], [lum(v, w) for v in a[j, 2]]]
        z = np.geomspace(xn[0], xn[-1], 4000); E = np.exp(np.interp(np.log(z), np.log(xn), np.log(ln))); late = z >= a[j, 0][0]
        tail, gp = np.trapezoid(np.where(late, E, 0), z)*86400, np.trapezoid(np.where(late, 0, E), z)*86400
        print(f'  from {b}: first night {night:.1e}, unobserved gap up to the next night {gp:.1e} (interpolated), later nights {tail:.1e}, total {night + gp + tail:.1e} erg')
