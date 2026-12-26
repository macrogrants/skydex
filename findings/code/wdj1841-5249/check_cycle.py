"""check_cycle.py: every number of the entry on WDJ1841+5249, from the files in this folder (about a minute).
Run: uv run --with numpy,pandas python check_cycle.py
Phase 0 is BJD(TDB) 2459380.5 (MJD 59380.0) everywhere; F is one full cycle of 80.666 minutes."""
import json
import numpy as np
import pandas as pd

T0 = 59380.0
out = {}
rng = np.random.default_rng(1841)


def waves(t, f, h, texp=0.0):
    """cos and sin columns at h times the frequency f; long exposures smear a wave by sinc(h f texp)"""
    s = np.sinc(h * f * np.asarray(texp))
    a = 2 * np.pi * h * f * (t - T0)
    return np.column_stack([s * np.cos(a), s * np.sin(a)])


def fit(cols, y, e):
    """weighted least squares: coefficients, covariance, chi-square"""
    a = np.column_stack(cols) / e[:, None]
    c, *_ = np.linalg.lstsq(a, y / e, rcond=None)
    return c, np.linalg.inv(a.T @ a), float(np.sum((y / e - a @ c) ** 2))


def size(c, C, i):
    """half size, its error, and the phase (in cycles of that wave) at which it is largest"""
    a, b = c[i], c[i + 1]
    r = np.hypot(a, b)
    u = np.array([a, b]) / r
    v = np.array([-u[1], u[0]])
    k = C[i:i + 2, i:i + 2]
    return r, np.sqrt(u @ k @ u), np.arctan2(b, a) / 2 / np.pi % 1, np.sqrt(v @ k @ v) / r / 2 / np.pi


# ---------- light ----------
d = pd.read_csv('light.csv', dtype={'set': str}, keep_default_na=False)
F = 1440 / 80.6661
B = {}
for b, g in d.groupby('band'):
    t, m, e, s = g.mjd_tdb.to_numpy(float), g.mag.to_numpy(float), g.err.to_numpy(float), g.set.to_numpy()
    one = [(s == x).astype(float) for x in np.unique(s)]
    for _ in range(4):   # errors scaled until the fit leaves chi-square 1 per point; points beyond 5 sigma dropped
        X = one + [waves(t, F, h) for h in (1, 2, 3)]
        c, C, x = fit(X, m, e)
        r = m - np.column_stack(X) @ c
        e = e * np.sqrt(x / (len(t) - len(c)))
        k = np.abs(r) < 5 * e
        t, m, e, s = t[k], m[k], e[k], s[k]
        one = [(s == x).astype(float) for x in np.unique(s)]
    B[b] = (t, m, e, one)
    n = len(one)


def chi(b, f, hs):
    t, m, e, one = B[b]
    return fit(one + [waves(t, f, h) for h in hs], m, e)


grid = F + np.arange(-6e-4, 6e-4, 1e-6)
x = np.array([sum(chi(b, f, (1, 2, 3))[2] for b in 'gr') for f in grid])
F = grid[x.argmin()]
w = grid[x < x.min() + 1]
P, eP = 1440 / F, 1440 / F ** 2 * (w.max() - w.min()) / 2
print(f'full cycle {P:.5f} +- {eP:.5f} min ({F:.6f} a day), half of it {P / 2:.5f} min')
out['full_cycle_min'] = [round(P, 5), round(eP, 5)]
for b, name in (('g', 'ZTF g'), ('r', 'ZTF r'), ('i', 'ZTF i'), ('G', 'Gaia G')):
    c, C, _ = chi(b, F, (1, 2, 3))
    n = len(B[b][3])
    q = [size(c, C, n + 2 * j) for j in range(3)]
    print(f'{name}: {len(B[b][0])} points;', '; '.join(f'{lab} {1000 * a:.1f} +- {1000 * ea:.1f} mmag, faintest at {p:.3f} +- {ep:.3f} of its own cycle' for lab, (a, ea, p, ep) in zip(('full-cycle wave', 'half', 'third'), q)))
    out['light_' + b] = [[round(float(v), 5) for v in z] for z in q]
