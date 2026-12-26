"""fit_period.py: recomputes the numbers quoted in the entry from series.csv and velocities.csv (same folder).
One eclipse shape repeats with one period. Free: middle, period, length, ingress; for each survey and band a depth and a zero level
(SkyMapper and ZTF, which separate the star from its neighbour, share one g depth). Shape: a trapezoid; two fits use a rounder shape (a small disc passing behind a large one).
Errors: bootstrap over nights inside each eclipse and survey. Writes prediction.csv, the expected fading night by night around January 2027. Run: uv run --with numpy,pandas,scipy python fit_period.py   (some minutes; add the word quick to skip the errors, which then print as nan: seconds)"""
import datetime, sys
import numpy as np, pandas as pd
from scipy.optimize import least_squares

D = pd.read_csv('series.csv'); D['key'] = D.survey + ' ' + D.band
D = D[~D.key.isin(['SkyMapper u', 'SkyMapper v', 'Gaia BP', 'Gaia RP'])]       # colours are not used for the period
T0, P0, H0, I0 = 2458382.3, 1517.2, 26., 17.                                   # start values only; each fit also starts from two other points
D['group'] = D.key.replace({'SkyMapper g': 'g, star resolved', 'ZTF g': 'g, star resolved'})                       # the two surveys that separate the star from its neighbour share one g depth
D['cycle'] = np.round((D.jd - T0) / P0).astype(int); D['phase_d'] = D.jd - T0 - D.cycle * P0
sig = {k: max(.015, 1.4826 * np.median(np.abs(g.mag[g.phase_d.abs() > 40] - g.mag[g.phase_d.abs() > 40].median()))) for k, g in D.groupby('key')}
D['sig'] = D.key.map(sig); D = D[(D.phase_d.abs() < 130) & (D.mag.abs() < 1)].reset_index(drop=True)
day = lambda jd: (datetime.datetime(2000, 1, 1) + datetime.timedelta(days=float(jd) - 2451544.5)).strftime('%Y-%m-%d')


ROUND = False                                                                   # set to True for the fit with the rounder shape


def shape(jd, cyc, p):
    a = np.abs(jd - T0 - p[0] - cyc * (P0 + p[1]))
    if not ROUND: return np.clip((p[2] - a) / p[3], 0, 1)
    q = np.clip(p[3] / p[2], .02, .98); k = q / (2 - q); z = a / p[2] * (1 + k); out = (z <= 1 - k) * 1.   # k: size of the hidden disc relative to the disc in front
    e = (z > 1 - k) & (z < 1 + k); y = z[e]; A = np.arccos(np.clip((k * k + y * y - 1) / (2 * y * k), -1, 1)); B = np.arccos(np.clip((1 + y * y - k * k) / (2 * y), -1, 1))
    out[e] = (k * k * A + B - .5 * np.sqrt(np.clip(4 * y * y - (1 + y * y - k * k)**2, 0, None))) / (np.pi * k * k); return out


def residuals(p, d, out=False):
    s = shape(d.jd.to_numpy(), d.cycle.to_numpy(), p); r = np.zeros(len(d)); dep = {}
    for k, i in d.groupby('group').indices.items():
        m, x, e, key = d.mag.to_numpy()[i], s[i], d.sig.to_numpy()[i], d.key.to_numpy()[i]; ok = np.ones(len(i), bool)
        zero = [np.where(key == q, 1., 0.) for q in np.unique(key) if not q.startswith('SkyMapper')]   # SkyMapper is already relative to its 2015-2020 visits
        A = np.column_stack([x] + zero) if x.max() > .05 else np.column_stack([0 * x] + zero)
        for _ in range(3):                                                      # drop single wild nights (over 4 errors)
            c = np.linalg.lstsq(A[ok] / e[ok, None], m[ok] / e[ok], rcond=None)[0]; z = (m - A @ c) / e; ok = np.abs(z) < 4
        r[i] = np.clip(z, -4, 4); dep[k] = c[0]
    return dep if out else r


def fit(d): return min((least_squares(residuals, x0, args=(d,), x_scale=[1, 1, 2, 3], diff_step=1e-3, bounds=([-40, -20, 10, 3], [40, 20, 45, 45])) for x0 in ([.1, .1, H0, I0], [-3, 2, 22, 12], [3, -2, 30, 20])), key=lambda r: r.cost)


DAYS = np.arange(2461375.5, 2461466.5); NEXT, CENTRE = {}, {}                   # 1 December 2026 to 1 March 2027, 0h UT


