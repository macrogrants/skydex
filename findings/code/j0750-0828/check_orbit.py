"""The 4.29-hour orbit of J0750-0828, from the tables in this folder.
(1) TESS: light at the orbital frequency F and at the pulse frequency minus F, sector by sector, with sign-flipped blocks as control.
(2) Which exact period: TESS and ATLAS joined over 11 years.
(3) Hydrogen velocities from Keck spectra, at that period and at the alternatives, with random periods as control; and their smaller wobble with the 826.6-second pulse.
(4) Arrival times of the 13.8-minute pulse in every survey: does TESS see it when the others say, and does the period change alter?
Run: uv run --with numpy python check_orbit.py   (one to two minutes)"""
import csv
import numpy as np

T0 = 58200.0                                   # MJD (TDB), reference time of the pulse
FP, FD = 104.523860, -9.5e-8                   # pulse frequency there (per day) and its change (per day squared)
F = 5.59274                                    # orbital frequency (per day)
rng = np.random.default_rng(4)
pulse = lambda t: 2*np.pi*(FP*(t - T0) + .5*FD*(t - T0)**2)
waves = lambda *angles: np.stack([g(a) for a in angles for g in (np.cos, np.sin)], 1)


def table(name, columns):
    return np.genfromtxt(name, delimiter=',', skip_header=1, usecols=columns)


def without_pulse(t, y, w):
    """light curve in units of the pulse's half size, pulse and first harmonic taken out"""
    X = np.c_[np.ones(len(t)), waves(pulse(t), 2*pulse(t))]
    c = np.linalg.lstsq(X*np.sqrt(w)[:, None], y*np.sqrt(w), rcond=None)[0]
    size = np.hypot(c[1], c[2])
    return (y - X@c)/size, w*size**2, size


def power(t, r, w, f, side):
    """gain in chi2 of one wave at each frequency f (side=False) or at pulse minus f (side=True); 2 on average for white noise.
    r may hold several light curves (columns)"""
    r = r.reshape(len(t), -1); w = w[:, None]; s2 = np.sum(w*r*r, 0)/np.sum(w); n = np.sum(w)**2/np.sum(w*w)
    v = w*r/np.sum(w)*(np.exp(-1j*pulse(t))[:, None] if side else 1)
    sign = 1 if side else -1
    out = np.vstack([np.abs(np.exp(sign*2j*np.pi*np.outer(f[i:i+100], t - T0))@v)**2 for i in range(0, len(f), 100)])
    return (2*n*out/s2).squeeze()


print('1. TESS')
D = {}
for s in (61, 88, 111):
    t, y = table(f'tess_s{s}.csv', (0, 1)).T
    r, w, size = without_pulse(t, y, np.ones(len(t)))
    X = waves(2*np.pi*F*(t - T0), pulse(t) - 2*np.pi*F*(t - T0), np.pi*F*(t - T0), pulse(t) + 2*np.pi*F*(t - T0)); c = np.linalg.lstsq(X, r, rcond=None)[0]
    e = np.std(r - X@c)*np.sqrt(2/len(t)); a = np.hypot(c[::2], c[1::2])
    noise = {k: np.median(power(t, r, w, np.arange(4, 8, .01), k))/1.386 for k in (False, True)}
    D[f'TESS {s}'] = (t, r, 1/np.var(r)*np.ones(len(t)), noise)
    print(f'   sector {s}: pulse {size/(np.std(y)*np.sqrt(2/len(t))):.0f} sigma; size relative to the pulse, +- {e:.2f}: at 4.29 h {a[0]:.2f}, at pulse minus orbit {a[1]:.2f}, at 8.58 h {a[2]:.2f}, at pulse plus orbit (784.6 s) {a[3]:.2f}')
t, r, w, noise = D['TESS 111']; f = np.arange(4, 40, .01)
both = lambda r: power(t, r, w, f, False) + power(t, r, w, f, True)   # strength at the orbit and at pulse minus orbit
x = both(r); block = np.unique(np.floor(t/.25), return_inverse=True)[1]
flips = np.concatenate([both(r[:, None]*rng.choice([-1., 1.], (block.max() + 1, 200))[block]).max(0) for _ in range(5)])
print(f'   sector 111, search 4 to 40 per day: best at {f[x.argmax()]:.2f} per day = {24/f[x.argmax()]:.2f} h, strength {x.max():.0f}; largest of {len(flips)} controls (6-hour blocks with random signs) {flips.max():.0f}, 99 per cent of them below {np.percentile(flips, 99):.0f}')

print('2. Exact period, TESS and ATLAS with one phase over all years')
a = table('atlas.csv', (0, 1, 2)); band = np.genfromtxt('atlas.csv', delimiter=',', skip_header=1, usecols=3, dtype=str)
for b in 'oc':
    t, y, w = a[band == b].T; r, w, _ = without_pulse(t, y, w); keep = np.abs(r*np.sqrt(w)) < 5*np.std(r*np.sqrt(w)); t, r, w = t[keep], r[keep], w[keep]
    D[f'ATLAS {b}'] = (t, r, w/np.mean(w*r*r), {k: np.median(power(t, r, w, np.arange(4, 8, .0101), k))/1.386 for k in (False, True)})