near = {}   # cycles that the gaps between nights could mix up with this one: steps of a third to two cycles a day, each searched 0.008 below to 0.014 above (solar, sidereal and one-year copies); last two: 1.5 times and half the cycle
for k in (-2, -1.5, -1, -2 / 3, -.5, -1 / 3, 1 / 3, .5, 2 / 3, 1, 1.5, 2, -F / 3, F):
    gr_ = F + k + np.arange(-.008, .014, 2e-5)
    c_ = np.array([sum(chi(b, f, (1, 2, 3))[2] for b in 'gr') for f in gr_])
    near[round(k, 2)] = [round(float(1440 / gr_[c_.argmin()]), 2), round(float(c_.min() - x.min()))]
print('same fit with other cycles (steps a day: minutes, chi-square worse by):', near)
out['other_cycles_min_and_chi2_worse'] = near
p = [out['light_' + b][0] for b in 'gr']
dp, edp = (p[0][2] - p[1][2]) % 1, np.hypot(p[0][3], p[1][3])
print(f'the full-cycle wave in g and r: {dp:.3f} +- {edp:.3f} of a cycle apart')
out['g_r_offset_cycles'] = [round(dp, 3), round(edp, 3)]
for b in 'gr':
    hj = T0 + out['light_' + b][0][2] / F + 2400000.5
    print(f'  {b} faintest (full-cycle wave) at BJD_TDB {hj:.4f} +- {out["light_" + b][0][3] / F:.4f}')
print('does the light need the full cycle? chi-square gain of a wave at 1/2 of the listed frequency, each colour with its own size and moment')


def gain(f, tt=None):
    g = 0
    for b in 'gr':
        t, m, e, one = B[b]
        base = one + [waves(t, F, h) for h in (2, 4)]
        t2 = t if tt is None else tt[b]
        g += fit(base, m, e)[2] - fit(base + [waves(t2, f, 1)], m, e)[2]
    return g


g0 = gain(F)
rnd = np.array([gain(f) for f in rng.uniform(5, 30, 2000) if min(abs(f - F - k * 1.0027379) for k in range(-4, 5)) > .01])
cyc = {b: np.floor((B[b][0] - T0) * 2 * F).astype(int) for b in 'gr'}   # counts the 40.33-minute cycles
lab = []
for _ in range(1000):   # which cycles are odd and which even is drawn at random, night by night the same for g and r
    tt = {}
    u = np.unique(np.concatenate([cyc[b] for b in 'gr']))
    flip = dict(zip(u, rng.integers(0, 2, len(u))))
    for b in 'gr':
        tt[b] = B[b][0] + np.array([flip[c] for c in cyc[b]]) / (2 * F)
    lab.append(gain(F, tt))
print(f'  gain {g0:.1f}; {len(rnd)} random frequencies reach at most {rnd.max():.1f}; {len(lab)} random orders of odd and even cycles at most {max(lab):.1f}')
out['gain_full_cycle_light'] = [round(g0, 1), round(float(rnd.max()), 1), round(max(lab), 1)]
rng2 = np.random.default_rng(1)   # own random numbers, so that the ones below stay as they were
gg = lambda f, hs: chi('G', F, (2,))[2] - fit(B['G'][3] + [waves(B['G'][0], F, 2)] + [waves(B['G'][0], f, h) for h in hs], *B['G'][1:3])[2]
rnd = np.array([gg(f, (1, 3)) for f in rng2.uniform(5, 30, 3000) if min(abs(f - F - k * 1.0027379) for k in range(-4, 5)) > .01])
g3 = chi('G', F, (1, 2))[2] - chi('G', F, (1, 2, 3))[2]
print(f'  Gaia G alone: full-cycle and third waves together gain {gg(F, (1, 3)):.1f}; {len(rnd)} random frequencies reach at most {rnd.max():.1f}; without the third wave the fit is worse by {g3:.1f}')
out['gain_full_and_third_gaia'] = [round(float(gg(F, (1, 3))), 1), round(float(rnd.max()), 1), round(float(g3), 1)]

