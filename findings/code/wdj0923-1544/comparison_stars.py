"""Control: the same line-strength measures (methods A and B of measure_lines.py) in the same four exposures of 2012 for every star of plate 5310 with hydrogen lines and enough signal,
and the raw counts beside the lines. Needs the public SDSS DR17 full spectra spec-5310-55983-FFFF.fits (not attached).
Writes comparison_stars.csv (fibre 560 is WDJ0923+1544) and comparison_summary.json.
usage: uv run --with numpy,scipy,astropy python comparison_stars.py FOLDER"""
import sys, glob, csv, json, numpy as np
from astropy.io import fits
from scipy.optimize import least_squares
LN = dict(Ha=6564.6, Hb=4862.7, Hg=4341.7, Hd=4102.9); H = 150.; out = []; cnt = {}
def shape(p, x): return p[0]*np.exp(-.5*(x/p[1])**2) + p[2]*np.exp(-.5*(x/p[3])**2)
def poly(x): return np.c_[np.ones(len(x)), x/H, (x/H)**2]
def template(w, f, iv, l0):
    x = w - l0; m = (abs(x) <= H) & (iv > 0); W = iv[m]**.5
    def res(p): A = poly(x[m])*(1 - shape(p, x[m]))[:, None]; return (f[m] - A @ np.linalg.lstsq(A*W[:, None], f[m]*W, rcond=None)[0])*W
    return min((least_squares(res, p, bounds=([0, 2, 0, 8], [1, 15, 1, 70])) for p in ([.2, 5, .1, 30], [.1, 8, .2, 50], [.3, 4, .05, 15])), key=lambda r: r.cost).x
def strength(o, lines, T, z):
    s = 1.
    for _ in range(12):
        N = D = 0.
        for n in lines:
            w, f, iv = o['R' if n == 'Ha' else 'B']; x = w - LN[n]*(1 + z); m = (abs(x) <= H) & (iv > 0); x = x[m]; W = iv[m]**.5; q = shape(T[n], x); A0 = poly(x)*(1 - s*q)[:, None]
            c = np.linalg.lstsq(A0*W[:, None], f[m]*W, rcond=None)[0]; k = poly(x) @ c; A = np.c_[A0, -k*q]*W[:, None]; C = np.linalg.inv(A.T @ A); d = C @ (A.T @ ((f[m] - k*(1 - s*q))*W)); N += d[3]/C[3, 3]; D += 1/C[3, 3]
        s += N/D
    return s, D**-.5
def summary(v): v = np.array(v); w = 1/v[:, 1]**2; m = (w*v[:, 0]).sum()/w.sum(); u = w[[0, 2, 3]]; r = (u*v[[0, 2, 3], 0]).sum()/u.sum(); return (w*(v[:, 0] - m)**2).sum(), v[1, 0]/r, np.hypot(v[1, 1]/r, v[1, 0]/r*u.sum()**-.5/r)
# method B: all blue lines and one smooth continuum (order 5); shape from exposures 1, 3 and 4, never the one being measured
C0 = [3890.2, 3971.2, 4102.9, 4341.7, 4862.7]; HW = [18, 28, 60, 85, 110]; G = np.arange(3850, 5301, 4.); XB = (G[1:] + G[:-1])/2; U = (XB - XB.mean())/(np.ptp(XB)/2); FREE = np.all([abs(XB - c) > h for c, h in zip(C0, HW)], 0)
def binned(o): w, f, iv = o['B']; k = np.digitize(w, G) - 1; g = (k >= 0) & (k < len(XB)) & (iv > 0); b = np.bincount(k[g], iv[g], len(XB)); return np.bincount(k[g], f[g]*iv[g], len(XB))/np.maximum(b, 1e-12), b
def strengthB(Y, j, o=5):
    n = d = 0.
    for i in (0, 2, 3):
        if i == j: continue
        y, iv = Y[i]; m = FREE & (iv > 0); c = np.polyval(np.polyfit(U[m], y[m], o, w=iv[m]**.5), U); n = n + y*c*iv; d = d + iv*c*c
    T = np.convolve(n/np.maximum(d, 1e-12) - 1, [.25, .5, .25], 'same'); T[FREE] = 0; y, iv = Y[j]; m = iv > 0; V = np.polynomial.chebyshev.chebvander(U, o); A = np.arange(-.3, 2.01, .02); L = []
    for a in A: M = V*(1 + a*T)[:, None]*iv[:, None]**.5; r = y*iv**.5; L.append(((r[m] - M[m] @ np.linalg.lstsq(M[m], r[m], rcond=None)[0])**2).sum())
    L = np.array(L); k = min(max(L.argmin(), 3), len(A) - 4); p = np.polyfit(A[k-3:k+4], L[k-3:k+4], 2); return -p[1]/2/p[0], p[0]**-.5*max(1, L.min()/(m.sum() - o - 2))**.5
