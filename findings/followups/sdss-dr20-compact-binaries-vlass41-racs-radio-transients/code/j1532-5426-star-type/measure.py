"""J153247.9-542631 and J051805.3-695836: the numbers of the follow-up, from the files in this folder (about a minute).
usage: uv run --with numpy,scipy python measure.py"""
import os
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

HERE = os.path.dirname(os.path.abspath(__file__))
C = 299792.458
PIXEL = C * np.log(10) * 1e-4            # SDSS pixel, km/s
BJD = (2460547.471344, 2460548.483641)   # middle of the two SDSS exposures, BJD_TDB
SKY = (5578.89, 6302.05, 7342.9, 8829.5)  # night-sky lines, vacuum


def table(name):
    return np.genfromtxt(os.path.join(HERE, name), delimiter=',', names=True, dtype=None, encoding='utf-8')


def sky(w, s, line):
    """centre of one night-sky line, km/s from its rest wavelength"""
    m = abs(w / line - 1) * C < 900
    f = s[m] - np.percentile(s[m], 20)
    u = (w[m] / line - 1) * C
    k = int(np.argmax(f))
    j = slice(max(k - 4, 0), k + 5)
    g = np.clip(f[j], 0, None)
    return (u[j] * g).sum() / g.sum()


# ---------------------------------------------------------------- 1. velocities against one model spectrum
s = table('spectra.csv')
w = s['wavelength']
model = table('template.csv')
LM = np.log(model['wavelength'])
BLUE = [(3820, 4000, 3), (4000, 4420, 4), (4420, 4740, 4), (4740, 5000, 3), (5000, 5560, 4)]
RED = [(6100, 6270, 2), (6350, 6850, 3), (8400, 8890, 4)]
REG = {'everything': BLUE + RED, 'blue half': BLUE, 'red half': RED,
       'hydrogen': [(4000, 4200, 3), (4240, 4440, 3), (4740, 4990, 3), (6450, 6680, 3)],
       'metal lines': [(4150, 4270, 2), (4400, 4760, 4), (5000, 5560, 4)]}
MASK = [(5570, 5585), (5885, 5905), (6275, 6325), (6865, 6965)]
SMOOTH = {}


def misfit(f, iv, v, sig, regions):
    """chi2 of one exposure against the model moved to v and blurred by sig, times a polynomial in each region"""
    if sig not in SMOOTH:
        SMOOTH[sig] = gaussian_filter1d(model['flux'], sig / 30)
    chi = n = 0
    for lo, hi, order in regions:
        k = (w > lo) & (w < hi) & (iv > 0)
        for p, q in MASK:
            k &= ~((w > p) & (w < q))
        t = np.interp(np.log(w[k]) - v / C, LM, SMOOTH[sig])
        M = np.polynomial.chebyshev.chebvander((2 * w[k] - lo - hi) / (hi - lo), order) * (t * np.sqrt(iv[k]))[:, None]
        y = f[k] * np.sqrt(iv[k])
        r = y - M @ np.linalg.lstsq(M, y, rcond=None)[0]
        chi += np.minimum(r**2, 25).sum()
        n += k.sum()
    return chi, n


def velocity(f, iv, regions):
    v0 = min((misfit(f, iv, v, q, regions)[0], v, q) for v in np.arange(-600, 601, 20.) for q in (80, 110, 140))[1]
    sig = min((misfit(f, iv, v0, q, regions)[0], q) for q in range(40, 200, 10))[1]
    vs = np.arange(v0 - 40, v0 + 41, 4.)
    X = np.array([misfit(f, iv, v, sig, regions)[0] for v in vs])
    j = int(np.clip(X.argmin(), 4, len(vs) - 5))
    c = np.polyfit(vs[j - 4:j + 5] - vs[j], X[j - 4:j + 5], 2)
    return vs[j] - c[1] / 2 / c[0], np.sqrt(max(1, X[j] / misfit(f, iv, vs[j], sig, regions)[1]) / c[0])


print('1. Velocities, km/s')
for name, r in REG.items():
    a, b = velocity(s['flux1'], s['ivar1'], r), velocity(s['flux2'], s['ivar2'], r)
    print(f'   {name:12s} {a[0]:7.1f} +- {a[1]:4.1f}   {b[0]:6.1f} +- {b[1]:4.1f}   change {b[0] - a[0]:.1f} +- {np.hypot(a[1], b[1]):.1f}')
    if name == 'everything':
        V2 = b[0]
