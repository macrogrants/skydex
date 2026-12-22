"""WDJ1832+0856: which period near 353 s do Gaia DR4 and ZTF want? Usage: check_period.py epochs.csv
A wave with two humps per cycle (period P and P/2) is fitted, each survey on its own. Strength = twice the gain in log-likelihood over a constant star."""
import sys, numpy as np, pandas as pd
D = pd.read_csv(sys.argv[1], dtype={'set': str}); T0 = 58200.; DAY = 86400.

def load(s):
    B = []
    for b, g in D[D.survey == s].groupby('band'):
        y = (g.mag - g.groupby(g['set'].fillna('')).mag.transform('median')).to_numpy(); sc = 1.4826*np.median(np.abs(y)); k = np.abs(y) < 5*sc
        w = 1/(g.err.to_numpy()[k]**2 + (.5*sc)**2); B.append((g.mjd_tdb.to_numpy()[k] - T0, y[k], w/w.sum()))
    return B

def strength(B, f, terms):
    tot = 0
    for t, y, w in B:
        X = np.column_stack([np.ones(len(t))] + [g(2*np.pi*k*f*t) for k in terms for g in (np.cos, np.sin)]); q = np.sqrt(w)
        r = y - X@np.linalg.lstsq(X*q[:, None], y*q, rcond=None)[0]; y0 = y - (w*y).sum(); tot += len(t)*np.log((w*y0*y0).sum()/(w*r*r).sum())
    return tot

def best(B, P, half, terms=(1, 2)):
    f = DAY/P; h = half/P*f; F = np.arange(f - h, f + h, 1.5e-5); s = np.array([strength(B, q, terms) for q in F])
    F = F[s.argmax()] + np.arange(-2e-5, 2e-5, 5e-7); s = np.array([strength(B, q, terms) for q in F]); return s.max(), DAY/F[s.argmax()]

if __name__ == '__main__':
    G, Z = load('Gaia'), load('ZTF'); P1, P0 = 352.734, 353.456
    for nm, B in (('Gaia', G), ('ZTF', Z)):
        a = best(B, P1, .006); b = best(B, P0, .02); print(f'{nm}: {sum(len(q[0]) for q in B)} points; strength {a[0]:.0f} at {a[1]:.4f} s; best within 0.02 s of the published 353.456 s: {b[0]:.0f} at {b[1]:.4f} s')
        F = np.arange(DAY/354.2, DAY/351.8, 3e-5); s = np.array([strength(B, q, (1, 2)) for q in F]); o = []
        for j in np.argsort(-s):
            if all(abs(F[j] - F[k]) > .1 for k in o): o.append(j)
            if len(o) == 4: break
        print('   strongest between 351.8 and 354.2 s:', '; '.join(f'{DAY/F[j]:.4f} s ({s[j]:.0f})' for j in o))
        g1 = strength(B, DAY/a[1], (2,)); print(f'   the half cycle alone gives {g1:.0f}; the difference between the two humps adds {a[0]-g1:.0f}')
    F = DAY/P1 + np.arange(-6e-4, 6e-4, 1e-6); s = np.array([strength(G + Z, q, (1, 2)) for q in F]); j = s.argmax(); ok = F[s > s.max() - 1]
    print(f'both surveys, one period: {DAY/F[j]:.6f} +- {(ok.max()-ok.min()+1e-6)/2*DAY/F[j]**2:.6f} s, half cycle {DAY/F[j]/2:.6f} s, strength {s.max():.0f}')
    P = DAY/F[j]; print(f'frequency of the half cycle {2*DAY/P:.5f} a day; published {2*DAY/P0:.5f} a day; difference {2*DAY/P-2*DAY/P0:.4f} a day')
    for a, b, n in ((2458959.475056, 2458983.431542, 5856), (2458959.475056, 2458985.477007, 6356)): print(f'shift between nights used in the discovery paper {b-a:.6f} d = {(b-a)*DAY/P0:.3f} cycles of {P0} s = {(b-a)*DAY/P:.3f} cycles of {P:.3f} s')
