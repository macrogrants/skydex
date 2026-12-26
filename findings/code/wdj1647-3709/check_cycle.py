"""check_cycle.py: every number of the entry on WDJ1647+3709, from the files in this folder (one to two minutes).
Run: uv run --with numpy,pandas,scipy python check_cycle.py
Phase 0 is BJD(TDB) 2459280.5 (MJD 59280.0) everywhere."""
import json
import os
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

T0 = 59280.0
out = {}


def lsq(X, y, e):
    A = X / e[:, None]
    c, *_ = np.linalg.lstsq(A, y / e, rcond=None)
    return c, np.linalg.inv(A.T @ A), float(np.sum((y / e - A @ c) ** 2))


def waves(t, f, hs, texp=0.0):
    """one column of ones, then cos and sin at h f; long exposures smear a wave by sinc(h f texp)"""
    X = [np.ones(len(t))]
    for h in hs:
        s, a = np.sinc(h * f * np.asarray(texp) * np.ones(len(t))), 2 * np.pi * h * f * (t - T0)
        X += [s * np.cos(a), s * np.sin(a)]
    return np.column_stack(X)


# ---------- splitting of H beta and H gamma in each exposure ----------
E = pd.read_csv('exposures.csv')
S = pd.read_csv('spectra_target.csv')
lam = S.wavelength_A.to_numpy(float)
t, te, sv = E.mjd_tdb_mid.to_numpy(float), E.exptime_s.to_numpy(float) / 86400, E.survey.to_numpy()
LINES = ((4862.7, 170, 110), (4341.7, 120, 80))   # centre (vacuum), outer edge of the continuum, half width of the line, angstroms


def line(f, e, l, outer, half):
    """light divided by a straight continuum drawn through both sides of the line"""
    x = lam - l
    k = (np.abs(x) < outer) & (np.abs(x) >= half) & (e > 0)
    m = np.polyval(np.polyfit(x[k], f[k], 1, w=1 / e[k]), x)
    q = (np.abs(x) < half) & (e > 0)
    return x[q], f[q] / m[q], np.hypot(e[q] / m[q], .01)


D = [[line(S['flux_' + n].to_numpy(float), S['err_' + n].to_numpy(float), *L) for L in LINES] for n in E.exposure]


def triplet(x, l, B, p):
    """a middle part and two outer parts, moved by 4.67e-7 l^2 B angstroms (B in million gauss), on a broad shallow dip.
    p: depth, share of the middle part, its width, width of the outer parts, a small shift growing as B^2, width and depth of the broad dip"""
    s, (d, a, w0, w1, q, bw, bd) = 4.67e-7 * l * l * B, p
    z = lambda x, w: 1 / (1 + (x / w) ** 2)
    return 1 - d * (a * z(x - q * B * B, w0) + (1 - a) / 2 * (z(x - s - 2 * q * B * B, w1) + z(x + s - 2 * q * B * B, w1))) - bd * np.exp(-.5 * (x / bw) ** 2)


n = len(D)


def resid(v):
    return np.concatenate([(y - triplet(x, LINES[j][0], v[i], v[n + 7 * j:n + 7 * j + 7])) / e for i in range(n) for j, (x, y, e) in enumerate(D[i])])


fits = []
for start in (1.5, 3.0, 5.0):   # one line shape for all 23 exposures, one splitting for each; three different starts
    v = np.r_[np.full(n, start), [.6, .4, 10, 15, -.1, 60, .2] * 2]
    fits.append(least_squares(resid, v, bounds=(np.r_[np.full(n, .3), [0, 0, 2, 2, -2, 25, -.2] * 2], np.r_[np.full(n, 8.), [1.5, 1, 60, 60, 2, 120, .8] * 2]), max_nfev=300))
print('splitting: chi-square from three starts', [round(2 * f.cost, 1) for f in fits], 'for', len(fits[0].fun) - n - 14)
b = min(fits, key=lambda f: f.cost)
scale = np.sqrt(2 * b.cost / (len(b.fun) - n - 14))
B = b.x[:n]
eB = np.sqrt(np.diag(np.linalg.pinv(b.jac.T @ b.jac)))[:n] * scale
eB = np.hypot(eB, .1)   # 0.1 added: the simple line shape does not describe every exposure equally well

