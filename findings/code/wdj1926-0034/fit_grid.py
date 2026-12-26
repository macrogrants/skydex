"""Temperature and gravity from the full grid of pure-hydrogen model spectra, for the star, for its bright and faint half-cycles, and for two published pulsators as a check.
The grid itself is not ours and is not attached: "TMAP (Grid 2)", from the SVO theory server, https://svo2.cab.inta-csic.es/theory/newov2/index.php?models=tmap2
(Werner & Dreizler 1999; Werner et al. 2003; Rauch & Deetjen 2003). Save each model as <temperature>_<log g>.txt, e.g. 30000_5.5.txt: wavelength in air (A), flux.
Run in this folder:  uv run --with numpy,scipy python fit_grid.py <folder with the models>       (under a minute; writes chi2_map.csv and temperature_by_phase.csv)"""
import sys, glob, os, csv, numpy as np
from scipy.ndimage import gaussian_filter1d, convolve1d
from check_spectrum import *
WIN = {'H-beta': (4771, 4951, 2), 'H-gamma': (4260, 4430, 2), 'H-delta': (4030, 4180, 2), 'H8 and up': (3715, 3925, 3)}; x = np.arange(3700, 5061, 1.); D = {}
for f in glob.glob(sys.argv[1] + '/*.txt'):
    T0, l = map(float, os.path.basename(f)[:-4].split('_'))
    if 22000 <= T0 <= 38000 and l >= 4.5: w, y = np.loadtxt(f).T; k = np.arange(3650, 5110, .25); D[T0, l] = np.interp(x, k, np.log(gaussian_filter1d(np.interp(k, w, y), 4.2 / 2.3548 / .25)))
Ts, Gs = (np.array(sorted({k[i] for k in D})) for i in (0, 1)); cube = np.array([[D[a, b] for b in Gs] for a in Ts]); tt, gg = np.arange(22000, 38001, 500.), np.arange(4.5, 9.01, .1)
from scipy.interpolate import make_interp_spline
fine = np.exp(make_interp_spline(Ts, make_interp_spline(Gs, cube, axis=1)(gg), axis=0)(tt))
def surface(w, f, e, v, win=WIN):                                # chi-square for every temperature and gravity
    s = np.zeros((len(tt), len(gg)))
    for a, b, d in win.values():
        m = good(w, a, b); q = np.clip((w[m] / (1 + v / C) - x[0]), 0, len(x) - 2); i = q.astype(int); Y = fine[:, :, i] * (1 - q + i) + fine[:, :, i + 1] * (q - i); A = np.vander((w[m] - (a + b) / 2) / (b - a) * 2, d + 1)[None, None] * (Y / Y.mean(2, keepdims=True) / e[m])[..., None]; r = f[m] / e[m]
        G = np.einsum('abki,abkj->abij', A, A); h = np.einsum('abki,k->abi', A, r); s += r @ r - (np.linalg.solve(G, h[..., None])[..., 0] * h).sum(2)
    return s
def fit(w, f, e, win=WIN, v=None):
    if v is None:
        v = 0.; i = np.argmin(abs(tt - 30000)), np.argmin(abs(gg - 5.4))
        for st in (40., 10.):
            q = v + st * np.arange(-8, 9); mw0 = np.exp(np.log(fine[i])); c = [sum(_c(w, f, e, mw0, u, k) for k in win.values()) for u in q]; v = q[int(np.argmin(c))]
    s = surface(w, f, e, v, win); n = sum(good(w, a, b).sum() - d - 1 for a, b, d in win.values()) - 3; L = np.exp(-.5 * (s - s.min()) / max(1, s.min() / n)); L /= L.sum(); T1, g1 = (L.sum(1) * tt).sum(), (L.sum(0) * gg).sum(); return T1, np.sqrt((L.sum(1) * (tt - T1) ** 2).sum()), g1, np.sqrt((L.sum(0) * (gg - g1) ** 2).sum()), v, s, n