print('   night-sky lines, change:', [round(float(sky(w, s['sky2'], l) - sky(w, s['sky1'], l)), 1) for l in SKY])
err = [velocity(np.roll(s['flux2'], n), np.roll(s['ivar2'], n), REG['everything'])[0] - V2 - n * PIXEL for n in (-5, -2, 1, 3)]
print('   planted shifts of -345, -138, 69 and 207 km/s come back with errors of', [round(float(x), 1) for x in err])

# ---------------------------------------------------------------- 2. light curve and orbital phase
L = table('lightcurve.csv')
T0 = 2459000.
P_GUESS = 0.283461
ALL = list(dict.fromkeys(L['band']))
FLOOR = {'G': .004, 'BP': .012, 'RP': .012, 'Ks': .03}


def design(t, f, n=3):
    p = 2 * np.pi * f * (t - T0)
    return np.column_stack([np.ones_like(t)] + [g(k * p) for k in range(1, n + 1) for g in (np.cos, np.sin)])


def fit(t, y, e, f):
    M = design(t, f)
    c = np.linalg.lstsq(M / e[:, None], y / e, rcond=None)[0]
    return c, (y - M @ c) / e


D = {}
for b in ALL:
    m = L['band'] == b
    t, y, e = (L[k][m].astype(float) for k in ('bjd_tdb', 'flux', 'error'))
    e = np.hypot(e, FLOOR.get(b, 0))
    for _ in range(4):                   # drop points far off the folded curve
        r = fit(t, y, e, 1 / P_GUESS)[1]
        k = abs(r) < 4.5 * max(1, 1.4826 * np.median(abs(r)))
        t, y, e = t[k], y[k], e[k]
    D[b] = t, y, e
print('\n2. Light curve')
free = np.arange(1.0, 12.0, 5e-5)
for b in ('G', 'Ks'):
    t, y, e = D[b]
    d = (y - np.average(y, weights=1 / e**2)) / e**2
    pw = np.concatenate([abs(np.exp(2j * np.pi * np.outer(q, t - T0)) @ d) ** 2 for q in np.array_split(free, 200)])
    print(f'   {b}: strongest wave in a free search {free[pw.argmax()]:.4f} per day; twice per orbit is {2 / P_GUESS:.4f}')


F = 1 / P_GUESS
E = []                                   # time of maximum light in each data set, in cycles after a common clock
for b in ALL:
    t, y, e = D[b]
    half = np.median(t)
    for m in ((t < half, t >= half) if b in ('G', 'Ks') else (t > 0,)):
        c, r = fit(t[m], y[m], e[m], F)
        M = design(t[m], F) / e[m][:, None]
        v = np.linalg.inv(M.T @ M) * max(1, (r**2).sum() / (m.sum() - 7))
        E.append((t[m].mean(), np.arctan2(c[4], c[3]) / (4 * np.pi),
                  np.sqrt(c[4]**2 * v[3, 3] + c[3]**2 * v[4, 4] - 2 * c[3] * c[4] * v[3, 4]) / (c[3]**2 + c[4]**2) / (4 * np.pi)))
E = np.array(E)
for name, k in (('Gaia and VIRAC2', len(E) - 4), ('with TESS', len(E))):
    x, q, e = (E[:k, 0] - T0) * F, E[:k, 1], E[:k, 2]
    M = np.c_[np.ones(k), x] / e[:, None]
    c = np.linalg.lstsq(M, q / e, rcond=None)[0]
    v = np.linalg.inv(M.T @ M)
    P = P_GUESS * (1 + c[1])
    zero = T0 + c[0] * P                 # a light maximum
    chi = (((q - c[0] - c[1] * x) / e) ** 2).sum()
    g = fit(*D['G'], 1 / P)[0]
    low = [(design(np.array([zero + x * P]), 1 / P) @ g)[0] for x in (.25, .75)]
    if low[0] > low[1]:
        zero += P / 2                    # phase 0 = the maximum a quarter turn before the deeper minimum
    PH = [((t - zero) / P) % 1 for t in BJD]
    d = (BJD[0] - T0) * F
    print(f'   {name}: period {P:.8f} +- {np.sqrt(v[1, 1]) * P:.8f} d = {24 * P:.4f} h (chi2 {chi:.1f} for {k} times of maximum);'
          f' SDSS exposures at phase {PH[0]:.3f} and {PH[1]:.3f} +- {np.sqrt(v[0, 0] + v[1, 1] * d**2 + 2 * v[0, 1] * d):.3f}')