# ---------- hydrogen lines ----------
LINES = dict(Ha=(6564.6, 100, 110, 220), Hb=(4862.7, 90, 100, 170), Hg=(4341.7, 70, 75, 120), Hd=(4102.9, 50, 55, 75))   # centre (vacuum), half width, continuum from .. to, in angstroms


def area(lam, f, e, l, h, c1, c2):
    """area of the line below a straight continuum (equivalent width, angstroms) and its error"""
    x = lam - l
    ok = e > 0
    core, side = (np.abs(x) < h) & ok, (np.abs(x) >= c1) & (np.abs(x) < c2) & ok
    c, C, _ = fit([np.ones(side.sum()), x[side]], f[side], e[side])
    A = np.column_stack([np.ones(core.sum()), x[core]])
    m = A @ c
    step = 5 * (np.abs(x) < h).sum() / core.sum()
    g = ((f[core] / m ** 2)[:, None] * A).sum(0)
    return step * np.sum(1 - f[core] / m), step * np.sqrt(np.sum((e[core] / m) ** 2) + g @ C @ g)


E = pd.read_csv('exposures.csv')
t, te, new = E.mjd_tdb_mid.to_numpy(float), E.exptime_s.to_numpy(float) / 86400, (E.use == 'unseen').to_numpy()
R = {}
for star in ('target', 'wd_a', 'wd_b'):
    S = pd.read_csv(f'spectra_{star}.csv')
    lam = S.wavelength_A.to_numpy(float)
    A = np.array([[area(lam, S[f'flux_{i}'].to_numpy(float), S[f'err_{i}'].to_numpy(float), *LINES[a]) for a in LINES] for i in E.expid])
    W = np.array([np.average(A[~new, j, 0], weights=A[~new, j, 1] ** -2) for j in range(4)])   # usual area of each line
    w = (W / A[:, :, 1]) ** 2
    R[star] = (np.sum(A[:, :, 0] / W * w, 1) / w.sum(1), w.sum(1) ** -.5, A, W)
s, es, A, W = R['target']
k = ~new
X = lambda hs, k, f=F: [np.ones(k.sum())] + [waves(t[k], f, h, te[k]) for h in hs]
c0 = fit(X((), k), s[k], es[k])[2]
c2 = fit(X((2,), k), s[k], es[k])[2]
c1 = fit(X((1,), k), s[k], es[k])[2]
c, C, c12 = fit(X((1, 2), k), s[k], es[k])
a, ea, ph, eph = size(c, C, 1)
print(f'\nline areas (angstroms, usual):', dict(zip(LINES, W.round(1))))
print(f'17 exposures, all lines together: constant chi-square {c0:.1f} for 16; half-cycle wave only {c2:.1f}; full-cycle wave only {c1:.1f}; both {c12:.1f} for 12')
print(f'full-cycle wave: half size {100 * a / c[0]:.1f} +- {100 * ea / c[0]:.1f} per cent of the mean, strongest at phase {ph:.3f} +- {eph:.3f} = BJD_TDB {T0 + 2400000.5 + ph / F:.4f} +- {eph / F:.4f}')
out['lines'] = dict(chi2_constant=round(c0, 1), chi2_half_only=round(c2, 1), chi2_full_only=round(c1, 1), chi2_both=round(c12, 1), half_size=[round(a / c[0], 4), round(ea / c[0], 4)], strongest_phase=[round(ph, 3), round(eph, 3)])
for j, n in enumerate(LINES):
    q, Q, x = fit(X((1, 2), k), A[k, j, 0] / W[j], A[k, j, 1] / W[j])
    z = size(q, Q, 1)
    print(f'  {n} alone: {100 * z[0] / q[0]:.0f} +- {100 * z[1] / q[0]:.0f} per cent, strongest at {z[2]:.2f} +- {z[3]:.2f}')
