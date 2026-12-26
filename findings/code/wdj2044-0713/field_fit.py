"""Does hydrogen in a magnetic field explain the dips in the SDSS spectrum of WDJ2044+0713? (a few minutes, about 300 MB)
Run in this folder: uv run --with numpy python field_fit.py
Input: spectrum.csv (SDSS DR20, field 101033, MJD 60123) and hydrogen_lines.csv (line positions and strengths, computed by solving the hydrogen atom in a uniform field).
Model: a centred dipole seen pole-on or equator-on, so the field on the visible face runs from half the polar value to the polar value; free line strength, two line widths,
times a smooth curve (a polynomial of the given degree). Control: the star's own dips, shifted in wavelength or mirrored, go through the same fit.
Writes field_fit.csv: wavelength range, degree of the smooth curve, best polar field, next two different fields and how much worse they fit, and the share of copies that fit as well."""
import csv, numpy as np
rows = list(csv.DictReader(open('hydrogen_lines.csv')))
e = np.exp(np.arange(np.log(3830), np.log(9000), .0035)); C = .5 * (e[1:] + e[:-1]); lc = np.log(C)
G = np.array(sorted({float(r['field_MG']) for r in rows})); ix = {b: i for i, b in enumerate(G)}
BP = np.exp(np.arange(np.log(30), np.log(1300), .015)); RANGES = ((3830, 9000), (3830, 7600), (4400, 9000)); DEGREES = (4, 5, 7, 9, 11)

def opacity(width):
    K = np.zeros((2, len(G), len(C)))
    for r in rows:
        w = float(r['wave_A']); K[0 if int(r['dm']) == 0 else 1, ix[float(r['field_MG'])]] += float(r['f']) * np.exp(-float(r['lower_eV']) / 1.3) * np.exp(-.5 * ((lc - np.log(w)) / width) ** 2) / width
    return K

def face(kind, n=40):
    """relative field, weight and sin^2 of the angle between field and line of sight, over the visible face"""
    th = np.linspace(.03, np.pi / 2, n); b = .5 * np.sqrt(1 + 3 * np.cos(th) ** 2)
    if kind == 'pole': mu = np.cos(th); w = mu * np.sin(th) * (.6 + .4 * mu); s2 = np.sin(th + np.arctan(.5 * np.tan(th))) ** 2
    else: w = np.sin(th) ** 2; s2 = np.full(n, .8)
    return b, w / w.sum(), s2

def models(width):
    K = opacity(width); M = []; B_ = []
    for kind in ('pole', 'equator'):
        b, w, s2 = face(kind)
        for B in BP:
            j = np.interp(np.log(b * B), np.log(G), np.arange(len(G))); lo = np.floor(j).astype(int); hi = np.minimum(lo + 1, len(G) - 1); f = (j - lo)[:, None]
            k = [(1 - f) * K[q][lo] + f * K[q][hi] for q in (0, 1)]; k = k[0] * s2[:, None] + k[1] * (2 - s2[:, None]) / 2; k[b * B < G[0]] = 0
            for A in (.03, .12, .5, 2): M.append(w @ (1 / (1 + A * k)) - 1); B_.append(B)
    return np.array(M, np.float32), np.array(B_)

def fit(M, y, s, deg, lim):
    """chi2 of the smooth curve alone, chi2 gained by every model, smooth curve, bins used, root of the weights"""
    o = (s > 0) & (C > lim[0]) & (C < lim[1]); x = 2 * (lc - lc[o][0]) / (lc[o][-1] - lc[o][0]) - 1; r = np.sqrt(s[o])
    Q, _ = np.linalg.qr(np.polynomial.chebyshev.chebvander(x, deg)[o] * r[:, None]); d = y[o] * r; b = Q @ (Q.T @ d); R = d - b
    T = M[:, o] * b; T = T - (T @ Q) @ Q.T; n = np.maximum((T * T).sum(1), 1e-9); p = T @ R; a = np.clip(p / n, 0, 1); return R @ R, 2 * a * p - a * a * n, b, o, r

w, fl, iv = np.loadtxt('spectrum.csv', delimiter=',', skiprows=1).T
for a, b in ((5565, 5590), (5885, 5901), (6296, 6305), (6359, 6369), (6862, 6925), (7592, 7695)): iv[(w > a) & (w < b)] = 0      # night sky and air
q = (w / 5500) ** -2.5; k = np.digitize(w, e) - 1; ok = (k >= 0) & (k < len(C)) & (iv > 0)
s = np.bincount(k[ok], (iv * q * q)[ok], len(C)); y = np.bincount(k[ok], (iv * q * fl)[ok], len(C)) / np.where(s > 0, s, 1)
MM = [models(x) for x in (.004, .010)]; out = []
for lim in RANGES:
    for deg in DEGREES:
        F = [fit(M, y, s, deg, lim) for M, _ in MM]; c0 = F[0][0]; best = np.array([max(f[1][B_ == B].max() for f, (_, B_) in zip(F, MM)) for B in BP]); g0 = best.max(); pick = []
        for j in np.argsort(-best):
            if all(abs(np.log(BP[j] / BP[i])) > .2 for i in pick): pick.append(j)
            if len(pick) == 3: break
        _, _, b, o, r = F[0]; dip = y[o] * r / b - 1; er = 1 / np.abs(b); N = int(o.sum()); ctrl = []
        for sh in range(9, N - 9, 4):
            for mirror in (False, True):
                z, ez = [np.roll(v[::-1] if mirror else v, sh) for v in (dip, er)]; yy, ss = np.zeros((2, len(C))); yy[o] = b / r * (1 + z); ss[o] = (r * er / ez) ** 2
                ctrl.append(max(f[1].max() / f[0] for f in (fit(M, yy, ss, deg, lim) for M, _ in MM)))
        n = int((np.array(ctrl) >= g0 / c0).sum()); out.append([lim[0], lim[1], deg, round(c0), N - deg - 1, round(g0)] + [v for j in pick for v in (round(BP[j]), round(g0 - best[j]))] + [n, len(ctrl), round(100 * n / len(ctrl))]); print(*out[-1], flush=True)
with open('field_fit.csv', 'w', newline='') as h: W = csv.writer(h, lineterminator='\n'); W.writerow('from_A,to_A,degree,chi2_smooth,dof,chi2_gain,field1_MG,worse1,field2_MG,worse2,field3_MG,worse3,copies_as_good,copies,percent'.split(',')); W.writerows(out)
