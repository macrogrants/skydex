"""Rebuilds the numbers of the entry from spectrum.csv, exposures.csv and comparison.csv; writes numbers.json. About 1 minute.
Method: the spectrum is modelled as a smooth curve (spline, knots every 150 A) times (1 - A x depth of a comparison star moved to velocity v). A and the curve are free.
"Strength" is A divided by its error, in sigma; its square is the gain in chi-square over a spectrum without lines."""
import json, numpy as np
from scipy.interpolate import BSpline
C = 299792.458; V = np.arange(-3000, 3001, 25); rng = np.random.default_rng(1); OUT = {}
S = np.genfromtxt('spectrum.csv', delimiter=',', names=True); E = np.genfromtxt('exposures.csv', delimiter=',', names=True); T = np.genfromtxt('comparison.csv', delimiter=',', names=True, deletechars='')
LT = np.log(T['wavelength_vac_A']); NAMES = T.dtype.names[1:]; SURV, HOT = NAMES[:2], NAMES[2:]

def mean(tab, keys):                        # weighted mean of several columns
    y = np.array([tab['flux_' + k] for k in keys]); i = np.array([tab['err_' + k] for k in keys])**-2.; ok = np.isfinite(y) & np.isfinite(i); y, i = np.where(ok, y, 0), np.where(ok, i, 0)
    I = i.sum(0); return tab['wavelength_vac_A'], (y*i).sum(0)/np.maximum(I, 1e-30), I

class Fit:
    def __init__(s, w, y, i, lo=3780, hi=7300, step=150):
        m = (w > lo) & (w < hi) & (i > 0)
        for a, b in ((5570, 5590), (5885, 5900), (6295, 6305), (6360, 6368)): m &= ~((w > a) & (w < b))   # bright sky lines
        w, y, e = w[m], y[m], np.sqrt(i[m]); n = int((hi - lo)/step); B = BSpline.design_matrix(w, np.r_[[lo]*3, np.linspace(lo, hi, n + 1), [hi]*3], 3).toarray(); k = np.ones(len(w), bool)
        for _ in range(3): q = np.linalg.lstsq(B[k]*e[k, None], y[k]*e[k], rcond=None)[0]; k = np.abs((y - B@q)*e) < 5
        s.w, e, B, y = w[k], e[k], B[k], y[k]; s.c = (B@q)*e; s.Q = np.linalg.qr(B*e[:, None])[0]; s.r = s.clean(y*e); s.y, s.e, s.cont = y, e, B@q
    def clean(s, x): return x - s.Q@(s.Q.T@x)
    def col(s, d): return s.clean(-d*s.c)   # what a fractional depth d (per pixel) does to the data
    def star(s, name, v): return s.col(np.interp(np.log(s.w) - np.log1p(v/C), LT, T[name], left=0, right=0))
    def scan(s, name, vv=V, tmpl=None): q = [s.star(name, v) for v in vv]; return np.array([x@s.r/np.sqrt(x@x) for x in q])
    def line(s, ls, v, width): return s.col(sum(np.exp(-.5*((s.w/l/(1 + v/C) - 1)*C/width)**2) for l in ls))   # one or more Gaussian lines of equal depth
    def balmer(s, v, width): return s.col(sum(a*np.exp(-.5*((s.w/l/(1 + v/C) - 1)*C/width)**2) for l, a in ((6564.6, .7), (4862.7, 1), (4341.7, 1), (4102.9, .95), (3971.2, .8), (3890.2, .6))))
    def hydrogen(s, vmax): return max((round(float(x@s.r/np.sqrt(x@x)), 1), v, k) for k in (400, 700, 1200, 2000, 3000) for v in range(-vmax, vmax + 1, 100) for x in [s.balmer(v, k)])
    def solve(s, cols): A = np.array(cols).T; N = np.linalg.inv(A.T@A); p = N@(A.T@s.r); return p, np.sqrt(np.diag(N)), p@(A.T@s.r)
def peak(F, name, vv=V): z = F.scan(name, vv); j = z.argmax(); return z[j], int(vv[j])