for F in sorted(glob.glob(sys.argv[1].rstrip('/') + '/spec-5310-55983-*.fits')):
    h = fits.open(F); s = h[2].data; z = float(s['Z'][0]); fib = int(F[-9:-5]); c = h[1].data; T = {n: template(10**c['loglam'].astype(float), c['flux'].astype(float), c['ivar'].astype(float), l*(1 + z)) for n, l in LN.items()}; X = {}; K = {}
    for x in h[4:]: a = x.name.split('-'); d = x.data; w = 10**d['loglam'].astype(float); X.setdefault(int(a[1]), {})[a[0][0]] = (w, d['flux'].astype(float), d['ivar'].astype(float)); lo, hi = (4450, 4800) if a[0][0] == 'B' else (6700, 7200); g = (w > lo) & (w < hi) & (d['ivar'] > 0); K[int(a[1]), a[0][0]] = np.median(d['flux'][g].astype(float)/d['calib'][g])
    E = sorted(X); b = [strength(X[e], ['Hb', 'Hg', 'Hd'], T, z) for e in E]; a = [strength(X[e], ['Ha'], T, z) for e in E]; Y = [binned(X[e]) for e in E]; B5 = [strengthB(Y, j) for j in range(4)]; cB, rB, eB = summary(B5); cb, rb, eb = summary(b); ca, ra, ea = summary(a); cnt[fib] = np.array([[K[e, q] for e in E] for q in 'BR'])
    out.append([fib, s['SUBCLASS'][0].strip(), round(float(s['SN_MEDIAN_ALL'][0]), 1)] + [round(float(q), 3) for p in b for q in p] + [round(cb, 1), round(rb, 3), round(eb, 3)] + [round(float(q), 3) for p in a for q in p] + [round(ca, 1)] + [round(float(q), 3) for p in B5 for q in p] + [round(cB, 1), round(rB, 3), round(eB, 3)] + [round(float(v/c.mean()), 3) for c in cnt[fib] for v in c])
with open('comparison_stars.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow('fibre sdss_class sn blue1 e1 blue2 e2 blue3 e3 blue4 e4 chi2_blue second_over_others error ha1 eha1 ha2 eha2 ha3 eha3 ha4 eha4 chi2_ha B1 eB1 B2 eB2 B3 eB3 B4 eB4 chi2_B B_second_over_others B_error counts_blue1 counts_blue2 counts_blue3 counts_blue4 counts_red1 counts_red2 counts_red3 counts_red4'.split()); w.writerows(out)
O = [r for r in out if r[0] != 560]; me = [r for r in out if r[0] == 560][0]; J = {}
J['comparison_stars'] = len(O); J['on_the_same_spectrograph'] = sum(r[0] > 500 for r in O); J['classes'] = {k: sum(r[1][:len(k)] == k for r in O) for k in ('WD', 'A', 'F', 'G')}
for n, c, q in (('A_blue', 11, 12), ('A_Halpha', 22, None), ('B_blue', 31, 32)):
    v = sorted(((r[c], r[0]) for r in O), reverse=True); J[n] = dict(chi2_this_star=me[c], chi2_largest_comparison=v[0][0], fibre_of_it=v[0][1], mean_chi2_per_dof=round(np.mean([a for a, _ in v])/3, 2))
    if q: x = np.array([r[q] for r in O]); J[n].update(second_over_others_this_star=me[q], comparison_mean=round(x.mean(), 3), comparison_scatter=round(x.std(ddof=1), 3), comparison_range=[x.min(), x.max()], other_hot_white_dwarf_fibre_920=[r[q] for r in O if r[0] == 920][0])
same = [r[0] for r in O if r[0] > 500 and r[2] > 9]; q = lambda k: cnt[k]/cnt[k].mean(1, keepdims=True); md = np.median([q(k) for k in same], 0); r = q(560)/md
J['counts_beside_the_lines'] = dict(this_star_blue=q(560)[0].round(3).tolist(), this_star_red=q(560)[1].round(3).tolist(), median_of_stars=len(same), stars_blue=md[0].round(3).tolist(), stars_red=md[1].round(3).tolist(), this_star_over_stars_blue=r[0].round(3).tolist(), this_star_over_stars_red=r[1].round(3).tolist())
json.dump(J, open('comparison_summary.json', 'w'), indent=1, default=float); print(json.dumps(J, indent=1, default=float))
