"""Gravity, line velocities, helium and the spin and orbit limits of WDJ1926-0034 from the 20 Keck LRIS blue exposures.
Run in this folder:  uv run --with numpy python check_spectrum.py          (under a minute)
Reads keck_exposures.csv, keck_exposure_times.csv, model_lines.csv and epochs.csv (see README.md); writes velocities.csv."""
import csv, numpy as np
C = 299792.458; rng = np.random.default_rng(1)
def table(n): R = list(csv.DictReader(open(n))); return {k: np.array([float(r[k]) if k != 'archive_file' and k != 'band' else r[k] for r in R]) for k in R[0]}
X, T, M, Z = (table(n + '.csv') for n in ('keck_exposures', 'keck_exposure_times', 'model_lines', 'epochs'))
N = len(T['exposure']); t = T['mid_time_bjd_tdb']; mw = M['wavelength_air_A']; W0 = X['wavelength_air_A']
W = np.array([(W0 + d) * (1 + v / C) for d, v in zip(T['wavelength_shift_A'], T['barycentric_correction_km_s'])])       # air, seen from the centre of the solar system
F, E, FN, EN = (np.array([X[f'{k}_{i + 1:02d}'] for i in range(N)]) for k in ('star', 'star_err', 'neighbour', 'neighbour_err'))
HE = ((4015, 4036), (4110, 4130), (4380, 4396), (4462, 4480), (4913, 4930), (3925, 3940), (3814, 3826))                 # helium lines and interstellar calcium: left out of the hydrogen fits
def good(w, a, b): m = (w > a) & (w < b); [m.__iand__(~((w > u) & (w < v))) for u, v in HE]; return m
def design(w, y, a, b, deg): return np.vander((w - (a + b) / 2) / (b - a) * 2, deg + 1) * y[:, None]                    # model times a free low polynomial: only line shapes count
def chi2(w, f, e, mod, v, win, masks=None):
    s = 0
    for k, (a, b, d) in win.items():
        m = good(w, a, b) if masks is None else masks[k]; A = design(w[m], np.interp(w[m], mw * (1 + v / C), mod), a, b, d) / e[m][:, None]; r = f[m] / e[m]; s += ((r - A @ np.linalg.lstsq(A, r, rcond=None)[0]) ** 2).sum()
    return s