if __name__ == '__main__':
    M = Fit(*mean(S, ('60227', '60229'))); N = [Fit(*mean(S, (k,))) for k in ('60227', '60229')]; X = [Fit(*mean(E, (k,))) for k in ('60227a', '60227b', '60229a', '60229b')]; NEAR = V[np.abs(V) <= 300]
    print('1. Comparison stars moved to any velocity: strength (sigma) at best velocity (km/s) | same star within 300 km/s of zero | the two nights alone'); BEST = {}
    for n in NAMES:
        z, v = peak(M, n); BEST[n] = v; a = [peak(f, n) for f in N]; OUT['match ' + n] = dict(sigma=round(z, 1), v=v, near_zero=round(M.scan(n, NEAR).max(), 1), nights=[(round(p, 1), q) for p, q in a]); print('  %-22s %5.1f at %+5d | %4.1f | %.1f at %+d, %.1f at %+d' % (n, z, v, OUT['match ' + n]['near_zero'], *a[0], *a[1]))
    near = np.arange(700, 1701, 25); print('   four exposures, survivor model:', [('%.1f' % z, v) for z, v in (peak(x, SURV[1], near) for x in X)])
    OUT['exposures'] = [(round(z, 1), v) for z, v in (peak(x, SURV[1], near) for x in X)]
    print('2. Survivor and hot carbon white dwarf fitted together: share of each')
    for a in SURV:
        for b in HOT: p, e, g = M.solve([M.star(a, BEST[a]), M.star(b, BEST[b])]); OUT[f'together {a} + {b}'] = [round(x, 2) for x in (p[0], e[0], p[1], e[1])]; print('  %-20s %.2f +- %.2f   %s %.2f +- %.2f' % (a, p[0], e[0], b, p[1], e[1]))
    print('3. Control: known stars made as faint and noisy as the target, moved to +1,175 km/s, same measurement (12 draws, median; own spectrum left out)\n   gain of the survivor (model; observed) over the best hot carbon star in chi-square, range of the draws for the model')
    near = np.arange(900, 1451, 25)
    def contest(F, skip=''):
        z = {n: peak(F, n, near)[0] for n in NAMES if n != skip}; h = max(z[n] for n in HOT if n != skip)**2; return z[SURV[1]]**2 - h, (z[SURV[0]]**2 - h if SURV[0] in z else np.nan)
    t = contest(M); print('  %-22s %+5.0f; %+.0f' % ('TARGET', *t)); OUT['contest target'] = [round(x) for x in t]
    for n in (SURV[0],) + HOT:
        R = []
        for _ in range(12):
            w, y, i = mean(S, ('60227', '60229')); c = np.interp(w, M.w, M.cont); d = np.interp(np.log(w) - np.log1p(1175/C), LT, T[n], left=0, right=0); R.append(contest(Fit(w, np.where(i > 0, c*(1 - d) + rng.normal(size=len(w))/np.sqrt(np.maximum(i, 1e-9)), 0), i), n))
        R = np.array(R); OUT['contest ' + n] = [round(np.median(R[:, 0])), round(R[:, 0].min()), round(R[:, 0].max())]; print('  %-22s %+5.0f (%+.0f to %+.0f)%s' % (n, np.median(R[:, 0]), R[:, 0].min(), R[:, 0].max(), '' if n == SURV[0] else '; %+.0f (%+.0f to %+.0f)' % (np.median(R[:, 1]), R[:, 1].min(), R[:, 1].max())))
    print('4. Hydrogen and neutral helium: central depth of a line 180 and 1,000 km/s wide (sigma of a Gaussian; white dwarf hydrogen lines are broad), carbon lines taken out with the survivor model; at the star\'s velocity | at rest')
    for n, l in (('H-alpha', 6564.6), ('H-beta', 4862.7), ('H-gamma', 4341.7), ('H-delta', 4102.9), ('He I 4472', 4472.7), ('He I 5877', 5877.3)):
        for s in (180, 1000): r = [M.solve([M.star(SURV[1], 1175), M.line((l,), v, s)]) for v in (1175, 0)]; OUT[f'depth {n}, width {s}'] = q = [round(x, 2) for k in r for x in (k[0][1], k[1][1])]; print('  %-10s %4d  %+.2f +- %.2f | %+.2f +- %.2f' % (n, s, *q))
    OUT['hydrogen comb'] = h = M.hydrogen(3000); print('   all Balmer lines together: at most %.1f sigma, at any velocity and width (best %+d km/s, width %d)' % h)
    print('5. Ordinary velocity but a magnetic field? Hot carbon stars, lines split in three (and moved to the blue by the quadratic effect), 0 to 150 MG'); W = np.exp(LT); b = {'near': (0,), 'any': (0,)}
    for n in ('J0818+0102', 'J1104+2035', 'J2302+0045'):
        f = lambda s: np.interp(W - s, W, T[n], left=0, right=0)
        for B in (0, .5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 22, 27, 33, 40, 50, 60, 75, 90, 110, 130, 150):
            for mid in ((1,) if B == 0 else (0, 1/3, 2/3)):
                for q in ((0,) if B == 0 else (0, 1, 5)):
                    s, k = 4.67e-7*W**2*B, q*1.49e-21*W**2*(B*1e6)**2; T[n], keep = mid*f(-k) + (1 - mid)/2*(f(s - k) + f(-s - k)), T[n].copy(); vv = np.arange(-500, 1501, 50); z = M.scan(n, vv); T[n] = keep
                    for key, m in (('near', np.abs(vv) <= 500), ('any', vv > 500)): j = np.where(m)[0][z[m].argmax()]; b[key] = max(b[key], (round(float(z[j]), 1), int(vv[j]), n, B))
    print('   best within 500 km/s of zero: %s | best at +550 to +1,500: %s' % (b['near'], b['any'])); OUT['magnetic'] = b
    print('6. Speed through the Galaxy (km/s) for the distance (kpc); Gaia DR4 position and proper motion')
    G = np.array([[-.0548755604, -.8734370902, -.4838350155], [.4941094279, -.4448296300, .7469822445], [-.8676661490, -.1980763734, .4559837762]]); a, d = np.radians([35.20994, -61.56228]); u = np.array([np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)])
    pm = 40.697*np.array([-np.sin(a), np.cos(a), 0]) + 68.685*np.array([-np.sin(d)*np.cos(a), -np.sin(d)*np.sin(a), np.cos(d)]); speed = lambda rv, D: np.linalg.norm(G@(rv*u + 4.74047*D*pm) + [12.9, 245.6, 7.78]); D = (.1, .3, .5, 1, 2, 3, 4)
    for rv in (1000, 1100, 1200, 1300): OUT['speed at %d km/s' % rv] = {str(x): round(speed(rv, x)) for x in D}; print('   velocity +%d:' % rv, OUT['speed at %d km/s' % rv], '| lowest at any distance: %.0f' % min(speed(rv, x) for x in np.arange(.02, 10, .01)))
    lim = next(v for v in range(0, 2000, 10) if min(speed(v, x) for x in np.arange(.02, 10, .02)) > 610); OUT['unbound at any distance above, km/s'] = lim; print('   faster than 610 km/s at any distance if the star recedes at %d km/s or more' % lim)
    P = 2.1/(1.0361e-7*1200**3)*1440; OUT['longest orbit, min'] = round(P, 1); print('7. Longest orbit that gives a very light star 1,200 km/s around a companion of 2.1 solar masses: %.1f minutes (one exposure: 15 minutes)' % P)
    print('8. Groups of ionised carbon lines, each fitted alone at +1,175 km/s, 180 km/s wide: depth in the mean spectrum | in each night'); W = np.exp(LT)
    for q in ((3921,), (4268.4,), (4375.3,), (4412.8,), (4620.5,), (5035,), (5146.6,), (5335, 5343.9), (5649.6, 5664)):
        r = [F.solve([F.line(q, 1175, 180)]) for F in (M, *N)]; OUT['C II %d' % q[0]] = r = [round(x, 2) for p in r for x in (p[0][0], p[1][0])]; print('  %d: %.2f +- %.2f | %.2f +- %.2f, %.2f +- %.2f' % (q[0], *r))
    json.dump(OUT, open('numbers.json', 'w'), indent=1, default=float)
