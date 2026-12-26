"""A second, separately written version of the model (2026-12-26, AFTER the DR3 directions were known; nothing was tuned). It shares no code with model_*.py and uses other stars.
Stars: 3,401 random Gaia DR4 orbits with periods of 500-1,500 days. Each is moved to the DR3 period steps with random orientation, once as it is and once as its mirror image.
The published DR3 cuts (Halbwachs et al. 2023) then decide which survive. Writes second_model.csv.
usage: python second_model.py visits.npz     Needs numpy, astropy and the visit list, which is too large to attach: for each star (ra, dec, period, eccentricity, semi_major_axis,
parallax, parallax_error from ESA's DR4 table) the times t (days since 2010-01-01) and scan angles psi (degrees) of its visits, from ESA's DR4 scan pattern; idx = star of each visit."""
import csv, sys
import numpy as np
import astropy.units as u
from astropy.coordinates import get_body_barycentric
from astropy.time import Time

NDRAW = 3
V = np.load(sys.argv[1]); t, idx = V['t'], V['idx']; ra, dec = np.radians(V['ra']), np.radians(V['dec']); psi = np.radians(V['psi'].astype(float)); s, c = np.sin(psi), np.cos(psi)
day = np.arange(t.min() - 5, t.max() + 5, 1.); earth = get_body_barycentric('earth', Time(2455197.5 + day, format='jd', scale='tcb')).xyz.to_value(u.au) * 1.01      # Gaia is 1 % farther out than Earth
x, y, z = (np.interp(t, day, q) for q in earth); a, d = ra[idx], dec[idx]
plxf = (x * np.sin(a) - y * np.cos(a)) * s + (x * np.cos(a) * np.sin(d) + y * np.sin(a) * np.sin(d) - z * np.cos(d)) * c
first = np.searchsorted(idx, np.arange(len(ra) + 1)); tilt = np.radians(23.4393); north = np.sin(dec) * np.cos(tilt) - np.cos(dec) * np.sin(tilt) * np.sin(ra) > 0


def size(v):
    """semi-major axis from the Thiele-Innes numbers A, B, F, G"""
    k = (v ** 2).sum(0) / 2
    return np.sqrt(k + np.sqrt(np.maximum(k ** 2 - (v[0] * v[3] - v[1] * v[2]) ** 2, 0)))


def errors(k, P, e, ci, w, node, phase):
    """errors of parallax, orbit size and eccentricity for a visit error of 1 and an orbit of size 1, and what a fit without orbit leaves"""
    tt, S, C, F = t[k] - 2600, s[k], c[k], plxf[k]; col = lambda q: q[:, None]; h = 1e-5

    def xy(P, e, phase):
        m = np.mod(2 * np.pi * (tt / col(P) + col(phase)), 2 * np.pi); E = m + col(e) * np.sin(m)
        for _ in range(15): E = E - (E - col(e) * np.sin(E) - m) / (1 - col(e) * np.cos(E))
        return np.cos(E) - col(e), np.sqrt(1 - col(e) ** 2) * np.sin(E)
    cw, sw, cn, sn = np.cos(w), np.sin(w), np.cos(node), np.sin(node)
    v = np.array([cw * cn - sw * sn * ci, cw * sn + sw * cn * ci, -sw * cn - cw * sn * ci, -sw * sn + cw * cn * ci])
    along = lambda X, Y: X * (col(v[1]) * S + col(v[0]) * C) + Y * (col(v[3]) * S + col(v[2]) * C)
    X, Y = xy(P, e, phase); o = along(X, Y)
    slope = [(along(*xy(P * (1 + h), e, phase)) - along(*xy(P * (1 - h), e, phase))) / (2 * h), (along(*xy(P, e + h, phase)) - along(*xy(P, e - h, phase))) / (2 * h), (along(*xy(P, e, phase + h)) - along(*xy(P, e, phase - h))) / (2 * h)]
    J = np.stack([np.broadcast_to(q, o.shape) for q in (S, C, F, S * tt / 900, C * tt / 900)] + [X * C, X * S, Y * C, Y * S] + slope, 2)
    M = np.einsum('mvi,mvj->mij', J, J); q = 1 / np.sqrt(np.einsum('mii->mi', M)); K = np.linalg.pinv(M * q[:, :, None] * q[:, None, :], rcond=1e-13, hermitian=True) * q[:, :, None] * q[:, None, :]
    g = np.empty((len(P), 4))
    for j in range(4):
        dv = np.zeros((4, 1)); dv[j] = h; g[:, j] = (size(v + dv) - size(v - dv)) / (2 * h)
    H = J[0, :, :5]; rest = o - (o @ H) @ np.linalg.inv(H.T @ H) @ H.T
    return np.sqrt(K[:, 2, 2]), np.sqrt(np.einsum('mi,mij,mj->m', g, K[:, 5:9, 5:9], g)), np.sqrt(K[:, 10, 10]), np.sqrt((rest ** 2).mean(1))