Xn = np.column_stack(X((1, 2), new))
pr, epr = Xn @ c, np.sqrt(np.sum(Xn @ C * Xn, 1))
for i, j in enumerate(np.where(new)[0]):
    print(f'  exposure {E.expid[j]}, not used in the fit, phase {(t[j] - T0) * F % 1:.2f}: forecast {pr[i]:.2f} +- {epr[i]:.2f}, seen {s[j]:.2f} +- {es[j]:.2f}')
out['unseen_forecast_error'] = [round(float(v), 3) for v in epr]
out['unseen'] = [[int(E.expid[j]), round((t[j] - T0) * F % 1, 3), round(float(pr[i]), 3), round(float(s[j]), 3), round(float(es[j]), 3)] for i, j in enumerate(np.where(new)[0])]
g_ = np.linspace(0, 1, 1000, endpoint=False)
yl = np.column_stack([np.ones(1000)] + [waves(T0 + g_ / F, F, h) for h in (1, 2)]) @ c
z = out['light_g']
yg = 1000 * sum(z[h - 1][0] * np.cos(2 * np.pi * (h * g_ - z[h - 1][2])) for h in (1, 2, 3))
print(f'fitted curves: lines weakest at phase {g_[yl.argmin()]:.2f}; ZTF g faintest at phase {g_[yg.argmax()]:.2f}, {yg.max():.0f} mmag below its mean, brightest {-yg.min():.0f} mmag above it')
out['lines_weakest_phase'], out['g_faintest_phase'], out['g_range_mmag'] = round(float(g_[yl.argmin()]), 3), round(float(g_[yg.argmax()]), 3), [round(float(yg.max()), 1), round(float(-yg.min()), 1)]
cy = np.floor((t[k] - T0) * 2 * F).astype(int)
u = np.unique(cy)
g1, n = c2 - c12, 0
for _ in range(20000):   # odd or even drawn at random for each 40.33-minute cycle
    f_ = dict(zip(u, rng.integers(0, 2, len(u))))
    t2 = t[k] + np.array([f_[q] for q in cy]) / (2 * F)
    n += c2 - fit([np.ones(k.sum()), waves(t2, F, 1, te[k]), waves(t[k], F, 2, te[k])], s[k], es[k])[2] >= g1
print(f'random orders of odd and even cycles do as well in {n} of 20,000')
out['lines']['random_orders_as_good_of_20000'] = int(n)
fr = np.arange(5, 40, .001)
G = np.array([fit(X((1,), k, f), s[k], es[k])[2] for f in fr])
o = []
for j in np.argsort(G):
    if all(abs(fr[j] - fr[i]) > .1 for i in o):
        o.append(j)
    if len(o) == 6:
        break
print('the spectra alone, one wave, best frequencies a day (chi-square left):', [(round(float(fr[j]), 3), round(float(G[j]), 1)) for j in o], '| near F:', round(float(G[np.abs(fr - F) < .02].min()), 1))
for star, lab_ in (('wd_a', 'Gaia DR4 2145570845662385024'), ('wd_b', 'Gaia DR4 2145584997577490688')):
    y, e, _, _ = R[star]
    allk = np.ones(len(t), bool)
    x0 = fit(X((), allk), y, e)[2]
    q, Q, x1 = fit(X((1,), allk), y, e)
    z = size(q, Q, 1)
    print('  each line, chi-square of a constant for 18:', {n: round(float(np.sum(((R[star][2][:, j, 0] - np.average(R[star][2][:, j, 0], weights=R[star][2][:, j, 1] ** -2)) / R[star][2][:, j, 1]) ** 2)), 1) for j, n in enumerate(LINES)})
    ds = s - np.average(s, weights=es ** -2)
    sh, esh = np.sum(ds * (y - np.average(y, weights=e ** -2)) / e ** 2) / np.sum(ds ** 2 / e ** 2), np.sum(ds ** 2 / e ** 2) ** -.5
    print(f'white dwarf in the same 19 exposures, {lab_}: constant fits with chi-square {x0:.1f} for 18; wave at F {100 * z[0] / q[0]:.1f} +- {100 * z[1] / q[0]:.1f} per cent; share of the target\'s change {sh:.2f} +- {esh:.2f}')
    out[star] = [round(x0, 1), round(z[0] / q[0], 4), round(z[1] / q[0], 4), round(float(sh), 3), round(float(esh), 3)]
