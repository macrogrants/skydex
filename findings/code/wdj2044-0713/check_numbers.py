"""Recomputes the brightness numbers of the page, the slow-cycle test and the depths of the dips from the attached tables (a few seconds).
Run in this folder: uv run --with numpy --with pandas python check_numbers.py"""
import numpy as np, pandas as pd
def med(v): v = np.asarray(v, float); return np.median(v), 1.253 * 1.4826 * np.median(abs(v - np.median(v))) / len(v) ** .5
E = pd.read_csv('epochs.csv'); Z = pd.read_csv('ztf_nights.csv'); D = pd.read_csv('decam.csv'); N = pd.read_csv('ztf_ps1_neighbours.csv')
G = E[E.survey == 'Gaia']; a, b = med(G[G.yr < 2015.5].mag), med(G[G.yr > 2019].mag); print('Gaia G: %.3f +- %.3f before 2015.5, %.3f +- %.3f after 2019.0' % (*a, *b))
for y0 in (2016, 2017, 2018, 2019): q = D[(D['filter'] == 'r') & (D.yr // 1 == y0)]; print('DECam r %d: %.3f (mean of %d, single errors %.3f)' % (y0, q.mag.mean(), len(q), q.err.mean()))
for f in 'gr':
    p = med(E[(E.survey == 'Pan-STARRS') & (E.band == f)].mag); q = Z[Z.band == f]; L = {n: med(q[(q.yr >= s) & (q.yr < e)].mag) for n, s, e in (('2018', 2018, 2019), ('2023-25', 2023, 2026), ('2023-24', 2023, 2025), ('2025', 2025, 2026))}
    n = N[N.band == f].ztf_minus_ps1; dif = lambda x, y: (L[x][0] - L[y][0], np.hypot(L[x][1], L[y][1]))
    print('%s: Pan-STARRS %.3f +- %.3f; ZTF 2018 to 2023-25 %+.3f +- %.3f; ZTF 2023-25 minus Pan-STARRS %+.3f +- %.3f; 2025 minus 2023-24 %+.3f +- %.3f; %d neighbours, ZTF minus Pan-STARRS: median %+.3f, scatter %.3f'
          % (f, *p, *dif('2023-25', '2018'), L['2023-25'][0] - p[0], np.hypot(L['2023-25'][1], p[1]), *dif('2025', '2023-24'), len(n), n.median(), 1.4826 * np.median(abs(n - n.median()))))

# slow cycle: every survey and band has its own zero level, ZTF is tied to Pan-STARRS in g and r; the same change in all bands
R = [('G', r.yr, r.mag, r.err) for r in G.itertuples()] + [('P' + r.band, r.yr, r.mag, r.err) for r in E[(E.survey == 'Pan-STARRS') & E.band.isin(['g', 'r'])].itertuples()]
R += [('D' + r[1], r[2], r[3], r[4]) for r in D[D['filter'].isin(['g', 'r'])].itertuples()]
for (f, _), q in Z.groupby(['band', np.floor(Z.yr * 6)]):
    if len(q) > 3: R.append(('Z' + f, q.yr.mean(), q.mag.median(), 1.253 * q.mag.std() / len(q) ** .5))
B = sorted({r[0] for r in R}); lab = np.array([r[0] for r in R]); t, m, s = np.array([r[1:] for r in R]).T; X = np.array([(lab == k) * 1. for k in B]).T
def chi(cols, tie, floor):
    e = np.hypot(s, floor); A = np.c_[X, cols] / e[:, None]; y = m / e
    for k in 'gr': u = np.zeros(A.shape[1]); u[B.index('Z' + k)] = 1 / tie; u[B.index('P' + k)] = -1 / tie; A = np.vstack([A, u]); y = np.r_[y, 0]
    c = np.linalg.lstsq(A, y, rcond=None)[0]; return ((A @ c - y) ** 2).sum()
for tie, floor in ((.03, .012), (.03, .02), (.05, .012), (.02, .012)):
    P = np.exp(np.arange(np.log(8), np.log(300), .01)); c = np.array([chi(np.c_[np.cos(2 * np.pi * (t - 2015) / p), np.sin(2 * np.pi * (t - 2015) / p)], tie, floor) for p in P]); k = max(1, c.min() / (len(t) - len(B) - 3)); ok = P[c < c.min() + 9 * k]
    r = min(chi((1 / (1 + np.exp(-(t - t0) / w)))[:, None], tie, floor) for t0 in np.arange(2014, 2022, .25) for w in (.2, .4, .7, 1, 1.4, 1.8, 2.4, 3)); print('cycle (tie %.2f, floor %.3f mag): %.1f years, 3 sigma %.1f to %.1f; a single smooth rise is worse by %.1f in chi2' % (tie, floor, P[c.argmin()], ok.min(), ok.max(), (r - c.min()) / k))

T = pd.read_csv('dips.csv'); me, o = T[T.star == 'WDJ2044+0713'].iloc[0], T[T.star == 'other']
for g in (3, 5, 7):
    w = ('4250', '5500', '6350'); deep = np.array([o[f'd{k}_deg{g}'] <= me[f'd{k}_deg{g}'] for k in w]); print('dips, smooth curve of degree %d:' % g, ', '.join('%s A %.3f +- %.3f' % (k, me[f'd{k}_deg{g}'], me[f'e{k}_deg{g}']) for k in w), '; of %d other blue stars, as deep in each: %s, in all three: %d' % (len(o), deep.sum(1), deep.all(0).sum()))
w, f, v = np.loadtxt('spectrum.csv', delimiter=',', skiprows=1).T; l = 6564.6; c = (abs(w - l) > 40) & (abs(w - l) < 130) & (v > 0); p = np.polyfit(w[c] - l, f[c], 1, w=v[c] ** .5); k = (abs(w - l) < 12) & (v > 0); b = np.polyval(p, w[k] - l); dw = np.gradient(w)[k]
print('H-alpha emission within 12 A: equivalent width %.1f +- %.1f A' % ((((f[k] / b - 1) * dw).sum()), np.hypot(np.sqrt((dw ** 2 / b ** 2 / v[k]).sum()), 24 / np.sqrt(v[c].sum()) / b.mean()) * 1.3))