rows = list(csv.DictReader(open('dr3_lean.csv')))[1:20]; lo, hi = (np.array([float(r[k]) for r in rows]) for k in ('period_from', 'period_to')); n = len(lo); out = []
for seed in (1, 2):
    rng = np.random.default_rng(seed); angles = lambda m: (rng.uniform(-1, 1, m), *(rng.random((2, m)) * 2 * np.pi), rng.random(m))
    for i in np.where((V['period'] > 500) & (V['period'] < 1500) & (V['parallax'] > 0))[0]:
        k = np.arange(first[i], first[i + 1]); dr4 = k[t[k] > 1794]; dr3 = k[(t[k] > 1694.9) & (t[k] < 2704.5)]      # DR4 orbit fits start 2014-11-29; DR3: 2014-08-22 to 2017-05-28
        if min(len(dr3), len(dr4)) < 14: continue
        e = min(max(V['eccentricity'][i], .02), .9); one = np.ones(8)
        noise = V['parallax_error'][i] / np.median(errors(dr4, one * V['period'][i], one * e, *angles(8))[0])       # error of one visit, from the star's own DR4 parallax error
        b = np.tile(np.arange(n), NDRAW); P = lo[b] + (hi - lo)[b] * rng.random(len(b)); ci, w, node, ph = angles(len(b)); a0 = V['semi_major_axis'][i] * (P / V['period'][i]) ** (2 / 3)
        for sign in (1, -1):
            ep, ea, ee, rest = errors(dr3, P, np.full(len(b), e), sign * ci, w, node, ph)
            out.append(np.c_[np.full(len(b), i), b, np.full(len(b), north[i]), sign * ci > 0, V['parallax'][i] / noise / ep > 20000 / P,
                             (a0 / noise / ea > np.maximum(5, 158 / np.sqrt(P))) & (ee * noise / a0 < .079 * np.log(P) - .244) & (np.sqrt(1 + (rest * a0 / noise) ** 2 / 8) > 1.4)])
star, b, no, acw, plx, other = np.concatenate(out).astype(int).T; rng = np.random.default_rng(0); N = star.max() + 1


def lean(k):
    """lean in points, its error from resampled stars, number of orbits"""
    w = np.array([np.bincount(star[m], minlength=N) for m in (k & (no == 1) & (acw == 1), k & (no == 1), k & (no == 0) & (acw == 1), k & (no == 0))]); f = lambda q: 100 * (q[0] / q[1] - q[2] / q[3])
    return f(w.sum(1)), np.std([f(w @ np.bincount(rng.integers(N, size=N), minlength=N)) for _ in range(200)]), k.sum()


with open('second_model.csv', 'w') as f:
    f.write('period_from,period_to,all_cuts,all_cuts_err,parallax_cut_only,parallax_cut_only_err,other_cuts_only,other_cuts_only_err,share_passing_all\n')
    for j in range(n):
        q = [lean((b == j) & k) for k in ((plx & other) > 0, plx > 0, other > 0)]
        f.write(f'{lo[j]:.0f},{hi[j]:.0f},' + ','.join(f'{r[0]:.1f},{r[1]:.1f}' for r in q) + f',{q[0][2] / (b == j).sum():.4f}\n')