# ---------- the same change measured as the search did: the average line of the 17, scaled to each exposure ----------
S = pd.read_csv('spectra_target.csv')
lam = S.wavelength_A.to_numpy(float)
sc = []
for a, h in (('Ha', 200), ('Hb', 170), ('Hg', 130), ('Hd', 90)):
    l, _, c1, c2 = LINES[a]
    x = lam - l
    k = np.abs(x) < h
    y, v = [], []
    for i in E.expid:
        f, e = S[f'flux_{i}'].to_numpy(float), S[f'err_{i}'].to_numpy(float)
        q = (np.abs(x) >= c1) & (np.abs(x) < c2) & (e > 0)
        m = np.column_stack([np.ones(len(x)), x]) @ fit([np.ones(q.sum()), x[q]], f[q], e[q])[0]
        y.append((f / m)[k])
        v.append(np.where(e > 0, m / np.where(e > 0, e, 1), 0)[k] ** 2)
    y, v = np.array(y), np.array(v)
    d = np.convolve(1 - (y * v)[~new].sum(0) / v[~new].sum(0), np.ones(3) / 3, 'same')
    r = []
    for i in range(len(E)):
        o = v[i] > 0
        q, Q, _ = fit([np.ones(o.sum()), x[k][o] / h, -d[o]], y[i][o], v[i][o] ** -.5)
        r.append((q[2] / q[0], np.sqrt(Q[2, 2]) / q[0]))
    sc.append(r)
sc = np.array(sc)   # line, exposure, (scale, error)
b, eb = np.sum(sc[:, :, 0] / sc[:, :, 1] ** 2, 0) / np.sum(sc[:, :, 1] ** -2, 0), np.sum(sc[:, :, 1] ** -2, 0) ** -.5
q, Q, x1 = fit(X((1, 2), k := ~new), b[k], eb[k])
z = size(q, Q, 1)
print(f'\naverage line scaled to each exposure: constant chi-square {fit(X((), k), b[k], eb[k])[2]:.1f} for 16, both waves {x1:.1f} for 12; half size {100 * z[0] / q[0]:.1f} +- {100 * z[1] / q[0]:.1f} per cent')
pr, epr = Xn @ q, np.sqrt(np.sum(Xn @ Q * Xn, 1))
for i, j in enumerate(np.where(new)[0]):
    print(f'  exposure {E.expid[j]}, not used in the fit: forecast {pr[i]:.2f} +- {epr[i]:.2f}, seen {b[j]:.2f} +- {eb[j]:.2f}')
out['scaled_line'] = dict(half_size=[round(float(z[0] / q[0]), 4), round(float(z[1] / q[0]), 4)], unseen=[[int(E.expid[j]), round(float(pr[i]), 3), round(float(epr[i]), 3), round(float(b[j]), 3), round(float(eb[j]), 3)] for i, j in enumerate(np.where(new)[0])])