f = np.arange(5.574, 5.602, 2e-5)
def joined(names):
    """gain in chi2 with one size and phase for the orbital light and one for the side light, common to all data"""
    total = 0
    for side in (False, True):
        z = 0; weight = 0
        for n in names:
            t, r, w, noise = D[n]; w = w/max(noise[side], 1); v = w*r*(np.exp(-1j*pulse(t)) if side else 1)
            z = z + np.array([np.exp((2j if side else -2j)*np.pi*q*(t - T0))@v for q in f]); weight += w.sum()
        total = total + 2*np.abs(z)**2/weight
    return total
for label, names in (('TESS alone', [n for n in D if 'TESS' in n]), ('ATLAS alone', [n for n in D if 'ATLAS' in n]), ('TESS and ATLAS', list(D))):
    x = joined(names); best = []
    for _ in range(4): i = x.argmax(); best.append(f'{24/f[i]:.4f} h ({x[i]:.0f})'); x[np.abs(f - f[i]) < 5e-4] = 0
    print(f'   {label:15s}', ', '.join(best))

print('3. Hydrogen velocities')
rows = list(csv.DictReader(open('velocities.csv')))
def chi2(t, v, e, q):
    """constant velocity, a wave with the pulse, and (unless q is None) a wave at frequency q; returns chi2 and half range"""
    X = np.c_[np.ones(len(t)), waves(pulse(t), *([] if q is None else [2*np.pi*q*(t - 60500)]))]/e[:, None]; c = np.linalg.lstsq(X, v/e, rcond=None)[0]
    return np.sum((v/e - X@c)**2), np.hypot(*c[-2:])
def wobble(t, v, e, phase):
    """gain in chi2 and half range of one more wave with the given phase, on top of a constant and the orbit"""
    X = np.c_[np.ones(len(t)), waves(2*np.pi*F*(t - 60500), phase)]/e[:, None]; c = np.linalg.lstsq(X, v/e, rcond=None)[0]; d = np.linalg.lstsq(X[:, :3], v/e, rcond=None)[0]
    return np.sum((v/e - X[:, :3]@d)**2) - np.sum((v/e - X@c)**2), np.hypot(*c[-2:])
SETS = (('H-alpha', '1'), ('H-beta to H-delta', '1'), ('H-alpha', '2'), ('H-beta to H-delta', '2'))
for lines, red in SETS:
    q = [r for r in rows if r['lines'] == lines and r['reduction'] == red]
    if red == '2' and 'beta' in lines: q = [r for r in q if r['night'] != '2025-01-29']   # wavelength scale of that night uncertain in this reduction
    t, v, e0 = (np.array([float(r[k]) for r in q]) for k in ('bjd_tdb_minus_2400000.5', 'velocity_km_s', 'error_km_s')); extra = 20.
    ok = (np.abs(v) < 450) & (e0 < 150); t, v, e0 = t[ok], v[ok], e0[ok]   # failed fits of the noisiest frames
    for _ in range(15): e = np.hypot(e0, extra); extra = max(extra*(chi2(t, v, e, F)[0]/(len(t) - 5))**.7, 2)   # extra scatter that makes chi2 per point 1
    e = np.hypot(e0, extra); none = chi2(t, v, e, None)[0]; near = lambda c: min((chi2(t, v, e, g) for g in c + np.arange(-2e-4, 2.1e-4, 4e-5)), key=lambda z: z[0])
    here = near(F); rand = np.array([chi2(t, v, e, g)[0] for g in rng.uniform(3, 9, 4000)])
    print(f'   {lines}, reduction {red}: {len(t)} velocities, extra scatter {extra:.0f} km/s; chi2 without orbit {none:.0f}; 4.2913 h {here[0]:.0f}, half range {here[1]:.0f} km/s; '
          + ', '.join(f'{n} {near(g)[0]:.0f}' for n, g in (('4.2979 h', 5.58414), ('4.2923 h', 5.59141), ('4.2920 h', 5.59177), ('4.2892 h', 5.59553), ('8.5826 h', F/2), ('5.229 h', 4.590), ('3.639 h', 6.595))) + f'; random periods as good {100*np.mean(rand <= here[0]):.1f} per cent')
    orbit = 2*np.pi*F*(t - 60500); (g, size), (beat, _), (fast, _) = (wobble(t, v, e, pulse(t) + k*orbit) for k in (0, -1, 1))
    rand = np.array([wobble(t, v, e, 2*np.pi*86400/P*(t - 60500))[0] for P in rng.uniform(500, 1500, 3000)])
    print(f'      wobble at 826.6 s: half range {size:.0f} km/s, gain {g:.0f}; gain at 873 s {beat:.0f}, at 784.6 s {fast:.0f}; 3000 random periods of 500 to 1500 s: 99 per cent below {np.percentile(rand, 99):.0f}, highest {rand.max():.0f}, as high {100*np.mean(rand >= g):.1f} per cent')