def coadd(F, E, idx, shift=None):                               # mean spectrum on the scale of the middle exposure, outliers over 4 sigma left out
    g = W[N // 2]; sh = np.zeros(N) if shift is None else shift; Y = np.array([np.interp(g, W[i] * (1 - sh[i] / C), F[i]) for i in idx]); S = np.array([np.interp(g, W[i] * (1 - sh[i] / C), E[i]) for i in idx])
    b = (g > 4150) & (g < 5100); q = np.array([np.average(y[b], weights=1 / s[b] ** 2) for y, s in zip(Y, S)]); q /= q.mean(); Y /= q[:, None]; S /= q[:, None]; w = 1 / S ** 2 * (abs(Y - np.median(Y, 0)) < 4 * S); return g, (w * Y).sum(0) / w.sum(0), 1 / np.sqrt(w.sum(0))
# light curve phase from ZTF (P and its change from check_period.py); 0 = light maximum
p = lambda x: 289.63102 * x + .5 * 7.35e-7 * x * x; k = np.array([b == 'ZTF g' for b in Z['band']]); a = 2 * np.pi * p(Z['bjd_tdb'][k] - 2459000.5); u = 1 / Z['err'][k]
c = np.linalg.lstsq(np.c_[np.ones(k.sum()), np.cos(a), np.sin(a)] * u[:, None], -u * Z['dmag'][k], rcond=None)[0]; phase = (p(t - 2459000.5) - np.arctan2(c[2], c[1]) / 2 / np.pi) % 1; P = 298.3104
if __name__ == '__main__':
    print('1. LINE SHAPES against pure-hydrogen models (chi-square; H-beta, H-gamma, H-delta and 3715-3925 A)')
    WIN = {'H-beta': (4771, 4951, 2), 'H-gamma': (4260, 4430, 2), 'H-delta': (4030, 4180, 2), 'H8 and up': (3715, 3925, 3)}; g, f, e = coadd(F, E, range(N))
    x2 = {n: min(chi2(g, f, e, M[n], v, WIN) for v in np.arange(-60, 121, 20.)) for n in M if n[0] == 'T'}; lo = min(x2.values()); n = sum(good(g, a, b).sum() - d - 1 for a, b, d in WIN.values())
    print(f'   {n} free points; ' + '; '.join(f'{k[1:6]} K log g {k[-3:]}: {v:.0f}' for k, v in x2.items()))
    print('2. VELOCITY at the ZTF period')
    RV = {'H-beta': (4781, 4941, 1), 'H-gamma': (4270, 4420, 1), 'H-delta': (4040, 4165, 1), 'H8 and up': (3715, 3925, 2), 'H-epsilon': (3950, 3995, 1)}; V = np.arange(-600, 601, 15.)
    def curves(F, E, mod, win, v0):
        out = {k: np.zeros((N, len(V))) for k in win}
        for i in range(N):
            m = (W[i] > 3710) & (W[i] < 5000); s = max(1, 1.4826 * np.median(abs(np.diff(F[i][m])) / np.hypot(E[i][m][1:], E[i][m][:-1]))); e = E[i] * s
            for k, (a, b, d) in win.items():
                q = good(W[i], a, b); A = design(W[i][q], np.interp(W[i][q], mw * (1 + v0 / C), mod), a, b, d) / e[q][:, None]; r = F[i][q] / e[q]; ok = abs(r - A @ np.linalg.lstsq(A, r, rcond=None)[0]) < 4.5; j = np.where(q)[0][ok]; mk = np.zeros(len(q), bool); mk[j] = True
                out[k][i] = [chi2(W[i], F[i], e, mod, v0 + v, {k: (a, b, d)}, {k: mk}) for v in V]
        return out
    def velocity(x): L = np.exp(-.5 * (x - x.min(1, keepdims=True))); L /= L.sum(1, keepdims=True); v = (L * V).sum(1); return v, np.sqrt((L * (V - v[:, None]) ** 2).sum(1))
    def gain(v, s, ph):                                         # chi-square gain of a sine over a constant, for one or many orders of the exposures
        v, s = np.atleast_2d(v), np.atleast_2d(s); w = 1 / s ** 2; B = np.c_[np.ones(N), np.cos(2 * np.pi * ph), np.sin(2 * np.pi * ph)]; G = np.einsum('ki,ia,ib->kab', w, B, B); h = np.einsum('ki,ia->ka', w * v, B); q = np.linalg.solve(G, h[..., None])[..., 0]; return (q * h).sum(1) - h[:, 0] ** 2 / G[:, 0, 0], q, np.linalg.inv(G)
    def wave(label, v, s, n=20000):
        d, q, cv = gain(v, s, phase); d, q, cv = d[0], q[0], cv[0]; K = np.hypot(*q[1:]); u = q[1:] / K; eK = np.sqrt(u @ cv[1:, 1:] @ u); sm = np.sinc(60 / P); o = np.argsort(rng.random((n, N)), 1); ch = ((gain(v[o], s[o], phase)[0] >= d).sum() + 1) / (n + 1)
        print(f'   {label:34s} half-swing {K / sm:4.0f} +- {eK / sm:.0f} km/s, fastest away {np.arctan2(q[2], q[1]) / 2 / np.pi % 1:.2f} cycle after light maximum, gain {d:4.1f}, chance {ch:.4f}'); return K / sm, d
    S = curves(F, E, M['T30000_logg5.5'], RV, 25.); four = [k for k in RV if k != 'H-epsilon']
    v, s = velocity(sum(S.values())); wave('all lines', v, s); wave('all but H-epsilon', *velocity(sum(S[k] for k in four))); wave('all but H-beta', *velocity(sum(S[k] for k in RV if k != 'H-beta')))
    for k in four: wave('   ' + k + ' alone', *velocity(S[k]))
    wave('   H-gamma and H-delta', *velocity(S['H-gamma'] + S['H-delta']))
    g, fn, en = coadd(FN, EN, range(N)); keep, mw_, HE_ = M, mw, HE; mw, HE = g, (); nb = np.interp(mw, g, fn)
    vn, sn = velocity(sum(curves(FN, EN, nb, {'a': (3900, 4200, 3), 'b': (4250, 4480, 3), 'c': (4800, 5050, 3)}, 0.).values())); mw, HE = mw_, HE_; wave('neighbour on the slit', vn, sn)
    per = 1 / np.linspace(1 / 900, 1 / 176, 300); o = np.argsort(rng.random((400, N)), 1); a = [(t - t[0]) * 86400 / q for q in per]; free = np.array([gain(v, s, q)[0][0] for q in a]); sh = np.max([gain(v[o], s[o], q)[0] for q in a], 0)
    print(f'   any period from 176 to 900 s: best {per[free.argmax()]:.0f} s, gain {free.max():.1f}; {(sh >= free.max()).mean() * 100:.0f} percent of shuffled orders do as well at some period (README.md: another reduction finds 321 s)')
    with open('velocities.csv', 'w') as h: h.write('phase_after_light_maximum,star_km_s,star_error,neighbour_km_s,neighbour_error\n' + ''.join('%.3f,%.0f,%.0f,%.0f,%.0f\n' % r for r in zip(phase, v, s, vn, sn)))
    print('3. HELIUM (equivalent widths in A, absorption positive; errors scaled to 200 random places between the lines)')
    def ew(w, f, e, l, h=6., o=30.): m = abs(w - l) < o; a = m & (abs(w - l) > h + 3); q = np.polyval(np.polyfit(w[a] - l, f[a], 1, w=1 / e[a]), w - l); k = abs(w - l) <= h; d = np.gradient(w); return ((1 - f / q) * d)[k].sum(), np.sqrt(((e / q * d)[k] ** 2).sum())
    L = {'He I 4026': 4026.2, 'He I 4471': 4471.5, 'He II 4686': 4685.7}; w = g / (1 + 25 / C); R = []
    while len(R) < 200:
        l = rng.uniform(3950, 5070)
        if min(abs(l - q) for q in (4101.7, 4340.5, 4861.3, 3970.1)) > 45 and min(abs(l - q) for q in list(L.values()) + [4921.9, 5015.7]) > 18: q = ew(w, f, e, l); R.append(q[0] / q[1])
    sc = max(1, 1.4826 * np.median(abs(np.array(R) - np.median(R))))
    for k, l in L.items(): q = ew(w, f, e, l); print(f'   {k}: {q[0]:.2f} +- {q[1] * sc:.2f}')
    print('4. SHORTEST SPIN AND ORBIT for a star of this gravity (minutes; the cycle is 4.97)')
    G, Ms = 6.674e-8, 1.989e33
    for lg in (5.2, 5.4, 5.6, 6.0):
        r = [(2 * np.pi * (G * m * Ms) ** .25 / 10 ** (.75 * lg) / 60, .35 * 1440 / np.sqrt(m * Ms / (4 / 3 * np.pi * (G * m * Ms / 10 ** lg) ** 1.5))) for m in (.2, .5)]; print(f'   log g {lg}, 0.2 to 0.5 solar masses: breaks up when spinning faster than once in {r[0][0]:.0f} to {r[1][0]:.0f}; overflows in orbits shorter than {r[0][1]:.0f} to {r[1][1]:.0f}')
    for m in (.2, .5): print(f'   {m} solar masses: 298 s as a spin needs log g over {np.log10((2 * np.pi * (G * m * Ms) ** .25 / P) ** (4 / 3)):.1f}, as an orbit over {np.log10(G * m * Ms * ((.35 * 86400 / P) ** 2 * 4 / 3 * np.pi / m / Ms) ** (2 / 3)):.1f}')