# ---------- one Keck exposure of 6 October 2021, never used above ----------
K_ = pd.read_csv('keck.csv')
tk, tek = 59493.29272, 600 / 86400   # middle of the exposure, barycentric; length
Xk = np.column_stack([[1.0]] + [waves(np.array([tk]), F, h, np.array([tek])) for h in (1, 2)])
al_ = np.ones(len(t), bool)
q, Q, _ = fit(X((1, 2), al_), s, es)
fk, efk = float((Xk @ q)[0]), float(np.sqrt((Xk @ Q @ Xk.T)[0, 0]))
Sf, Se = np.array([S[f'flux_{i}'] for i in E.expid], float), np.array([S[f'err_{i}'] for i in E.expid], float)
v = np.where(Se > 0, 1 / np.where(Se > 0, Se, 1) ** 2, 0)
avg_ = (Sf * v).sum(0) / np.maximum(v.sum(0), 1e-12)   # average DESI spectrum: only its smooth part beside the lines is used
B_ = np.sum(A[:, :, 1] ** -2, 0) ** -.5   # error of each line in all DESI exposures together
ks = {}
for how in ('straight continuum', 'continuum shaped like that of DESI'):
    r = []
    for a, (l, h, c1, c2) in LINES.items():
        g = K_[(K_.wavelength_A - l).abs() < c2 + 60]
        x, f, e = g.wavelength_A.to_numpy(float) - l, g.counts.to_numpy(float), g.err.to_numpy(float)
        ok = e > 0   # -1: pixels hit by a cosmic ray
        if how != 'straight continuum':
            k = ok & (np.abs(x) > h)
            z = np.polyval(np.polyfit(x[k] / 100, f[k] / np.interp(x[k] + l, lam, avg_), 3 if c2 > 100 else 2), x / 100)
            f, e = f / z, np.where(ok, e / z, -1)
        side, core = ok & (np.abs(x) >= c1) & (np.abs(x) < c2), np.abs(x) < h
        m = np.column_stack([np.ones(len(x)), x]) @ fit([np.ones(side.sum()), x[side]], f[side], e[side])[0]
        u = np.interp(x, x[ok], (f / m)[ok])
        r.append([np.sum((np.gradient(x) * (1 - u))[core]), np.sqrt(np.sum((np.gradient(x) * np.where(ok, e, 0) / m)[core] ** 2))])
    r = np.array(r)
    for w_, wn in (((W / r[:, 1]) ** 2, 'weights of Keck'), ((W / B_) ** 2, 'weights of DESI')):
        ks[how + ', ' + wn] = round(float(np.sum(r[:, 0] / W * w_) / w_.sum()), 3)
    print(f'Keck, {how}: areas', dict(zip(LINES, r[:, 0].round(1).tolist())))
print(f'Keck exposure at phase {(tk - T0) * F % 1:.2f}: forecast from the 19 DESI exposures {fk:.2f} +- {efk:.2f} of the usual area; seen', ks)
out['keck'] = dict(phase=round((tk - T0) * F % 1, 3), forecast=[round(fk, 3), round(efk, 3)], seen=ks)

# ---------- do the lines move? ----------
S = pd.read_csv('spectra_target.csv')
lam = S.wavelength_A.to_numpy(float)
flat, tem = {}, {}
for a in ('Ha', 'Hb', 'Hg'):
    l, h, c1, c2 = LINES[a]
    x = lam - l
    k = np.abs(x) < c2
    y, v = [], []
    for i in E.expid:
        f, e = S[f'flux_{i}'].to_numpy(float), S[f'err_{i}'].to_numpy(float)
        q = (np.abs(x) >= c1) & k & (e > 0)
        m = np.column_stack([np.ones(len(x)), x]) @ fit([np.ones(q.sum()), x[q]], f[q], e[q])[0]
        y.append((f / m)[k])
        v.append(np.where(e > 0, m / np.where(e > 0, e, 1), 0)[k] ** 2)
    y, v, x = np.array(y), np.array(v), x[k]
    flat[a], tem[a] = (x, y, v), []
    for i in range(len(E)):   # average line of the other exposures (its own noise would pull a shift to zero), made symmetric
        o = np.arange(len(E)) != i
        d = 1 - (y[o] * v[o]).sum(0) / np.maximum(v[o].sum(0), 1e-12)
        tem[a].append(.5 * (d + np.interp(-x, x, d)))