print('4. Pulse arrival times')
def arrival(t, y, w):
    """phase of maximum and its error, after dropping points more than 4 sigma off"""
    ok = np.ones(len(t), bool); X = np.c_[np.ones(len(t)), waves(pulse(t))]*np.sqrt(w)[:, None]; y = y*np.sqrt(w)
    for _ in range(6): c = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]; z = y - X@c; ok = np.abs(z) < 4*1.4826*np.median(np.abs(z[ok]))
    V = np.linalg.inv(X[ok].T@X[ok])*np.var(z[ok]); a = np.hypot(c[1], c[2]); u = np.array([-c[2], c[1]])/a**2
    return np.arctan2(c[2], c[1])/2/np.pi % 1, np.sqrt(u@V[1:, 1:]@u)/2/np.pi
TIMES = []                                     # survey, mean date, phase of maximum, error; one per season (Pan-STARRS1 and Gaia: all in one)
E = list(csv.DictReader(open('epochs.csv')))
for name, survey, bands in (('Pan-STARRS1', 'PS1', 'grizy'), ('Gaia', 'Gaia', 'G'), ('ZTF', 'ZTF', 'g'), ('ZTF', 'ZTF', 'r')):
    q = [r for r in E if r['survey'] == survey and r['band'] in tuple(bands)]; t, m, e = (np.array([float(r[k]) for r in q]) for k in ('mjd_tdb', 'mag', 'err')); key = np.array([r['band'] + r['set'] for r in q]); y = np.zeros(len(t)); ok = np.ones(len(t), bool)
    for k in np.unique(key): j = key == k; y[j] = np.median(m[j]) - m[j]; ok[j] = j.sum() >= 4
    ok &= np.abs(y) < (1.5 if survey == 'PS1' else 3); t, y, w = t[ok], y[ok], 1/(e[ok]**2 + .04); season = np.floor((t - 57985)/365.25) if survey == 'ZTF' else np.zeros(len(t))
    for k in np.unique(season):
        j = season == k
        if j.sum() >= 25:
            x = arrival(t[j], y[j], w[j])
            if x[1] < .08: TIMES.append((name, np.average(t[j], weights=w[j]), *x))
season = np.floor((a[:, 0] - 57950)/365.25)
for k in np.unique(season):
    j = season == k
    if j.sum() > 50: TIMES.append(('ATLAS', a[j, 0].mean(), *arrival(a[j, 0], a[j, 1], a[j, 2])))
for s in (61, 88, 111): t, y = table(f'tess_s{s}.csv', (0, 1)).T; TIMES.append(('TESS', t.mean(), *arrival(t, y, np.ones(len(t)))))
def bend(sel, degree=2):
    """polynomial through the phases of the chosen surveys; extra scatter added until chi2 per degree of freedom is 1"""
    q = [r for r in TIMES if sel(r[0])]; t, p, e = (np.array([r[k] for r in q]) for k in (1, 2, 3)); p = (p - .33 + .5) % 1 - .5; X = np.stack([((t - T0)/1000)**k for k in range(degree + 1)], 1); lo, hi = 0., .3
    for _ in range(40): extra = (lo + hi)/2; s = np.hypot(e, extra); c = np.linalg.lstsq(X/s[:, None], p/s, rcond=None)[0]; lo, hi = (extra, hi) if np.sum(((p - X@c)/s)**2) > len(q) - degree - 1 else (lo, extra)
    return c, np.linalg.inv((X/s[:, None]).T@(X/s[:, None])), extra, len(q), (t, p, s)
def steady(t, p, s):                           # best constant period through the same points
    X = np.c_[np.ones(len(t)), (t - T0)/1000]; y = p - .5*FD*(t - T0)**2; return np.linalg.lstsq(X/s[:, None], y/s, rcond=None)[0]
if __name__ == '__main__':
    for label, sel in (('all surveys', lambda n: True), ('without TESS', lambda n: n != 'TESS'), ('without Pan-STARRS1', lambda n: n != 'Pan-STARRS1'), ('ATLAS alone', lambda n: n == 'ATLAS')):
        c, V, extra, n, (t, p, s) = bend(sel); f0 = FP - c[1]*1e-3; fd = FD - 2*c[2]*1e-6; g = steady(t, p, s); chi = np.sum(((p - .5*FD*(t - T0)**2 - g[0] - g[1]*(t - T0)/1000)/s)**2)
        print(f'   {label}: {n} times, extra scatter {extra*86400/FP:.0f} s; period {86400/f0:.5f} s on 2018-03-23, change {-fd/f0**2*1e12:.1f} +- {2e-6*V[2, 2]**.5/f0**2*1e12:.1f} x 10^-12 s per s; chi2 {n - 3}, with a constant period {chi:.0f}')
        if label == 'without TESS':
            for name, t1, p1, e1 in TIMES:
                if name == 'TESS': x = (t1 - T0)/1000; print(f'      TESS on MJD {t1:.0f}: {(p1 - .33 - c@[1, x, x*x])*86400/FP:+.0f} s against the time predicted without TESS (its own error {e1*86400/FP:.0f} s); constant period: {(p1 - .33 - .5*FD*(t1 - T0)**2 - g@[1, x])*86400/FP:+.0f} s')
