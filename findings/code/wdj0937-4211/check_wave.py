"""Main numbers of the entry wdj0937-4211 from the attached tables.  python check_wave.py [folder]
gaia.csv: Gaia DR4 transits, times in TCB. ztf.csv: ZTF exposures, heliocentric mid-exposure times (UTC).
"Strength" = drop in chi-squared when a wave is added, divided by the chi-squared per degree of freedom that is left."""
import sys
import numpy as np, pandas as pd
D = (sys.argv[1] if len(sys.argv) > 1 else '.') + '/'
P0 = 57.27

# --- times to barycentric dynamical time (MJD, TDB); the difference between Sun and barycentre (under 5 s) is ignored
g = pd.read_csv(D + 'gaia.csv'); t = g.t_tcb_bjd_minus_2455197_5 + 55197.0
g['t'] = t - 1.550519768e-8 * (t - 43144.0)
z = pd.read_csv(D + 'ztf.csv'); z['t'] = z.hmjd_utc_mid_exposure + 69.184 / 86400; z = z[z.band.isin(['zg', 'zr'])]

def mean(t, y, e, floor): w = 1 / e**2; return (t * w).sum() / w.sum(), (y * w).sum() / w.sum(), np.hypot(w.sum()**-.5, floor)
visit = np.cumsum(np.r_[True, np.diff(g.t) > 1.0])          # Gaia: one point per visit
G = pd.DataFrame([mean(q.t, q.g_mag, q.g_err, .004) for _, q in g.groupby(visit)], columns=list('tye')); G['band'] = 'G'; G['lc'] = 'G'
rows = []                                                   # ZTF: one point per night and light curve, 4-sigma clip
for lc, q in z.groupby('light_curve'):
    m = q.mag.median(); q = q[(q.mag - m).abs() < 4 * 1.4826 * (q.mag - m).abs().median()]
    for _, n in q.groupby(np.floor(q.hmjd_utc_mid_exposure)): rows.append((*mean(n.t, n.mag, n.magerr, .015), q.band.iloc[0], str(lc)))
Z = pd.DataFrame(rows, columns=['t', 'y', 'e', 'band', 'lc'])

def fit(q, P, harmonics=1):
    """Offset for each light curve plus a wave (and overtones) for each band; returns chi-squared, coefficients, covariance."""
    c = [f(2 * np.pi * h * (q.t.values - 58500) / P) * (q.band == b).values for b in sorted(q.band.unique()) for h in range(1, harmonics + 1) for f in (np.cos, np.sin)] if P else []
    A = np.column_stack(c + [(q.lc == l).values * 1. for l in q.lc.unique()])
    w = 1 / q.e.values; C = np.linalg.inv((A * w[:, None]).T @ (A * w[:, None])); k = C @ ((A * w[:, None]).T @ (q.y.values * w))
    return (((q.y.values - A @ k) * w)**2).sum(), k, C

def scan(q, freq):
    """chi-squared drop at each frequency (same model as fit, in closed form)"""
    w = 1 / q.e.values**2; L = [(q.lc == l).values for l in q.lc.unique()]; out = np.zeros(len(freq))
    def off(v):
        v = v.copy()
        for m in L: v[..., m] -= (v[..., m] * w[m]).sum(-1, keepdims=True) / w[m].sum()
        return v
    y = off(q.y.values)
    for i in range(0, len(freq), 500):
        a = 2 * np.pi * freq[i:i + 500, None] * (q.t.values - 58500)
        for b in q.band.unique():
            m = (q.band == b).values; c, s = off(np.cos(a) * m), off(np.sin(a) * m)
            cc, ss, cs, yc, ys = [(w * x).sum(1) for x in (c * c, s * s, c * s, y * c, y * s)]
            out[i:i + 500] += (ss * yc**2 + cc * ys**2 - 2 * cs * yc * ys) / (cc * ss - cs**2)
    return out

