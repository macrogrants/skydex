"""Hydrogen in a strong magnetic field against the SDSS spectrum of WDJ2043+0705 (a minute or two, about 200 MB).
Run in this folder: uv run --with numpy python fit_field.py
Model: a dipole, centred or shifted along its axis, seen from four angles; each patch of the visible face has its own field and its own
hydrogen lines (hydrogen_lines.csv, computed here by diagonalising the hydrogen atom in a uniform field); the sum is multiplied by a smooth curve.
"dipole" is the polar field the dipole would have if it were centred. "face" is the field averaged over the visible half of the star.
Control: the star's own dips, shifted in wavelength or mirrored, go through the same fit."""
import csv, json, sys, numpy as np
rows = list(csv.DictReader(open('hydrogen_lines.csv')))
edges = np.arange(3800., 9216., 15.); C = (edges[1:] + edges[:-1]) / 2; KT = 15000 / 11604.5; SIG = 18.

def opacity():
    g = np.array(sorted({float(r['field_MG']) for r in rows})); i = {b: k for k, b in enumerate(g)}; L = {}
    for r in rows:
        L.setdefault((r['lower'], int(r['dm']), int(r['upper'])), {})[i[float(r['field_MG'])]] = (float(r['wave_A']), float(r['f']) * np.exp(-float(r['lower_eV']) / KT))
    para, perp = np.zeros((2, len(g), len(C)))
    for (low, dm, up), d in L.items():
        for k, (w, f) in d.items():
            w2, f2 = d.get(k + 1, (w, f))
            for u in (0, .25, .5, .75):                       # lines move between two field steps: spread them
                x = f + u * (f2 - f); y = w + u * (w2 - w)
                if 3700 < y < 9300: (para if dm == 0 else perp)[k] += .25 * x / SIG * np.exp(-.5 * ((C - y) / SIG) ** 2)
    return g, para, perp

def face(inc, off, nr=16, nph=24):
    """relative field, sin^2 of its angle to the line of sight, and weight (limb darkening) for equal areas of the visible disc"""
    mu, ph = [x.ravel() for x in np.meshgrid(np.sqrt((np.arange(nr) + .5) / nr), (np.arange(nph) + .5) * 2 * np.pi / nph, indexing='ij')]
    s = np.sqrt(1 - mu ** 2); X = np.c_[s * np.cos(ph), s * np.sin(ph), mu]; a = np.radians(inc); m = np.array([np.sin(a), 0, np.cos(a)])
    Y = X - off * m; r = np.linalg.norm(Y, axis=1); n = Y / r[:, None]; F = (3 * (n @ m)[:, None] * n - m) / (2 * r[:, None] ** 3); b = np.linalg.norm(F, axis=1)
    w = .6 + .4 * mu; return b, 1 - (F[:, 2] / b) ** 2, w / w.sum()

INC = (10, 35, 60, 85); OFF = (-.6, -.5, -.45, -.3, -.15, 0, .15, .3, .45, .5, .6); BD = np.exp(np.arange(np.log(60), np.log(1000), .025)); STR = (15, 60, 250, 1000)
def models():
    g, para, perp = opacity(); step = np.log(g[-1] / g[0]) / (len(g) - 1); M = []; P = []
    for inc in INC:
        for off in OFF:
            b, s2, w = face(inc, off); mean = b @ w
            for B in BD:
                k = np.clip(np.round(np.log(b * B / g[0]) / step).astype(int), 0, len(g) - 1); kap = para[k] * s2[:, None] + perp[k] * (2 - s2[:, None]) / 2
                for A in STR: M.append((w @ (1 / (1 + A * kap)) - 1).astype(np.float32)); P.append((B, inc, off, A, mean * B, b.min() * B, b.max() * B))
    return np.array(M), np.array(P)

def spectrum():
    d = np.loadtxt('spectrum.csv', delimiter=',', skiprows=1); w, y, v = d.T; v = v.copy()
    for a, b in ((5567, 5589), (5885, 5901), (6296, 6305), (6359, 6369), (6862, 6925), (7592, 7695)): v[(w > a) & (w < b)] = 0      # night sky and air
    q = (w / 5500) ** -2.5; y = y / q; v = v * q * q; k = np.digitize(w, edges) - 1; ok = (k >= 0) & (k < len(C))
    s = np.bincount(k[ok], v[ok], len(C)); return np.bincount(k[ok], (v * y)[ok], len(C)) / np.where(s > 0, s, 1), s

