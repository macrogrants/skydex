"""Recomputes the numbers on the page from the tables in this folder. Run: uv run --with numpy python check.py (some seconds)"""
import csv, numpy as np
P = 4.8437192; P_ERR = 4.6e-6; T0 = 2460693.94977   # clock of Skydex tic-333716609, days
EARLY = -1.2                                        # hours: the old eclipses come about 1.2 h before that clock. Fitted to these same plates (see 'best clock' below)
NAMES = dict(a='first analysis', b='second, plain', c='second, minus field stars', d='second, ATLAS catalogue', e='blind, APASS', f='blind, ATLAS catalogue')
R = list(csv.DictReader(open('plates.csv'))); num = lambda k: np.array([float(r[k]) if r[k] else np.nan for r in R]); year, hours, hjd = num('year'), num('hours'), num('hjd')
dip = lambda h, full=5.2, flat=1.0: np.clip((full / 2 - abs(h)) / ((full - flat) / 2), 0, 1)         # unit-depth eclipse, h = hours from the middle
wrap = lambda h: (h + P * 6) % (P * 12) - P * 6                                                        # main and second eclipse are treated alike
S = [(float(r['year']), float(r['depth_percent'])) for r in csv.DictReader(open('seasons.csv')) if r['source'].startswith('PRO1')]; sy, sd = np.array(S).T; sd = -2.5 * np.log10(1 - sd / 100)
season = lambda t, centre: np.interp(t - centre + 2012.4, sy, sd)                                      # the published model of the modern season, moved to another centre

def depth(r, s, h, k):
    """eclipse depth, its formal error, and the number of plates near the middle"""
    k = k & np.isfinite(r) & (abs(r) < 1); m, w = dip(h[k]), 1 / np.hypot(s[k], .05)**2; d = (w * m * m).sum()
    return ((w * m * r[k]).sum() / d, d**-.5, int((m > .5).sum())) if d > 0 else (np.nan, np.nan, 0)
def logl(x, s): return np.log(.95 * np.exp(-.5 * (x / s)**2) / s + .05 * np.exp(-.5 * (x / .4)**2) / .4)
GRID = np.arange(38, 58.01, .25); CLOCK = np.arange(-2.0, 2.01, .25)
def scan(r, s, h, grid=GRID, clock=CLOCK, seasons=(1, 2, 3)):
    """gain in log-likelihood over 'no old eclipses', for every spacing, clock shift and plate"""
    k = np.isfinite(r) & (abs(r) < 1.2) & (year < 1992) & (abs(wrap(h)) < 2.6 + 2.01); r, s, h, y = r[k], np.hypot(s[k], .04), h[k], year[k]; L0 = logl(r, s); G = []
    for g in grid: d = sum(season(y, 2012.4 - n * g) for n in seasons); G.append([logl(r - d * dip(wrap(h - c)), s) - L0 for c in clock])
    return np.array(G), np.floor(hjd[k])
A = {c: (num(c), num(c + '_err')) for c in NAMES}

print('HARVARD PLATES\nDepth in magnitudes, main and second eclipse together (number of plates near the middle)')
W = [(1899, 1903), (1903, 1908), (1908, 1922), (1921, 1932), (1932, 1954), (1980, 1990)]
for shift, text in ((EARLY, f'eclipse middles {-EARLY} h before the published clock (fitted; used on the page)'), (0., 'published clock, no shift')):
    print(f'{text}\n' + ' ' * 28 + ''.join(f'{a}-{b}'.center(20) for a, b in W))
    for c in NAMES: print(f'{NAMES[c]:28s}' + ''.join(('%+.2f +- %.2f (%d)' % depth(*A[c], wrap(hours - shift), (year >= a) & (year < b))).center(20) for a, b in W))
    with np.errstate(all='ignore'): m = np.nanmedian([np.where(np.isfinite(A[c][0]), A[c][0], np.nan) for c in NAMES], axis=0)
    k = (year >= 1908) & (year < 1922) & (abs(wrap(hours - shift)) < 1.2) & np.isfinite(m); print(f'  1908-22, plates within 1.2 h of the middle: {k.sum()}, fainter than usual by over 0.05 mag (median of the columns): {(m[k] > .05).sum()}')
