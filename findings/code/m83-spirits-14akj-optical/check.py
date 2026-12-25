"""M83, HSC 1304885. Run with Python 3 and all five CSV files together.

These tests start from measurements. They do not repeat image extraction.
Point source fluxes are in microjanskys. Timing uses relative pixel signals. The observations are not independent replicates.
E denotes the eastern peak. W1 and W2 are its western neighbours. Blank
DECam recovery marks the reference exposure. The offset table uses routes
0 ACS F814W, 1 UVIS F814W, 2 F150W, 3 F200W, 4 F444W. Spitzer offsets
are for a freely centered change, with flux decreases from a fixed fit.
"""
from csv import DictReader
from datetime import date, timedelta
from math import cos, sin, pi, sqrt, hypot, log10
from pathlib import Path
from statistics import mean, median


def rows(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf8', newline='') as f:
        return list(DictReader(f))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def span(values):
    return round(min(values), 2), round(max(values), 2)


phot = rows('photometry')
hst = [v for v in phot if v['instrument'] == 'HST' and v['filter'] == 'F814W']
native = sorted((v for v in hst if v['measurement'] == 'profile'), key=lambda v: v['epoch_UTC'])
flux = [float(v['flux_uJy']) for v in native]
ratio = flux[0] / flux[-1]
print('F814W profile, uJy', [round(x, 2) for x in flux])
print(f'2004 to 2016 fade {ratio:.2f} fold, {1-1/ratio:.2%} lost, {2.5*log10(ratio):.2f} mag')
check([int(v['good_native_exposures']) for v in native] == [2, 4, 4] and
      round(ratio, 2) == 8.36, 'HST visits')

small = {(v['peak'], v['epoch_UTC'][:4]): float(v['flux_uJy'])
         for v in hst if v['measurement'] == 'radius_0.075as'}
relative = {p: small[p, '2016'] / f for (p, y), f in small.items()
            if y == '2009' and f > 1}
controls = [v for p, v in relative.items() if p.startswith('field_')]
retained = relative['E'] / median(controls)
print(f'2009 to 2016, relative to {len(controls)} comparisons, {retained:.1%} retained')
print('Fade relative to W1 and W2, mag',
      [round(-2.5*log10(relative['E']/relative[w]), 2) for w in ('W1', 'W2')])
check(len(controls) == 18 and round(retained, 3) == 0.557, 'HST comparisons')

ground = [v for v in phot if v['instrument'] == 'DECam' and v['epoch_UTC'][:4] >= '2017']
dates = sorted({date.fromisoformat(v['epoch_UTC']) for v in ground})
gap = max((b-a).days for a, b in zip(dates, dates[1:]))
print('DECam dates and maximum gap in days', len(dates), gap)
check((len(dates), gap) == (9, 431), 'Ground sampling')
for method, count, expected in [('minus_HST_2016', 9, (-0.88, 0.60)),
                                ('minus_HST_2004', 9, (-23.28, -21.12)),
                                ('recovered_20uJy_vs_2018', 8, (19.18, 20.05))]:
    vals = [float(v['flux_uJy']) for v in ground if v['measurement'] == method and v['flux_uJy']]
    print(method, len(vals), span(vals))
    check(len(vals) == count and span(vals) == expected, method)

webb = {v['filter']: float(v['flux_uJy']) for v in phot if v['instrument'] == 'Webb'}
print('Webb 0.34 arcsec aperture, uJy', webb)
check(round(webb['F444W']) == 181 and round(webb['F200W'], 1) == 4.7, 'Webb apertures')
offsets = rows('offsets')


def separation(r):
    return hypot(float(r['east_arcsec']), float(r['north_arcsec']))


offset = [separation(r) for r in offsets if r['comparison'].startswith('Webb')]
print(f'Maximum separation across {len(offset)} alignments {max(offset):.5f} arcsec')
check(len(offset) == 48 and max(offset) < 0.014, 'Registration')


def fit(x, y, training):
    """Least squares with an intercept and one or two predictors."""
    xbar = [mean(col[j] for j in training) for col in x]
    ybar = mean(y[j] for j in training)

    def cross(a, b):
        ma = mean(a[k] for k in training)
        mb = mean(b[k] for k in training)
        return sum((a[j]-ma)*(b[j]-mb) for j in training)

    a, u = cross(x[0], x[0]), cross(x[0], y)
    slopes = [u/a]
    if len(x) == 2:
        b, c, v = cross(x[0], x[1]), cross(x[1], x[1]), cross(x[1], y)
        det = a*c - b*b
        slopes = [(c*u-b*v)/det, (a*v-b*u)/det]
    return [ybar + sum(m*(col[j]-mu) for m, col, mu in zip(slopes, x, xbar))
            for j in range(len(y))]


def year_error(days, y, cycle):
    """Each withheld calendar year has equal weight in the mean squared error."""
    years = [(date(1858, 11, 17) + timedelta(days=d)).year for d in days]
    t = [(d-57000)/365.25 for d in days]
    x = [[fn(2*pi*u/8) for u in t] for fn in (sin, cos)] if cycle else [t]
    errors = []
    for held in sorted(set(years)):
        pred = fit(x, y, [j for j, yr in enumerate(years) if yr != held])
        errors.append(mean((pred[j]-y[j])**2 for j, yr in enumerate(years) if yr == held))
    return sqrt(mean(errors))


visits = rows('spitzer')
for band, drop, expected in [('3.6', 133, (31, 52)), ('4.5', 187, (50, 75))]:
    change, = [r for r in offsets if r['comparison'] == 'Spitzer_'+band+'um'
               and r['method'] == 'main']
    decline = float(change['fixed_drop_2004_2008_to_2019_uJy'])
    obs = [r for r in visits if r['band_um'] == band]
    days = [int(r['MJD']) for r in obs]
    y = [float(r['joint_uJy']) for r in obs]
    rms = tuple(year_error(days, y, cycle) for cycle in (False, True))
    print(f'{band} um, drop {decline:.2f} uJy, offset {separation(change):.4f} arcsec')
    print('Withheld-year RMS, line and 8-year sinusoid, uJy', [round(x, 2) for x in rms])
    check(len(obs) == 23 and tuple(map(round, rms)) == expected and
          round(decline) == drop and separation(change) < 0.05, 'Spitzer '+band)


def minimum(points):
    """The profiled residual sum of squares is quadratic in field scale."""
    (x, u), (y, v), (z, w) = sorted(points)
    slope = (v-u)/(y-x)
    curvature = ((w-v)/(z-y)-slope)/(z-x)
    check(curvature > 0, 'Projection curvature')
    return (x+y-slope/curvature)/2


def amplitude(series, c):
    """A fitted point source is linear in the flux subtracted from the field."""
    x, z = min(series), max(series)
    a, b = (float(series[t]['extra_uJy']) for t in (x, z))
    return a + (c-x)*(b-a)/(z-x)


projection = rows('projection')
withheld = []
for model, expected in [('plane', 146), ('curve', 149)]:
    grouped = {}
    for row in projection:
        if row['background'] == model:
            grouped.setdefault(row['MJD'], {})[float(row['field_scale'])] = row
    pooled = grouped.pop('pooled')
    scale = minimum((c, float(v['core_rss'])) for c, v in pooled.items())
    excess = amplitude(pooled, scale)
    print(f'{model} background, pooled field scale {scale:.4f}, excess {excess:.2f} uJy')
    check(round(excess) == expected and len(grouped) == 3 and
          all(int(v['exposures']) == 16 for v in pooled.values()), 'Pooled projection')
    for held in grouped:
        trials = []
        for c in pooled:
            # Fit one shared compact amplitude to the two training dates.
            pairs = [(float(s[c]['profile_norm_squared']), float(s[c]['extra_uJy']))
                     for day, s in grouped.items() if day != held]
            common = sum(w*y for w, y in pairs) / sum(w for w, y in pairs)
            rss = sum(float(s[c]['core_rss']) for day, s in grouped.items() if day != held)
            trials.append((c, rss + sum(w*(y-common)**2 for w, y in pairs)))
        withheld.append(amplitude(grouped[held], minimum(trials)))
print('Withheld-date excess, uJy', span(withheld))
check(tuple(map(round, (min(withheld), max(withheld)))) == (131, 157), 'Withheld projections')


# A distinct survey extraction of the same field. Residuals are relative
# central pixel signals on a common survey scale, not isolated star fluxes.
def timing():
    records = rows('timing')
    t = [int(r['MJD']) for r in records]
    y = [(float(r['residual36']) + float(r['residual45'])) / 2 for r in records]
    group = [0]
    for a, b in zip(t, t[1:]):
        group.append(group[-1] + int(b - a > 55))
    check(len(t) == 20 and group[-1] == 12 and t == sorted(set(t)), 'Timing groups')
    weight = [1 / group.count(i) for i in group]

    def fit(count):
        train = [i for i, g in enumerate(group) if g < count]
        def avg(z):
            return sum(weight[i] * z[i] for i in train) / count
        center = avg(y)
        best = float('inf')
        for j in range(4000):
            freq = 1/1600 + j * (1/90 - 1/1600) / 3999
            phase = [2 * pi * freq * (day - t[0]) for day in t]
            c, s = [cos(p) for p in phase], [sin(p) for p in phase]
            dc, ds = avg(c), avg(s)
            u = [x - dc for x in c]
            v = [x - ds for x in s]
            def dot(a, b):
                return sum(weight[i] * a[i] * b[i] for i in train)
            a, b, h = dot(u, u), dot(v, v), dot(u, v)
            det = a*b - h*h
            f = (b * dot(u, y) - h * dot(v, y)) / det
            g = (a * dot(v, y) - h * dot(u, y)) / det
            residual = [z - center - f*x - g*w for z, x, w in zip(y, u, v)]
            loss = dot(residual, residual)
            if loss < best:
                best, period, errors = loss, 1/freq, residual
        return period, errors, center

    full, _, _ = fit(13)
    early, errors, baseline = fit(8)
    test = [i for i, g in enumerate(group) if g >= 8]
    ratio = sum(weight[i] * errors[i]**2 for i in test) / sum(weight[i] * (y[i]-baseline)**2 for i in test)
    check((round(full, 2), round(early, 2), round(ratio, 4)) == (172.85, 158.68, 1.0852), 'Short period test')
    print('Survey periods in days, full and early', round(full, 2), round(early, 2), 'later error ratio', round(ratio, 4))

timing()