out['line_shape'] = b.x[n:].round(5).tolist()   # used by read_gemini_figure.py

# ---------- the cycle ----------
d = pd.read_csv('light.csv')
Z = {}
for k, g in d.groupby('band'):
    x, m, e = g.mjd_tdb.to_numpy(float), g.dmag.to_numpy(float), g.err.to_numpy(float)
    q = np.abs(m - np.median(m)) < 4 * 1.4826 * np.median(np.abs(m - np.median(m)))
    x, m, e = x[q], m[q], e[q]
    e = e * max(1, np.sqrt(np.mean(((m - np.average(m, weights=e ** -2)) / e) ** 2)))
    Z[k] = (x, m, e, float(np.sum(((m - np.average(m, weights=e ** -2)) / e) ** 2)))
desi = sv == 'DESI'


def power(k, fr):
    """gain in chi-square of one wave over a constant at many frequencies"""
    x, m, e, _ = Z[k]
    w = 1 / e ** 2
    y, G = m - np.sum(w * m) / w.sum(), np.empty(len(fr))
    for i in range(0, len(fr), 1000):
        a = 2 * np.pi * np.outer(fr[i:i + 1000], x - T0)
        q, s = np.cos(a), np.sin(a)
        q -= (q @ w)[:, None] / w.sum()
        s -= (s @ w)[:, None] / w.sum()
        A, B_, D_, p, r = (q * q) @ w, (s * s) @ w, (q * s) @ w, q @ (w * y), s @ (w * y)
        G[i:i + 1000] = (B_ * p ** 2 - 2 * D_ * p * r + A * r ** 2) / (A * B_ - D_ ** 2)
    return G


left = lambda f, u: lsq(waves(t[u], f, (1, 2), te[u]), B[u], eB[u])[2]
c0 = lsq(np.ones((desi.sum(), 1)), B[desi], eB[desi])[2]
print(f'16 DESI exposures: a constant splitting leaves chi-square {c0:.0f} for 15')
out['desi_constant_chi2'] = round(c0)
rows = []
for f0 in (13.13483, 14.13620, 12.13346, 15.13756, 11.13210):   # the cycle and its copies one and two cycles a day away
    fr = f0 + np.arange(-.004, .004, 2e-6)
    light = power('g', fr) + power('r', fr)
    J = np.array([-left(f, desi) for f in fr]) + light
    f = fr[J.argmax()]
    c, _, x = lsq(waves(t[desi], f, (1, 2), te[desi]), B[desi], eB[desi])
    pr = waves(t[~desi], f, (1, 2), te[~desi]) @ c
    miss = float(np.sum(((B[~desi] - pr) / eB[~desi]) ** 2))
    if not rows:   # the cycle itself: error of the period from DESI and ZTF alone, and the seven older exposures at every period inside that error
        ok = fr[J > J.max() - 1]
        lo, hi = ok.min(), ok.max()
        old = [float(np.sum(((B[~desi] - waves(t[~desi], q, (1, 2), te[~desi]) @ lsq(waves(t[desi], q, (1, 2), te[desi]), B[desi], eB[desi])[0]) / eB[~desi]) ** 2)) for q in ok]
        flat = lsq(np.ones(((~desi).sum(), 1)), B[~desi], eB[~desi])[2]
        slide = (hi - lo) / 2 * abs(T0 - t[sv == 'SDSS'].mean())
        out['period_desi_ztf'] = [round(1440 / f, 5), round(1440 / f ** 2 * (hi - lo) / 2, 5)]
        out['old_seven_chi2'] = dict(at_best_period=round(miss, 1), constant_splitting=round(flat, 1), within_period_error=[round(min(old), 1), round(max(old), 1)], phase_slide_by_2002=round(slide, 3))
        print(f'DESI and ZTF alone: {1440 / f:.5f} +- {1440 / f ** 2 * (hi - lo) / 2:.5f} min, which is +- {slide:.2f} of a cycle by 2002')
        print(f'seven older exposures: chi-square {miss:.1f} at that period, {min(old):.1f} to {max(old):.1f} inside its error, {flat:.1f} for a constant splitting (6 degrees of freedom)')
    K = np.array([-left(f, np.ones(n, bool)) for f in fr]) + light
    w = fr[K > K.max() - 1]
    f2 = fr[K.argmax()]
    rows.append(dict(period_min=1440 / f, score_desi_ztf=J.max(), left_desi=x, miss_of_7_old=miss, corr_old=np.corrcoef(pr, B[~desi])[0, 1], period_all=1440 / f2, err_all=1440 / f2 ** 2 * (w.max() - w.min()) / 2, score_all=K.max(), left_all=left(f2, np.ones(n, bool))))