r, s = A['a']; q = [depth(r, s, wrap(hours - EARLY + x), (year >= 1908) & (year < 1922))[0] for x in np.linspace(6, 52, 150)]; print('first analysis, 1908-22, at 150 wrong phases: scatter %.3f, largest %.3f' % (np.std(q), max(q)))
print('error of the published clock in 1914: %.3f d; the shift is %.3f d' % ((T0 - 2420150) / P * P_ERR, -EARLY / 24))

print('\nTen neighbour stars, 1908-22, reduced as in the first analysis')
Q = list(csv.DictReader(open('neighbours.csv'))); v = {k: np.array([float(x[k]) for x in Q]) for k in ('star', 'hours', 'a', 'a_err', 'catalogue_mag')}
for shift in (EARLY, 0.):
    D = [depth(v['a'], v['a_err'], wrap(v['hours'] - shift), v['star'] == i) for i in range(1, 11)]; print(f'  clock {shift:+.1f} h: ' + '  '.join('%+.2f +- %.2f (%d)' % d for d in D))

print('\nTest written beforehand (first analysis, eclipse 4.9 h long, published clock). "Phases": scatter of the same depth at 200 other orbital phases, the error the test asked for')
def block(a, b, x=0.):
    k = (year > a) & (year < b) & np.isfinite(r); m = np.clip((.103 - abs(wrap(hours[k] - x)) / 24) / .078, 0, 1); w = 1 / s[k]**2; d = (w * m * m).sum(); return ((w * m * r[k]).sum() / d, d**-.5) if d > 0 else (np.nan, np.nan)
for n, a, b in (('1899-1910, none expected for 43.0 yr', 1899, 1910), ('1917-1936, eclipses expected', 1917, 1936), ('1921-1932, deepest part of it', 1921, 1932), ('1943-1954, none expected', 1943, 1954)):
    print(f'  {n:40s} %+.4f; error from phases %.3f, formal %.3f' % (block(a, b)[0], np.nanstd([block(a, b, 24 * P * f)[0] for f in np.linspace(.06, .44, 200)]), block(a, b)[1]))

print('\nSpacing of the seasons: the published modern season (peak 2012.4) is moved back by 1, 2, 3 spacings'); rng = np.random.default_rng(1)
for c in NAMES:
    G, night = scan(*A[c], hours); g = G.sum(2).max(1); u, j = np.unique(night, return_inverse=True); M = np.zeros(G.shape[:2] + (len(u),)); np.add.at(M, (slice(None), slice(None), j), G)
    N = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), 1000).T; on = abs(M).max((0, 1)) > 0; b = GRID[(M[:, :, on].reshape(-1, on.sum()) @ N[on]).reshape(M.shape[:2] + (-1,)).max(1).argmax(0)]; print(f'{NAMES[c]:28s} best %.2f yr (nights resampled, 95%%: %.1f-%.1f; %.3f below 45), best clock %+.2f h' % (GRID[g.argmax()], *np.percentile(b, [2.5, 97.5]), np.mean(b < 45), CLOCK[G[g.argmax()].sum(1).argmax()]))
print('Gain in log-likelihood over no old eclipses, clock free within 2 h\n' + ' ' * 48 + ''.join(f'{c:>8s}' for c in NAMES))
for n, g, se in (('43.0 yr, as published', 43., (1, 2, 3)), ('44.8 yr, published value + 1 sigma', 44.83, (1, 2, 3)), ('46.6 yr, published value + 2 sigma', 46.6, (1, 2, 3)), ('49 yr', 49., (1, 2, 3)), ('98 yr, one gap between 1914 and 2012', 98., (1,)), ('32.7 yr, three gaps', 32.7, (1, 2, 3))):
    print(f'  {n:46s}' + ''.join('%+8.1f' % scan(*A[c], hours, grid=[g], seasons=se)[0].sum(2).max() for c in NAMES))
print('  next season = 1999.2 (start of the modern one in the published model) plus one spacing; for 45, 49 and 52 yr: %.0f, %.0f and %.0f' % (1999.2 + 45, 1999.2 + 49, 1999.2 + 52))