def fit(M, y, v, lims=(3830, 9000), deg=5):
    """chi2 of the smooth curve alone, chi2 of every model with free depth (0 to 1), depths, bins, smooth curve"""
    ok = (v > 0) & (C > lims[0]) & (C < lims[1]); x = (C - np.mean(lims)) / (np.ptp(lims) / 2); V = np.polynomial.chebyshev.chebvander(x, deg); s = np.sqrt(v[ok])
    Q, R = np.linalg.qr(V[ok] * s[:, None]); d = y[ok] * s; b = Q @ (Q.T @ d); r = d - b; T = M[:, ok] * b.astype(np.float32); T -= (T @ Q.astype(np.float32)) @ Q.T.astype(np.float32)
    n = np.maximum((T * T).sum(1), 1e-9); p = T @ r.astype(np.float32); a = np.clip(p / n, 0, 1); return r @ r, r @ r - 2 * a * p + a * a * n, a, int(ok.sum()), V @ np.linalg.solve(R, Q.T @ d)

def best(P, c, sel, n=4):
    out = []
    for i in np.argsort(np.where(sel, c, np.inf)):
        if sel[i] and all(abs(np.log(P[i, 0] / P[j, 0])) > .18 for j in out): out.append(i)
        if len(out) == n: break
    return out

if __name__ == '__main__':
    M, P = models(); y, v = spectrum(); allm = np.ones(len(P), bool); cen = P[:, 2] == 0; R = {}
    show = lambda i, c, m: '%.0f MG (offset %+.2f, tilt %.0f, face %.0f, %+.1f)' % (P[i, 0], P[i, 2], P[i, 1], P[i, 4], c[i] - m)
    for name, lims, deg in (('whole spectrum', (3830, 9000), 5), ('stiffer curve', (3830, 9000), 3), ('freer curve', (3830, 9000), 8), ('blue of 7600 A', (3830, 7600), 7), ('red of 4400 A', (4400, 9000), 5)):
        c0, c, a, n, _ = fit(M, y, v, lims, deg); near = c < c.min() + 9 * max(1, c.min() / (n - deg - 6)); R[name] = dict(chi2_smooth=round(c0, 1), chi2_best=round(float(c.min()), 1), bins=n, dipole_within_9=[round(float(x)) for x in (P[near, 0].min(), P[near, 0].max())], face_within_9=[round(float(x)) for x in (P[near, 4].min(), P[near, 4].max())])
        print('\n%s: smooth curve alone %.0f, best model %.0f, %d bins; dipole %d-%d and face %d-%d MG within 9 of the best' % (name, c0, c.min(), n, *R[name]['dipole_within_9'], *R[name]['face_within_9']))
        print('  any dipole:    ', '; '.join(show(i, c, c.min()) for i in best(P, c, allm))); print('  centred dipole:', '; '.join(show(i, c, c.min()) for i in best(P, c, cen)))
        R[name]['best'] = [[round(float(x), 2) for x in P[i]] + [round(float(c[i] - c.min()), 1)] for i in best(P, c, allm)]; R[name]['best_centred'] = [[round(float(x), 2) for x in P[i]] + [round(float(c[i] - c.min()), 1)] for i in best(P, c, cen)]
    v2 = v.copy(); v2[(C > 4100) & (C < 4320)] = 0; c0, c, a, n, _ = fit(M, y, v2); print('\nwithout 4100-4320 A: gain %.0f;' % (c0 - c.min()), '; '.join(show(i, c, c.min()) for i in best(P, c, allm, 6))); R['without 4100-4320 A'] = dict(gain=round(float(c0 - c.min()), 1), best=[[round(float(x), 2) for x in P[i]] + [round(float(c[i] - c.min()), 1)] for i in best(P, c, allm, 6)])
    c0, c, a, n, b = fit(M, y, v); gain = c0 - c.min(); ok = np.where((v > 0) & (C > 3830) & (C < 9000))[0]; rel = y[ok] / b[ok] - 1; iv = v[ok] * b[ok] ** 2; G = []
    for mirror in (0, 1):
        for k in range(4, len(ok) - 3, 4):
            u, t = (rel[::-1], iv[::-1]) if mirror else (rel, iv); yy = np.ones(len(C)); vv = np.zeros(len(C)); yy[ok] = 1 + np.roll(u, k); vv[ok] = np.roll(t, k); q = fit(M, yy, vv); G.append(q[0] - q[1].min())
    G = np.array(G); print('\ncontrol: the star gains %.0f in chi2; %d shifted or mirrored copies of its own dips gain %.0f (middle), %.0f at most; %d gain as much as the star' % (gain, len(G), np.median(G), G.max(), (G >= gain).sum()))
    R['control'] = dict(star=round(float(gain), 1), copies=len(G), median=round(float(np.median(G)), 1), largest=round(float(G.max()), 1), as_good=int((G >= gain).sum()), gains=[round(float(x), 1) for x in G]); json.dump(R, open('field_fit.json', 'w'), indent=1)