R = pd.DataFrame(rows)
print(R.round(6).to_string(index=False))
F = 1440 / R.period_all[0]
out['period_min'] = [round(R.period_all[0], 5), round(R.err_all[0], 5)]
c, C, x = lsq(waves(t, F, (1, 2), te), B, eB)
g = np.linspace(0, 1, 2000, endpoint=False)
v = waves(T0 + g / F, F, (1, 2)) @ c
print(f'period {1440 / F:.5f} +- {R.err_all[0]:.5f} min; curve of the splitting runs from {v.min():.2f} (phase {g[v.argmin()]:.2f}) to {v.max():.2f} million gauss (phase {g[v.argmax()]:.2f}); widest at BJD_TDB {T0 + 2400000.5 + g[v.argmax()] / F:.4f}')
out['splitting_curve'] = [round(float(x_), 3) for x_ in (v.min(), g[v.argmin()], v.max(), g[v.argmax()])]
cd, _, xd = lsq(waves(t[desi], F, (1, 2), te[desi]), B[desi], eB[desi])
out['splitting_coef_desi_only'] = [round(float(x_), 4) for x_ in cd]
for k, name in (('g', 'ZTF g'), ('r', 'ZTF r'), ('i', 'ZTF i'), ('G', 'Gaia G')):
    q, Q, _ = lsq(waves(Z[k][0], F, (1,)), Z[k][1], Z[k][2])
    a, ea = np.hypot(*q[1:]), np.sqrt((Q[1, 1] + Q[2, 2]) / 2)
    print(f'{name}: {len(Z[k][0])} points, half size {1000 * a:.1f} +- {1000 * ea:.1f} mmag, faintest at phase {np.arctan2(q[2], q[1]) / 2 / np.pi % 1:.2f} +- {ea / a / 2 / np.pi:.2f}, gain {power(k, np.array([F]))[0]:.1f}')
    out['light_' + k] = [round(1000 * a, 2), round(1000 * ea, 2), round(np.arctan2(q[2], q[1]) / 2 / np.pi % 1, 3), round(power(k, np.array([F]))[0], 1)]
fr = np.arange(1.2, 40, 1e-4)   # ZTF green light alone, all frequencies
G = power('g', fr)
o = []
for j in np.argsort(-G):
    if all(abs(fr[j] - fr[i]) > .01 for i in o):
        o.append(j)
    if len(o) == 5:
        break
print('ZTF g alone, 1.2 to 40 a day, best (a day, gain):', [(round(float(fr[j]), 4), round(float(G[j]), 1)) for j in o])
out['ztf_g_alone'] = [[round(float(fr[j]), 4), round(float(G[j]), 1)] for j in o]


# ---------- total area against shape ----------
def area(S_, name, l, h, a, b):
    """area below a straight continuum (angstroms) within h of the centre l; continuum from a to b"""
    f, e, x = S_['flux_' + name].to_numpy(float), S_['err_' + name].to_numpy(float), lam - l
    k, q = (np.abs(x) >= a) & (np.abs(x) < b) & (e > 0), (np.abs(x) < h) & (e > 0)
    c, C, _ = lsq(np.column_stack([np.ones(k.sum()), x[k]]), f[k], e[k])
    A = np.column_stack([np.ones(q.sum()), x[q]])
    m = A @ c
    g = ((f[q] / m ** 2)[:, None] * A).sum(0)
    return 5 * np.sum(1 - f[q] / m), 5 * np.sqrt(np.sum((e[q] / m) ** 2) + g @ C @ g)