def velocities(data):
    """shift of the given lines together in each exposure (km/s): average line, free depth and continuum"""
    vg = np.arange(-1500, 1501, 25.)
    chi2 = np.zeros((len(E), len(vg)))
    for a, (x, y, v) in data.items():
        k = np.abs(x) < LINES[a][1] + 20
        for j, u in enumerate(vg):
            for i in range(len(E)):
                m = np.interp((x[k] + LINES[a][0]) / (1 + u / 299792.458) - LINES[a][0], x, tem[a][i])
                chi2[i, j] += fit([np.ones(k.sum()), x[k] / 100, -m], y[i, k], np.maximum(v[i, k], 1e-12) ** -.5)[2]
    r = []
    for z in chi2:
        j = np.clip(z.argmin(), 4, len(vg) - 5)
        p = np.polyfit(vg[j - 4:j + 5] - vg[j], z[j - 4:j + 5], 2)
        r.append((vg[j] - p[1] / 2 / p[0], p[0] ** -.5))
    return np.array(r).T


def wave_v(v, e, f=F):
    """size of a velocity wave at f, its error (widened to the scatter left over), and the chi-square gain"""
    q, Q, x1 = fit([np.ones(len(t)), waves(t, f, 1, te)], v, e)
    z = size(q, Q, 1)
    return z[0], z[1] * np.sqrt(max(x1 / (len(t) - 3), 1)), fit([np.ones(len(t))], v, e)[2] - x1


v, ev = velocities(flat)
r = wave_v(v, ev)
rnd = np.array([wave_v(v, ev, f)[2] for f in rng2.uniform(5, 40, 2000)])
each = {a: wave_v(*velocities({a: flat[a]})) for a in flat}
print(f'velocity wave at the full cycle, H alpha to H gamma together: {r[0]:.0f} +- {r[1]:.0f} km/s; {100 * np.mean(rnd >= r[2]):.0f} per cent of random periods do as well; line by line', {a: f'{z[0]:.0f} +- {z[1]:.0f}' for a, z in each.items()})
m2 = 0.841   # solar masses, Kilic et al. 2026; a companion of the same mass, orbit seen edge-on
K = 212.9 * (P / 1440) ** (-1 / 3) * m2 / (2 * m2) ** (2 / 3)
pl, avg = {}, {a: np.mean(tem[a], 0) for a in tem}
for a, (x, y, w_) in flat.items():
    u = K * np.sinc(F * te) * np.cos(2 * np.pi * F * (t - T0))
    pl[a] = (x, np.array([1 - s[i] * np.interp((x + LINES[a][0]) / (1 + u[i] / 299792.458) - LINES[a][0], x, avg[a]) for i in range(len(t))]) + rng2.normal(size=y.shape) * np.where(w_ > 0, np.maximum(w_, 1e-12) ** -.5, 0), w_)
r2 = wave_v(*velocities(pl))
print(f'a companion as heavy as the star would give {K:.0f} km/s; planted with the real noise it comes back as {r2[0]:.0f} +- {r2[1]:.0f}')
out['velocity_wave_kms'] = [round(float(r[0]), 1), round(float(r[1]), 1), round(float(np.mean(rnd >= r[2])), 3)]
out['velocity_wave_each_line_kms'] = {a: [round(float(z[0]), 1), round(float(z[1]), 1)] for a, z in each.items()}
out['velocity_equal_mass_kms'] = [round(float(K), 1), round(float(r2[0]), 1), round(float(r2[1]), 1)]
T = pd.DataFrame(dict(expid=E.expid, use=E.use, mjd_tdb_mid=t, phase=((t - T0) * F % 1).round(4), strength=s.round(4), err=es.round(4), **{f'{n}_A': A[:, j, 0].round(2) for j, n in enumerate(LINES)}, **{f'{n}_err': A[:, j, 1].round(2) for j, n in enumerate(LINES)}))
T.to_csv('line_areas.csv', index=False)
json.dump(out, open('numbers.json', 'w'), indent=1)
