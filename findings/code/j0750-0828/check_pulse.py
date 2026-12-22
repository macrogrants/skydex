"""J0750-0828: one 13.78-minute wave with a common phase through Pan-STARRS1, Gaia DR4 and ZTF; steady against steadily changing period, each survey left out once,
and a shuffle test. Usage: check_pulse.py epochs.csv [number of shuffles, default 20]. Strength = twice the gain in log-likelihood over a constant star."""
import sys, numpy as np, pandas as pd
D = pd.read_csv(sys.argv[1], dtype={'set': str}); NS = int(sys.argv[2]) if len(sys.argv) > 2 else 20; T0 = 58200.; F0 = 104.52374
F = F0 + np.arange(-2.0e-4, 2.4e-4, 5e-6); FD = np.linspace(-3e-7, 3e-7, 121); Z = 60; PH = np.exp(2j*np.pi*np.arange(48)/48)

def bands(use=('PS1', 'Gaia', 'ZTF')):
    o = []; D['k'] = np.where(D.survey == 'PS1', 'all', D.band)
    for (s, k), g in D[~D.band.isin(['BP', 'RP'])].groupby(['survey', 'k']):
        if s not in use: continue
        key = g.band + g['set'].fillna(''); g = g[g.groupby(key).mag.transform('size') >= 4]; key = g.band + g['set'].fillna('')
        y = (g.mag - g.groupby(key).mag.transform('median')).to_numpy(); m = np.abs(y) < (1.5 if s == 'PS1' else 3); y = y[m]; w = 1/(g.err.to_numpy()[m]**2 + (.5*1.4826*np.median(np.abs(y)))**2)
        o.append((s, k, g.mjd_tdb.to_numpy()[m] - T0, y, w/w.sum()))
    return o

def fmap(B):                       # strength for every frequency and rate of change; one phase, own amplitude per band
    tot = np.zeros((len(FD), len(F), len(PH)))
    for s, b, t, y, w in B:
        y = y - (w*y).sum(); yy = (w*y*y).sum(); A = np.exp(-2j*np.pi*np.outer(FD, .5*t*t)); E = np.exp(-2j*np.pi*np.outer(F, t))
        c = (A*w)@E.T; c2 = (A*A*w)@(E*E).T; cy = (A*w*y)@E.T
        num = (cy[..., None]*PH).real; den = .5 + .5*(c2[..., None]*PH**2).real - (c[..., None]*PH).real**2; tot -= len(t)*np.log(1 - np.where(num < 0, num*num/den/yy, 0))
    return tot.max(-1)

def summary(M):
    i, j = np.unravel_index(M.argmax(), M.shape); g = lambda x, p: (np.average(x, weights=np.exp((p - p.max())/2)), np.sqrt(np.average((x - np.average(x, weights=np.exp((p - p.max())/2)))**2, weights=np.exp((p - p.max())/2))))
    return M[Z].max(), M.max(), i, j, (g(-FD/F0**2, M.max(1)), g(86400/F, M.max(0)))

if __name__ == '__main__':
    B = bands()
    for nm, use in (('all three', ('PS1', 'Gaia', 'ZTF')), ('without Pan-STARRS', ('Gaia', 'ZTF')), ('without Gaia', ('PS1', 'ZTF')), ('without ZTF', ('PS1', 'Gaia')), ('ZTF alone', ('ZTF',))):
        M = fmap(bands(use)); a, b, i, j, ok = summary(M)
        print(f'{nm:20s} steady {a:6.1f} ({86400/F[M[Z].argmax()]:.4f} s)  changing {b:6.1f}  extra {b-a:5.1f}  period change {ok[0][0]:+.1e} +- {ok[0][1]:.1e} s per s, period on 2018-03-23 {ok[1][0]:.5f} +- {ok[1][1]:.5f} s')
        if nm == 'all three': real, f1, fd1, fs = b - a, F[j], FD[i], F[M[Z].argmax()]
    ph = lambda t, f, fd: 2*np.pi*(f*t + .5*fd*t*t)
    # shuffle test: strictly steady wave plus the real residuals in random order
    mod = []; rng = np.random.default_rng(3); tot = 0
    for s, b, t, y, w in B:
        r = []
        for p in PH: c = -np.cos(ph(t, fs, 0) - np.angle(p)); c = c - (w*c).sum(); y1 = y - (w*y).sum(); a = max((w*c*y1).sum()/(w*c*c).sum(), 0); r.append((-len(t)*np.log((w*(y1 - a*c)**2).sum()), a*c, y1 - a*c))
        tot = tot + np.array([q[0] for q in r]); mod.append(r)
    k = tot.argmax(); X = []
    for _ in range(NS): S = [(s, b, t, r[k][1] + rng.permutation(r[k][2]), w) for (s, b, t, y, w), r in zip(B, mod)]; a, b_, *_ = summary(fmap(S)); X.append(b_ - a)
    print(f'shuffle test: extra strength of the changing period, real {real:.1f}; {NS} shuffled steady waves: largest {max(X):.1f}')
    for s, b, t, y, w in B:
        q = ph(t, f1, fd1); A = np.column_stack([np.ones(len(t)), np.cos(q), np.sin(q)]); W = np.sqrt(w)[:, None]; c = np.linalg.lstsq(A*W, y*W[:, 0], rcond=None)[0]; r = y - A@c; C = np.linalg.inv((A*W).T@(A*W))*(w*r*r).sum()/(len(t) - 3)
        print(f'   {s} {b}: {len(t)} points, half amplitude {np.hypot(*c[1:]):.2f} +- {np.sqrt((C[1,1]+C[2,2])/2):.2f} mag')