S2 = pd.read_csv('spectra_wd.csv')
dn = [x for x in E.exposure if x.startswith('DESI')]
tt, xx = t[desi], te[desi]
print('area of the lines within so many angstroms of the centre, DESI: chi-square of a constant, half size of a wave with the cycle')
for star, S_ in (('the star', S), ('white dwarf in the same exposures', S2)):
    have = np.array(['flux_' + x in S_.columns for x in dn])
    for nm, l, h, a, b_ in (('H beta', 4862.7, 20, 110, 180), ('H beta', 4862.7, 100, 110, 180), ('H gamma', 4341.7, 15, 80, 120), ('H gamma', 4341.7, 75, 80, 120)):
        A = np.array([area(S_, x, l, h, a, b_) for x, k in zip(dn, have) if k])
        y, e = A[:, 0], np.hypot(A[:, 1], .005 * A[:, 0].mean())
        z0 = lsq(np.ones((len(y), 1)), y, e)[2]
        q, Q, z1 = lsq(waves(tt[have], F, (1,), xx[have]), y, e)
        r, er = np.hypot(*q[1:]) / q[0], np.sqrt((Q[1, 1] + Q[2, 2]) / 2) / q[0]
        print(f'  {star}, {nm} +-{h}: mean {q[0]:.1f}, constant {z0:.1f} for {len(y) - 1}, wave {100 * r:.1f} +- {100 * er:.1f} per cent')
        out[f'area_{star.split()[0]}_{nm[2:]}_{h}'] = [round(z0, 1), len(y) - 1, round(100 * r, 1), round(100 * er, 1)]
# ---------- could a magnet centred in the star do this? field averaged over the visible face, seen at angle i to the axis ----------
v = np.linspace(-1, 1, 401)
X, Y = np.meshgrid(v, v)
q = X ** 2 + Y ** 2 < 1
mu = np.sqrt(1 - X[q] ** 2 - Y[q] ** 2)
face = lambda i, u: np.average(.5 * np.sqrt(1 + 3 * (Y[q] * np.sin(i) + mu * np.cos(i)) ** 2), weights=1 - u + u * mu)
r = [max(face(i, u) for i in np.linspace(0, np.pi / 2, 19)) / min(face(i, u) for i in np.linspace(0, np.pi / 2, 19)) for u in (0, .5, 1)]
print(f'centred dipole: the average field changes by at most a factor {max(r):.2f} (limb darkening 0, 0.5, 1: {np.round(r, 2)}); seen here: {out["splitting_curve"][2] / out["splitting_curve"][0]:.1f}')
out['centred_dipole_max_ratio'] = round(float(max(r)), 3)
# ---------- a second, simpler measure: mean distance of the missing light from the line centre ----------
def distance(name):
    """for H beta and H gamma: mean |x| of the missing light within +-100 and +-75 angstroms, in units of the shift for one million gauss"""
    o = []
    for (l, outer, half), h in zip(LINES, (100, 75)):
        f, e, x = S['flux_' + name].to_numpy(float), S['err_' + name].to_numpy(float), lam - l
        k = (np.abs(x) < outer) & (np.abs(x) >= half) & (e > 0)
        m = np.polyval(np.polyfit(x[k], f[k], 1, w=1 / e[k]), x)
        k = (np.abs(x) < h) & (e > 0)
        a, y, s = np.abs(x[k]), 1 - f[k] / m[k], e[k] / m[k]
        v = np.sum(a * y) / y.sum()
        o.append((v / (4.67e-7 * l * l), np.sqrt(np.sum(((a - v) * s) ** 2)) / y.sum() / (4.67e-7 * l * l)))
    return o


Q = np.array([distance(x) for x in E.exposure])
r = np.sum(Q[:, 0, 0] * Q[:, 1, 0]) / np.sum(Q[:, 1, 0] ** 2)
w0, w1 = Q[:, 0, 1] ** -2, (r * Q[:, 1, 1]) ** -2
Y, eY = (Q[:, 0, 0] * w0 + r * Q[:, 1, 0] * w1) / (w0 + w1), np.hypot((w0 + w1) ** -.5, .02)
second = []
for p in R.period_all:
    fr = 1440 / p + np.arange(-.0012, .0012, 4e-6)
    second.append(max(power('g', fr) + power('r', fr) - np.array([lsq(waves(t, f, (1, 2), te), Y, eY)[2] for f in fr])))
