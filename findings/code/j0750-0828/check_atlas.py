"""J0750-0828 in ATLAS, added after the entry was posted. atlas.csv: change in flux on difference images, level per filter and 120 days removed, barycentric times.
(1) Is the pulse there at the time predicted by Gaia, ZTF and Pan-STARRS1 (lengthening model, fitted without ATLAS)?
(2) Steady or changing period: the first three surveys, ATLAS alone, and all four together.
Run: uv run --with numpy,pandas,scipy python check_atlas.py   (about a minute)"""
import sys, numpy as np, pandas as pd
sys.argv = ['x', 'epochs.csv']; import check_pulse as C
from scipy.optimize import minimize
D = pd.read_csv('atlas.csv'); T0 = C.T0; OLD = C.bands(); NEW = [('ATLAS', k, g.mjd_tdb.values - T0, -g.flux_change_uJy.values, g.weight.values / g.weight.sum()) for k, g in D.groupby('filter')]; PH = C.PH
def total(f, fd, L, ph=PH):          # strength for every phase; one phase for all bands, own size per band
    tot = np.zeros(len(ph))
    for _, _, t, y, w in L:
        E = np.exp(-2j*np.pi*(f*t + .5*fd*t*t)); y = y - (w*y).sum(); yy = (w*y*y).sum(); c, c2, cy = (w*E).sum(), (w*E*E).sum(), (w*y*E).sum(); n = (cy*ph).real; d = .5 + .5*(c2*ph**2).real - (c*ph).real**2; tot -= len(t)*np.log(1 - np.where(n < 0, n*n/d/yy, 0))
    return tot
def neg(p, L): return -total(C.F0 + p[0]*1e-5, p[1]*1e-8 if len(p) > 1 else 0, L, np.exp(2j*np.pi*np.arange(240)/240)).max()
def best(L, change):
    S = [[f] for f in np.arange(-20, 24, 1.5)] if not change else [[f, d] for f in np.arange(-20, 24, 1.5) for d in range(-16, 3, 3)]; S = sorted(S, key=lambda p: neg(p, L))[:4]
    return min((minimize(neg, p, args=(L,), method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-2)) for p in S), key=lambda r: r.fun)
def error(x, L):                     # range in which the strength drops by 1, the other parameter left free
    d = np.arange(-3, 3.01, .25); v = np.array([minimize(lambda q: neg([q[0], x.x[1] + e], L), [x.x[0]], method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-2)).fun for e in d]); return 1/np.sqrt(np.polyfit(d, v, 2)[0])
R = {}
for name, L in (('Gaia, ZTF, Pan-STARRS1', OLD), ('ATLAS alone', NEW), ('all four', OLD + NEW), ('all but Pan-STARRS1', [b for b in OLD if b[0] != 'PS1'] + NEW)):
    a, b = best(L, 0), best(L, 1); f = C.F0 + b.x[0]*1e-5; R[name] = (f, b.x[1]*1e-8); print(f'{name:24s} steady {-a.fun:6.0f}  changing {-b.fun:6.0f}  period on 2018-03-23 {86400/f:.4f} s, change {-b.x[1]*1e-8/f**2*1e12:+.1f} +- {error(b, L)*1e-8/f**2*1e12:.1f} x 10^-12 s per s', flush=True)
f, fd = R['Gaia, ZTF, Pan-STARRS1']; g = np.exp(2j*np.pi*np.arange(720)/720); p = total(f, fd, OLD, g).argmax()/720; t, y, w = D.mjd_tdb.values - T0, D.flux_change_uJy.values, D.weight.values
def size(f, p): c = np.cos(2*np.pi*(f*t + .5*fd*t*t - p)); c = c - np.average(c, weights=w); s = (w*c*c).sum(); a = (w*c*y).sum()/s; r = y - np.average(y, weights=w) - a*c; return a, np.sqrt((w*r*r).sum()/len(r)/s)
a, e = size(f, p); rng = np.random.default_rng(1); q = [np.divide(*size(f + rng.uniform(-9, 9), rng.random())) for _ in range(2000)]
print(f'ATLAS at the predicted time: {a:.1f} +- {e:.1f} microjansky, {a/e:.0f} sigma; highest of 2,000 random periods and times {max(q):.0f} sigma')