print('\nControls, first analysis'); g = [scan(r, s, wrap(hours + x), clock=[EARLY - .5, EARLY, EARLY + .5])[0].sum(2).max() for x in np.linspace(7, 51, 20)]; print('  same scan at 20 wrong phases: largest gain %+.1f' % max(g))
for true in (43.0, 49.0):
    back = []
    for x in np.linspace(7, 51, 12):
        h = wrap(hours + x); d = sum(season(year, 2012.4 - n * true) for n in (1, 2, 3)); back.append(GRID[scan(r + d * dip(h), s, h, clock=[-.5, 0, .5])[0].sum(2).max(1).argmax()])
    print(f'  planted seasons every {true} yr at 12 wrong phases come back at {min(back)} to {max(back)}')
    if true == 43.0: k = (year >= 1921) & (year < 1932); z = [depth(r + sum(season(year, 2012.4 - n * 43.0) for n in (1, 2, 3)) * dip(wrap(hours + x)), s, wrap(hours + x), k)[0] for x in np.linspace(7, 51, 40)]; print('  planted 43.0-yr eclipses seen in 1921-32: median %.2f mag (68%%: %.2f to %.2f)' % tuple(np.percentile(z, [50, 16, 84])))

print('\nPlates within 1.5 h of an old eclipse, 1908-1922 (hours from the shifted middle; magnitudes fainter than usual; six columns a to f)')
for i in np.argsort(hjd):
    if 1908 <= year[i] < 1922 and abs(wrap(hours[i] - EARLY)) < 1.5: print('  %.2f %-3s%-6s %-6s %+.2f h ' % (year[i], R[i]['series'], R[i]['plate'], R[i]['eclipse'], wrap(hours[i] - EARLY)), ' '.join('%6s' % (R[i][c] and '%+.2f' % float(R[i][c])) for c in NAMES))

print('\nBAMBERG PLATES 1964-1970 (depth over neighbour scatter = sigma; "shuffled": share of 20,000 shuffles of the 1964-70 plates that reach the depth)'); B = list(csv.DictReader(open('bamberg.csv'))); G0 = '3029635712602299776'; pl = sorted({r['plate'] for r in B}); ids = [G0] + sorted({r['gaia_id'] for r in B} - {G0}); info = {r['plate']: (float(r['year']), float(r['hours']), float(r['first_shape'] or 'nan')) for r in B}
Y, H, OWN = np.array([info[p] for p in pl]).T; I = {g: j for j, g in enumerate(ids)}; J = {p: j for j, p in enumerate(pl)}
def bamberg(col, w, need):
    V = np.full((len(pl), len(ids)), np.nan); D = []; out = w < .02; on = (w > .02) & (Y < 1971)
    for x in B: V[J[x['plate']], I[x['gaia_id']]] = float(x[col]) if x[col] else np.nan
    for j in range(len(ids)):
        z = V[:, j]; k = on & np.isfinite(z); o = out & np.isfinite(z); D.append(((w[k] * (z[k] - np.median(z[o]))).sum() / (w[k]**2).sum()) if o.sum() >= 12 and k.sum() >= need(on) else np.nan)
    n = np.array(D[1:]); n = n[np.isfinite(n)]; z = V[:, 0] - np.median(V[out & np.isfinite(V[:, 0]), 0]); k = (Y < 1971) & np.isfinite(z) & np.isfinite(w); sh = np.array([(w[k] * rng.permutation(z[k])).sum() for _ in range(20000)]) / (w[k]**2).sum()
    print(f'depth %.2f mag; {len(n)} neighbours: scatter %.3f, largest %.2f, as deep {(n >= D[0]).sum()}; %.1f sigma; shuffled %.4f' % (D[0], n.std(), n.max(), D[0] / n.std(), (sh >= D[0]).mean())); return z, w
print('first measurement, its own eclipse shape and clock (the test written beforehand asked for over 4 sigma): ', end=''); bamberg('first', OWN, lambda on: 7)
for col in ('first', 'second'):
    for early in (0., -.5, -1.2):
        print(f'{col:7s} clock {early:+.1f} h: ', end=''); z, w = bamberg(col, dip(wrap(H - early)), lambda on: on.sum() - 1)
        if early == -.5: print('\n'.join('     %.2f plate %s %+.2f h  %+.2f' % (Y[j], pl[j], wrap(H[j] - early), z[j]) for j in np.flatnonzero(w > .02)))