scale = {}
for name, q in (('Gaia G', G), ('ZTF g and r', Z)):
    f = np.arange(1 / 1500, 1 / 20, 1 / 40000); r = scan(q, f); x0 = fit(q, None)[0]; j = r.argmax(); nb = q.band.nunique()
    red = (x0 - r[j]) / (len(q) - q.lc.nunique() - 2 * nb); far = np.abs(f - f[j]) > 4 / np.ptp(q.t); k = np.where(far, r, 0).argmax(); scale[name] = red
    fine = np.arange(1 / 58.5, 1 / 56, 1e-7); s = scan(q, fine); ok = s > s.max() - red
    print(f'{name}: {len(q)} points, best period 20 to 1500 d = {1/fine[s.argmax()]:.2f} d (1 sigma {1/fine[ok].max():.2f} to {1/fine[ok].min():.2f}), strength {r[j]/red:.0f}; next best {1/f[k]:.1f} d, {r[k]/red:.0f}')
    x, c, C = fit(q, P0)
    for i, b in enumerate(sorted(q.band.unique())):
        a, h = c[2 * i], c[2 * i + 1]; A = np.hypot(a, h); e = (red * (a*a*C[2*i, 2*i] + h*h*C[2*i+1, 2*i+1] + 2*a*h*C[2*i, 2*i+1]))**.5 / A
        print(f'   {b}: half-height {100*A/1.0857:.1f} +- {100*e/1.0857:.1f} %, brightest at phase {np.arctan2(-h, -a)/2/np.pi % 1:.3f} +- {e/A/2/np.pi:.3f}')

# --- both surveys together: errors scaled so that each survey has chi-squared 1 per degree of freedom
A = pd.concat([G.assign(e=G.e * scale['Gaia G']**.5), Z.assign(e=Z.e * scale['ZTF g and r']**.5)], ignore_index=True)
for h in (1, 2):
    P = np.arange(57.10, 57.45, .005); x = np.array([fit(A, p, h)[0] for p in P]); ok = x < x.min() + 1
    print(f'Both surveys, wave with {h} term(s): {P[x.argmin()]:.2f} d (1 sigma {P[ok].min():.2f} to {P[ok].max():.2f})')
rng = np.random.default_rng(1); f = np.arange(1 / 57.8, 1 / 56.8, 4e-6)
b = [1 / f[scan(pd.concat([q.iloc[rng.integers(0, len(q), len(q))] for _, q in A.groupby(A.band == 'G')]), f).argmax()] for _ in range(100)]
print(f'   resampled points: {np.mean(b):.2f} +- {np.std(b):.2f} d')

# --- shape, aliases, two waves per turn
for b in ('G', 'zg', 'zr'):
    q = A[A.band == b]; x1, x2 = fit(q, P0)[0], fit(q, P0, 2); x3 = fit(q, 2 * P0, 4)[0]; ph = np.arange(0, 1, .005); a = 2 * np.pi * ph
    m = x2[1][0]*np.cos(a) + x2[1][1]*np.sin(a) + x2[1][2]*np.cos(2*a) + x2[1][3]*np.sin(2*a); low = (m > (m.max() + m.min()) / 2).mean()
    print(f'{b}: overtone improves chi-squared by {x1-x2[0]:.0f} (2 numbers more); in the lower half of its range for {low*P0:.0f} d, in the upper half for {(1-low)*P0:.0f} d; two unequal waves in {2*P0:.1f} d: {x2[0]-x3:.0f} (4 more)')
for p, n in ((29.53, 'Moon'), (59.06, 'two Moon cycles'), (1/(1/P0 + 1/365.25), 'yearly alias'), (1/(1/P0 - 1/365.25), 'yearly alias'), (62.97, 'Gaia scan cycle')):
    print(f'{n} {p:.2f} d: strength in Gaia {scan(A[A.band=="G"], np.array([1/p]))[0]:.0f}, in ZTF {scan(A[A.band!="G"], np.array([1/p]))[0]:.0f}')
g1 = g.assign(y=g.g_mag, e=np.hypot(g.g_err, .004), band='G', lc='G')[['t', 'y', 'e', 'band', 'lc']]
print('Gaia single transits, chi-squared gain at 57.27 d: %.0f; at the one-day aliases: %.0f, %.0f; best of all periods from 24 min to 2 d: %.0f' % (*scan(g1, np.array([1/P0, 1 + 1/P0, 1 - 1/P0])), scan(g1, np.arange(.5, 60, 1/8000)).max()))
c = pd.read_csv(D + 'comparison_stars.csv'); n = c[c.distance_arcsec < 8]; c = c[c.distance_arcsec > 8]
print(f'{len(c)} comparison stars: strength at 57.27 d at most {c["strength_at_57.27_d"].max():.0f} (neighbour {n["strength_at_57.27_d"].iloc[0]:.0f}); at any period at most {c.strength_best.max():.0f}')
