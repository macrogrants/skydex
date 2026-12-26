"""Line positions in the two example spectra (examples.csv): does one redshift explain the claimed [O II] line and the others? usage: uv run --with numpy python measure_examples.py
Narrow lines: Gaussian of free centre (within 300 km/s), width 60-200 km/s, on a straight continuum over +-60 A. Broad lines: centre free within 60 A, Gaussian width 15-60 A, continuum over +-250 A. The noise is scaled to the scatter of the fit.
Control: the same fit at 200 wavelengths without a known line (narrow lines), S/N reached by chance."""
import os, numpy as np
D = np.genfromtxt(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'examples.csv'), delimiter=',', skip_header=1); w = D[:, 0]; C = 299792.458
N = {'[O II] 3728.6': 3728.6, '[Ne III] 3869.9': 3869.9, 'H-beta 4862.7': 4862.7, '[O III] 4960.3': 4960.3, '[O III] 5008.2': 5008.2, 'H-alpha 6564.6': 6564.6, '[N II] 6585.3': 6585.3, '[S II] 6718.3': 6718.3, '[S II] 6732.7': 6732.7}

def fit(y, e, L, half, shifts, widths, mask=()):
    m = (abs(w - L) < half) & np.isfinite(e) & np.isfinite(y)
    for q in mask: m &= abs(w - q) > 8
    if m.sum() < 30: return None
    x = w[m] - L; s = 1 / e[m]; best = None
    for d in shifts:
        for sg in widths:
            A = np.c_[np.ones_like(x), x, np.exp(-.5 * ((x - d) / sg)**2)] * s[:, None]; c, *_ = np.linalg.lstsq(A, y[m] * s, rcond=None); r = y[m] * s - A @ c; k = r @ r
            if c[2] > 0 and (best is None or k < best[0]): best = (k, d, sg, c[2], np.sqrt(np.linalg.inv(A.T @ A)[2, 2] * max(1, k / (m.sum() - 5))))
    return best and (L + best[1], best[2], best[3] / best[4])

def narrow(y, e, L, mask=()):
    return fit(y, e, L, 60, np.arange(-300, 301, 20) / C * L, np.array([60, 90, 130, 200]) / C * L, mask)

y, e = D[:, 1], D[:, 2]; z = .15420; zf = .05317
print('DESI-110.0694+45.4716, published: foreground 0.0532, [O II] at 1.0321. Lines at one redshift near', z)
for n, l in N.items():
    r = narrow(y, e, l * (1 + z), [q * (1 + z) for q in N.values() if 0 < abs(q - l) * (1 + z) < 60] + [q * (1 + zf) for q in N.values() if abs(q * (1 + zf) - l * (1 + z)) < 60])
    print(f'  {n:16s} found at {r[0]:7.1f} A, redshift {r[0]/l-1:.5f}, S/N {r[2]:.1f}')
rng = np.random.default_rng(1); K = [l * (1 + q) for q in (z, zf) for l in list(N.values()) + [3426.9, 3968.9, 4102.9, 4341.7, 4364.4, 5877.2, 6302.0, 6365.5, 6549.9, 7137.8, 7322., 7332., 8500., 8544., 9071.1]]; sn = []
while len(sn) < 200:
    L = rng.uniform(4200, 9300)
    if min(abs(L - k) for k in K) > 25:
        r = narrow(y, e, L, K); sn.append(r[2] if r else 0)
print('  chance fits: median S/N %.1f, 99%% below %.1f' % (np.median(sn), np.percentile(sn, 99)))

y, e = D[:, 3], D[:, 4]; z = 1.0605; print('DESI-030.8554-10.3856, published: foreground 0.2038, [O II] at 1.0605. Lines at', z)
r = narrow(y, e, 3728.6 * (1 + z)); print(f'  [O II] 3728.6 (narrow) found at {r[0]:7.1f} A, redshift {r[0]/3728.6-1:.4f}, S/N {r[2]:.1f}')
for n, l in {'Mg II 2799.5': 2799.5, 'H-gamma 4341.7': 4341.7}.items():
    r = fit(y, e, l * (1 + z), 250, np.arange(-60, 61, 4.), (15, 20, 30, 40, 50, 60)); print(f'  {n:14s} (broad)  found at {r[0]:7.1f} A, redshift {r[0]/l-1:.4f}, S/N {r[2]:.1f}, width {2.355*r[1]/r[0]*C:.0f} km/s FWHM')