def report(name, d, n=0 if 'quick' in sys.argv else 100, seed=1):
    f = fit(d); p = f.x; rng = np.random.default_rng(seed); G = [g.index.to_numpy() for _, g in d.groupby(['cycle', 'key'])]; B = []
    for _ in range(n): B.append(least_squares(residuals, p, args=(d.loc[np.concatenate([rng.choice(g, len(g)) for g in G])].reset_index(drop=True),), x_scale=[1, 1, 2, 3], diff_step=1e-3, bounds=([-40, -20, 10, 3], [40, 20, 45, 45])).x)
    B = np.array(B) if n else np.full((1, 4), np.nan); s = B.std(0); mid = T0 + p[0] + 2 * (P0 + p[1]); bm = B[:, 0] + 2 * B[:, 1]
    print(f'{name}: period {P0+p[1]:.2f} +- {s[1]:.2f} d; middle JD {T0+p[0]:.2f} +- {s[0]:.2f}; first to last contact {2*p[2]:.1f} +- {2*s[2]:.1f} d; ingress {p[3]:.1f} +- {s[3]:.1f} d; chi2 {2*f.cost:.0f} for {len(d)} nights')
    print('   depths (mag):', {k: round(float(v), 3) for k, v in residuals(p, d, True).items()})
    ps = B if n else p[None, :]; g = residuals(p, d, True)['g, star resolved']; NEXT[name] = np.array([shape(DAYS, 2, q) for q in ps]) * g; CENTRE[name] = shape(DAYS, 2, p) * g
    print(f'   next eclipse: first contact {day(mid-p[2])} +- {(bm-B[:,2]).std():.1f} d, middle {day(mid)} +- {bm.std():.1f} d, last contact {day(mid+p[2])} +- {(bm+B[:,2]).std():.1f} d')
    return p