def _c(w, f, e, y, v, k): a, b, d = k; m = good(w, a, b); A = np.vander((w[m] - (a + b) / 2) / (b - a) * 2, d + 1) * (np.interp(w[m], x * (1 + v / C), y) / e[m])[:, None]; r = f[m] / e[m]; return ((r - A @ np.linalg.lstsq(A, r, rcond=None)[0]) ** 2).sum()
show = lambda n, r: print(f'{n:34s} {r[0]:6.0f} +- {r[1]:4.0f} K   log g {r[2]:.2f} +- {r[3]:.2f}   velocity {r[4]:+.0f}   chi2 {r[5].min():.0f} for {r[6]}', flush=True)
w, f, e = coadd(F, E, range(N)); R = fit(w, f, e); show('WDJ1926-0034', R); s = R[5]
print('   chi2 worse by, at the best temperature for each: ' + ', '.join(f'log g {l}: {s[:, abs(gg - l) < .01].min() - s.min():.0f}' for l in (4.5, 5., 6., 6.5, 7., 7.5, 8.)))
for k in WIN: show('   without ' + k, fit(w, f, e, {a: b for a, b in WIN.items() if a != k}, R[4]))
np.savetxt('chi2_map.csv', np.c_[tt, s[:, ::5]], fmt=['%.0f'] + ['%.1f'] * len(gg[::5]), delimiter=',', header='temperature_K,' + ','.join(f'logg{l:.1f}' for l in gg[::5]), comments='')
keep = fine                                                     # could a disc or fast rotation, or extra featureless light, imitate a low gravity?
for vr in (400, 600):
    n = int(4300 * vr / C); u = np.arange(-n, n + 1) / (4300 * vr / C); ker = np.sqrt(np.clip(1 - u ** 2, 0, 1)); fine = convolve1d(keep, ker / ker.sum(), axis=2, mode='nearest'); q = surface(w, f, e, R[4]).min() - s.min(); print(f'   lines broadened by {vr} km/s: worse by {q:.0f}')
for ex in (.1, .25, .5): fine = keep + ex * np.median(keep, axis=2, keepdims=True); q = surface(w, f, e, R[4]); i = np.unravel_index(q.argmin(), q.shape); print(f'   featureless light of {ex:.0%} of the star added: worse by {q.min() - s.min():.0f} (then {tt[i[0]]:.0f} K, log g {gg[i[1]]:.1f})')
fine = keep
B = []
for _ in range(100): a = fit(*coadd(F, E, rng.integers(0, N, N)), v=R[4]); B.append((a[0], a[2]))
print('   exposures drawn at random, 100 times: %.0f +- %.0f K, log g %.2f +- %.2f' % (*np.array([np.mean(B, 0), np.std(B, 0)]).T.ravel(),))
wave = 80 * np.sinc(60 / P) * np.cos(2 * np.pi * (phase - .75))           # the velocity wave is taken out first
half = lambda ph: [fit(*coadd(F, E, np.where((abs((ph - c + .5) % 1 - .5) <= .25))[0], wave), v=R[4])[0] for c in (0, .5)]
a = half(phase); q = np.array([(lambda z: z[0] - z[1])(half(rng.permutation(phase))) for _ in range(200)]); print(f'bright half-cycle {a[0]:.0f} K, faint half {a[1]:.0f} K, difference {a[0] - a[1]:.0f}; shuffled exposures: scatter {q.std():.0f}, {(q >= a[0] - a[1]).sum()} of 200 as large')
with open('temperature_by_phase.csv', 'w') as h:
    h.write('phase_after_light_maximum,exposures,temperature_K,error_K\n')
    for c in np.arange(5) / 5: i = np.where(abs((phase - c + .5) % 1 - .5) <= .1)[0]; r = fit(*coadd(F, E, i, wave), v=R[4]); h.write(f'{c:.1f},{len(i)},{r[0]:.0f},{r[1]:.0f}\n'); print(f'   phase {c:.1f}: {r[0]:.0f} +- {r[1]:.0f} K')
K = list(csv.DictReader(open('check_star_spectra.csv'))); U = list(csv.DictReader(open('check_star_velocities.csv')))
for n, per, pub in (('high-gravity-BLAP-2', 363.16, '31,400 K, 5.41, 50.0 +- 7.0 km/s'), ('high-gravity-BLAP-3', 438.83, '31,600 K, 5.33, 43.3 +- 6.5 km/s')):
    show(n, fit(*(np.array([float(r[c]) for r in K if r['star'] == n]) for c in ('wavelength_air_A', 'counts', 'error')))); tb, vb, sb = (np.array([float(r[c]) for r in U if r['star'] == n]) for c in ('mid_time_bjd_tdb', 'velocity_km_s', 'error_km_s')); a = 2 * np.pi * (tb - tb[0]) * 86400 / per; A = np.c_[np.ones(len(a)), np.cos(a), np.sin(a)] / sb[:, None]; c = np.linalg.lstsq(A, vb / sb, rcond=None)[0]; cv = np.linalg.inv(A.T @ A); r = max(1, np.sqrt(((vb / sb - A @ c) ** 2).sum() / (len(a) - 3))); print(f'   velocity half-swing {np.hypot(*c[1:]) / np.sinc(45 / per):.0f} +- {np.sqrt(np.trace(cv[1:, 1:]) / 2) * r:.0f} km/s; published (Kupfer et al. 2019): {pub}')