R['score_all_second_measure'] = second
R.round(5).to_csv('aliases.csv', index=False)
out['best_copy_behind'] = [round(float(R.score_all[0] - R.score_all[1:].max()), 1), round(float(second[0] - max(second[1:])), 1)]
print('all data: best one-day copy behind by', out['best_copy_behind'], '(two measures of the splitting)')

# ---------- H delta: total area ----------
A = np.array([area(S, x, 4102.9, 50, 55, 85) for x in dn])
q, Q_, z1 = lsq(waves(tt, F, (1,), xx), A[:, 0], np.hypot(A[:, 1], .005 * A[:, 0].mean()))
out['area_the_delta_50'] = [round(float(100 * np.hypot(*q[1:]) / q[0]), 1), round(float(100 * np.sqrt((Q_[1, 1] + Q_[2, 2]) / 2) / q[0]), 1)]
print('H delta +-50: wave', out['area_the_delta_50'], 'per cent')

# ---------- the two published Gemini spectra (Nitta et al. 2017, their figure 2) ----------
READ = {'upper spectrum': (2.33, .12), 'lower spectrum': (4.13, .13)}   # from read_gemini_figure.py; 0.1 added to the errors as above
g4 = pd.read_csv('gemini.csv')
f0 = 1440 / R.period_min[0]   # period and curve from DESI and ZTF only
c4 = lsq(waves(t[desi], f0, (1, 2), te[desi]), B[desi], eB[desi])[0]
g4['forecast_MG'] = (waves(g4.mjd_tdb_mid.to_numpy(), f0, (1, 2), g4.exptime_s.to_numpy() / 86400) @ c4).round(2)
print('Gemini, March 2012: forecast', dict(zip(g4.exposure, g4.forecast_MG)), '; read from the published figure', READ)
out['gemini_forecast'], out['gemini_read'] = g4.forecast_MG.tolist(), [v[0] for v in READ.values()]

# ---------- ATLAS ----------
a = pd.read_csv('atlas.csv')
STAR = {'c': 280., 'o': 220.}   # the star in microjansky, from Pan-STARRS g, r, i = 17.64, 17.92, 18.20
for k, u in a.groupby('filter'):
    u = u[u.groupby('set').flux_ujy.transform('size') >= 30]
    z = (u.flux_ujy - u.groupby('set').flux_ujy.transform('median')) / u.err_ujy
    u = u[np.abs(z) < 4 * 1.4826 * np.median(np.abs(z))]
    O = pd.get_dummies(u['set']).to_numpy(float)
    y, e = -1085.7 * u.flux_ujy.to_numpy() / STAR[k], 1085.7 * u.err_ujy.to_numpy() / STAR[k]   # thousandths of a magnitude
    for p in R.period_all[:2]:
        X = np.column_stack([O, waves(u.mjd_tdb.to_numpy(), 1440 / p, (1,))[:, 1:]])
        c, C, x = lsq(X, y, e)
        s = np.sqrt(x / (len(y) - X.shape[1]))
        h, eh = np.hypot(*c[-2:]), s * np.sqrt((C[-1, -1] + C[-2, -2]) / 2)
        print(f'ATLAS {k}, {p:.3f} min: {len(y)} points, half size {h:.1f} +- {eh:.1f} mmag, faintest at phase {np.arctan2(c[-1], c[-2]) / 2 / np.pi % 1:.2f}, gain {(lsq(O, y, e)[2] - x) / s ** 2:.1f}')
        out[f'atlas_{k}_{p:.1f}'] = [round(float(h), 1), round(float(eh), 1), round(float(np.arctan2(c[-1], c[-2]) / 2 / np.pi % 1), 2), round(float((lsq(O, y, e)[2] - x) / s ** 2), 1)]

T = E.assign(phase=((t - T0) * F % 1).round(4), splitting_MG=B.round(3), err_MG=eB.round(3))
T.to_csv('splitting.csv', index=False)
print(T.sort_values('phase')[['exposure', 'phase', 'splitting_MG', 'err_MG']].to_string(index=False))
json.dump(out, open('numbers.json', 'w'), indent=1)