if __name__ == '__main__':
    print('night-to-night scatter used (mag):', {k: round(float(v), 3) for k, v in sig.items()})
    p = report('QUOTED FIT (eclipses of 2006, 2014 and 2018; ASAS-SN nights of 2022 left out)', D[~((D.survey == 'ASAS-SN') & (D.cycle == 1))].reset_index(drop=True))
    report('with the ASAS-SN nights of 2022', D)
    report('without ASAS-SN', D[D.survey != 'ASAS-SN'].reset_index(drop=True))
    report('without 2006', D[D.survey != 'ASAS-3'].reset_index(drop=True))
    ROUND = True; report('rounder eclipse shape, otherwise as the quoted fit', D[~((D.survey == 'ASAS-SN') & (D.cycle == 1))].reset_index(drop=True)); report('rounder eclipse shape, without ASAS-SN', D[D.survey != 'ASAS-SN'].reset_index(drop=True)); ROUND = False
    T1, P1 = T0 + p[0], P0 + p[1]                                               # quoted middle and period, used below
    print('\nFaint nights'); full = pd.read_csv('series.csv')
    for s, b, lo, hi in (('ASAS-3', 'V', 2453805, 2453855), ('SkyMapper', 'g', 2456800, 2456900), ('SkyMapper', 'r', 2456800, 2456900), ('SkyMapper', 'v', 2456800, 2456900), ('SkyMapper', 'u', 2456800, 2456900), ('ZTF', 'g', 2458340, 2458370), ('Gaia', 'G', 2458345, 2458370), ('Gaia', 'BP', 2458345, 2458370), ('Gaia', 'RP', 2458345, 2458370)):
        g = full[(full.survey == s) & (full.band == b) & full.jd.between(lo, hi)]; print(' ', s, b, '; '.join(f'{day(r.jd)} {r.mag:+.2f}' + ('' if np.isnan(r.comparison) else f' (comparison {r.comparison:+.2f})') for r in g.itertuples()))
    print('\nOther periods that would also put eclipses in April 2006 and September 2018 (spacing / n): dates on which an eclipse is due but at least 3 nights within 10 d of its middle show normal light')
    f = full[(full.survey != 'Gaia') & ~full.band.isin(['u', 'v'])]; dep = {'ASAS-3': .33, 'ASAS-SN': .30, 'ZTF': .55, 'SkyMapper': .53}; span = 3 * P1
    for n in range(1, 31):
        P = span / n; bad = []
        for c in range(int((2451900 - T1) / P) - 1, int((2461400 - T1) / P) + 2):
            g = f[(f.jd - T1 - c * P).abs() < 10]
            if len(g) >= 3 and np.median(g.mag / g.survey.map(dep)) < .3: bad.append(day(T1 + c * P)[:7])
        print(f'  spacing/{n} = {P:.0f} d: {len(bad)} missed' + (' (' + ', '.join(bad[:4]) + ')' if bad else '') + ('; but no main eclipse would then fall in July 2014' if n % 3 else ''))
    v = pd.read_csv('velocities.csv'); t, y, e = v.jd.to_numpy(), v.velocity_km_s.to_numpy(), np.hypot(v.error_km_s.to_numpy(), .3)

    def orbit(P, ec, w):   # the giant is nearest to us at mid-eclipse
        an = lambda f: (lambda E: E - ec * np.sin(E))(2 * np.arctan2(np.sqrt(1 - ec) * np.sin(f / 2), np.sqrt(1 + ec) * np.cos(f / 2)))
        M = 2 * np.pi * (t - T1) / P + an(1.5 * np.pi - w); E = M + ec * np.sin(M)
        for _ in range(60): E = E - (E - ec * np.sin(E) - M) / (1 - ec * np.cos(E))
        u = 2 * np.arctan2(np.sqrt(1 + ec) * np.sin(E / 2), np.sqrt(1 - ec) * np.cos(E / 2)); A = np.c_[np.cos(u + w) + ec * np.cos(w), np.ones(len(t))]
        q = np.linalg.lstsq(A / e[:, None], y / e, rcond=None)[0]; return (np.sum(((y - A @ q) / e) ** 2) if q[0] > 0 else 1e9), ec, np.degrees(w), q[0]
    print('\nGaia velocities (6 visits; 0.3 km/s added to the errors): chi2 for no motion %.0f' % np.sum(((y - np.average(y, weights=e**-2)) / e) ** 2)); print('  circular orbit at the eclipse period and date: chi2 %.0f' % orbit(P1, 0, 0)[0])
    scan = lambda P: sorted(orbit(P, a, b) for a in np.arange(0, .92, .02) for b in np.radians(np.arange(0, 360, 4))); G = scan(P1); ok = [g for g in G if g[0] < G[0][0] + 4]
    print('  eccentric orbit: best chi2 %.1f; allowed within 2 sigma: eccentricity %.2f to %.2f, half-range %.0f to %.0f km/s' % (G[0][0], min(g[1] for g in ok), max(g[1] for g in ok), min(g[3] for g in ok), max(g[3] for g in ok)))
    print('  best chi2 of an eccentric orbit at the other spacings, same eclipse date:', {f'{n * P1:.0f} d': round(float(scan(n * P1)[0][0]), 1) for n in (.5, 1.5, 3)})
    q = [np.percentile(v, [2.5, 97.5], axis=0) for v in NEXT.values()]; dep = residuals(p, D[~((D.survey == 'ASAS-SN') & (D.cycle == 1))].reset_index(drop=True), True)
    T = pd.DataFrame(dict(date=[day(j) for j in DAYS], fade_green=list(CENTRE.values())[0], low=np.min([x[0] for x in q], axis=0), high=np.max([x[1] for x in q], axis=0))); T['fade_blended'] = T.fade_green * dep['ASAS-SN g'] / dep['g, star resolved']
    if 'quick' not in sys.argv: T.round(3).to_csv('prediction.csv', index=False)
    print('\nExpected fading in green at 0h UT, star alone; low and high: widest 95% range over the six fits; fade_blended: star and neighbour measured together (ASAS-SN)'); print(T[T.date.isin(['2026-12-31', '2027-01-12', '2027-01-20', '2027-01-23', '2027-01-26', '2027-01-30', '2027-02-04', '2027-02-08', '2027-02-15', '2027-02-20'])].round(2).to_string(index=False))
    print('Eclipse after that: middle', day(T1 + 3 * P1)); nb = pd.read_csv('neighbour.csv'); nb['difference'] = nb.star - nb.neighbour; print('\nStar minus neighbour on the same SkyMapper image (mag)'); print(nb.pivot_table(index='date', columns='band', values='difference').round(2).to_string())
    print('Predicted eclipses without data: nearest nights before and after the middle:', {day(T1 + n * P1): [round(float(full.jd[full.jd < T1 + n * P1].max() - T1 - n * P1)), round(float(full.jd[full.jd > T1 + n * P1].min() - T1 - n * P1))] for n in (-4, -2)}, 'days')