for b in ALL:
    t, y, e = D[b]
    c, r = fit(t, y, e, 1 / P)
    M = design(t, 1 / P) / e[:, None]
    v = np.linalg.inv(M.T @ M) * max(1, (r**2).sum() / (len(r) - 7))
    low = [(design(np.array([zero + x * P]), 1 / P) @ c)[0] / c[0] for x in (.25, .75)]
    size = f'{np.hypot(c[3], c[4]) / c[0]:.4f} +- {np.sqrt(v[3, 3]) / c[0]:.4f}' if b in FLOOR else 'not measured (blended light)'
    print(f'   {b:7s} {len(r):4d} points, half-size of the twice-per-orbit wave {size}; light at phase 0.25 {low[0]:.3f}, at 0.75 {low[1]:.3f}')
print('   phase 0 = light maximum before the deeper minimum. If that minimum shows the side facing the partner,')
print('   the star recedes fastest at phase 0 and approaches fastest at phase 0.5')

# ---------------------------------------------------------------- 3. orbit and masses
GRAV = 1.036149e-7                       # Msun per (d (km/s)^3)
print('\n3. Orbit and masses (circular orbit assumed)')
OUT = {}
for dv in (477., 482., 487., 492.):      # the measured 487 +- 5, and two errors low
    K = dv / (np.cos(2 * np.pi * PH[1]) - np.cos(2 * np.pi * PH[0]))
    OUT[dv] = GRAV * P * K**3
    print(f'   velocity change {dv:.0f}: K = {K:.0f} km/s, mass function (least partner mass for a visible star of no mass) {OUT[dv]:.3f} Msun')


def partner(fm, m1, tilt=90.):
    lo, hi = 0., 50.
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (m * np.sin(np.radians(tilt))) ** 3 / (m1 + m) ** 2 < fm else (lo, m)
    return (lo + hi) / 2


for m1 in (.17, .20, .25, .30, .33):
    m2 = partner(OUT[487.], m1)
    print(f'   visible star {m1:.2f}: partner {m2:.2f} +- {(partner(OUT[492.], m1) - partner(OUT[482.], m1)) / 2:.2f} Msun if seen edge-on'
          f' ({partner(OUT[477.], m1):.2f} two errors low), {partner(OUT[487.], m1, 60.):.2f} if tilted to 60 degrees')


def lobe_size(q):
    """radius of the Roche lobe of the visible star, in units of the orbit (Eggleton 1983); q = visible star / partner"""
    c = q ** (1 / 3)
    return .49 * c**2 / (.6 * c**2 + np.log(1 + c))


def star_mass(R, fill, fm):
    """mass of a star of radius R whose radius is this fraction of its Roche lobe (Eggleton 1983), orbit edge-on"""
    lo, hi = .02, 3.
    for _ in range(80):
        m1 = (lo + hi) / 2
        m2 = partner(fm, m1)
        a = 4.2083 * ((m1 + m2) * P**2) ** (1 / 3)      # Rsun
        lo, hi = (m1, hi) if a * lobe_size(m1 / m2) * fill < R else (lo, m1)
    return m1


# ---------------------------------------------------------------- 4. radius, and a normal star as the partner
KS, PLX, EBV = 14.846, .90, .23          # VIRAC2 Ks; parallax between the corrected DR3 and DR4 values, mas; reddening from a fit of the colours
dm = 5 * np.log10(1000 / PLX) - 5 + .30 * EBV
print('\n4. Radius and masses from the brightness')
for sp, teff, mks, rad in (('A7V', 7760, 1.702, 1.750), ('F0V', 7220, 1.836, 1.728)):   # Pecaut & Mamajek 2013, online table
    print(f'   per unit area as bright in Ks as a normal {sp} star ({teff} K): radius {rad * 10 ** (-.2 * (KS - dm - mks)):.2f} Rsun')
for R in (.46, .49, .52):
    print(f'   radius {R}: visible star {star_mass(R, 1, OUT[487.]):.2f} Msun with a full Roche lobe,'
          f' {star_mass(R, .95, OUT[487.]):.2f} at 95% and {star_mass(R, .9, OUT[487.]):.2f} at 90% of its mean radius')
print('   why the lobe must be nearly full: largest half-size of the twice-per-orbit wave (first-order formula, Morris 1985;')
print('   edge-on, limb darkening 0.5, strong gravity darkening 0.25, 0.6 micron, 7500 K; the wave measured in G is above)')
x = 14388 / (.6 * 7500)
for fill in (1, .95, .9, .8, .7):
    m1 = star_mass(.49, fill, OUT[487.])
    m2 = partner(OUT[487.], m1)
    wave = .15 * 15.5 * (1 + x / (4 * (1 - np.exp(-x)))) / 2.5 * m2 / m1 * (fill * lobe_size(m1 / m2)) ** 3
    print(f'      star at {100 * fill:.0f}% of the mean radius of its lobe: {wave:.3f}')
for sp, mass, mks in (('K5V', .70, 4.397), ('K4V', .73, 4.247), ('K2V', .82, 3.938)):      # the same table
    print(f'   a normal {sp} star of {mass:.2f} Msun would by itself appear at Ks {mks + dm:.2f}; the whole system has {KS:.2f}')

# ---------------------------------------------------------------- 5. the X-ray source
print('\n5. Distance from the published Chandra position (Tomsick et al. 2016, source 7, 90% error radius 2.31 arcsec)')
X = 15 * (15 + 32 / 60 + 47.81 / 3600), -(54 + 26 / 60 + 32.7 / 3600)
for name, ra, de in (('the star', 233.199381, -54.441918), ('infrared source, Ks 16.7', 233.199487, -54.442851),
                     ('neighbour, Ks 16.4', 233.199200, -54.443087), ('neighbour, Ks 15.0', 233.197940, -54.441508),
                     ('neighbour, Ks 13.8', 233.200291, -54.441222)):
    print(f'   {name:26s} {np.hypot((ra - X[0]) * np.cos(np.radians(de)), de - X[1]) * 3600:.2f} arcsec;'
          f' from the star {np.hypot((ra - 233.199381) * np.cos(np.radians(de)), de + 54.441918) * 3600:.2f}')

# ---------------------------------------------------------------- 6. the other row, J051805.3-695836
s = table('j0518_spectra.csv')
w = s['wavelength']


def lag(q, lo, hi):
    """change of velocity between the two exposures: cross-correlation at whole pixels, then a parabola through the peak"""
    z = []
    for d in (60607, 60673):
        f, iv = s[f'flux_{q}_{d}'].astype(float), s[f'ivar_{q}_{d}']
        bad = iv <= 0
        f[bad] = np.interp(w[bad], w[~bad], f[~bad])
        z.append(f / gaussian_filter1d(median_filter(f, 201), 40) - 1)
    i = np.flatnonzero((w > lo) & (w < hi))
    i = i[(i > 15) & (i < len(w) - 16)]
    ks = np.arange(-15, 16)
    R = np.array([((z[0][i] - z[0][i].mean()) * (z[1][i + k] - z[1][i + k].mean())).mean() for k in ks])
    j = int(np.clip(R.argmax(), 1, len(ks) - 2))
    return PIXEL * (ks[j] + .5 * (R[j - 1] - R[j + 1]) / (R[j - 1] - 2 * R[j] + R[j + 1]))


print('\n6. J051805.3-695836 and another star in the same two exposures (MJD 60607, 60673), velocity change in km/s')
for lo, hi in ((3950, 4400), (4400, 5000), (5000, 5700), (6450, 6700), (8450, 8850)):
    print(f"   {lo}-{hi} A: J0518 {lag('j0518', lo, hi):5.0f}   other star {lag('other', lo, hi):5.0f}")
for q in ('j0518', 'other'):
    print(f'   night-sky lines, spectrum of {q}:', [round(float(sky(w, s[f'sky_{q}_60673'], l) - sky(w, s[f'sky_{q}_60607'], l))) for l in SKY])
