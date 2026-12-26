"""Rebuilds the numbers of the entry from the tables in this folder. Needs numpy only; runs about three minutes.
Slope: m(step) = S * m(G) + constant, fitted in flux: flux = a * 10^(-0.4 S x), x = G - median G. S = 1 means that the step loses the same share of light as G."""
import csv, json, sys, numpy as np
rng = np.random.default_rng(5)
rows = list(csv.DictReader(open('gaia_visits.csv'))); num = lambda s: float(s) if s not in ('', 'nan') else np.nan
V = {k: np.array([num(r[k]) for r in rows]) for k in rows[0]}
pred = {r['step']: r for r in csv.DictReader(open('predictions.csv'))}
STEPS = [k for k in pred if k not in ('BP', 'RP')]; MODELS = [k for k in next(iter(pred.values())) if k not in ('step', 'instrument', 'extra_scatter', 'planted_grey_median', 'planted_grey_scatter')]
x = V['G_mag'] - np.median(V['G_mag']); ex = np.hypot(1.0857 / V['G_snr'], .004)


def solve(S, x, ex, y, ey, s, k, robust):
    """amplitude a for each trial slope S, cost, residuals in sigma"""
    m = 10 ** (-.4 * S[:, None] * x[None]); a = np.median(y[k] / m[:, k], axis=1)
    for _ in range(4):
        v = ey ** 2 + s ** 2 + (.921 * S[:, None] * a[:, None] * m) ** 2 * ex ** 2; w = 1 / v
        if robust: w = w / (1 + (np.abs(y - a[:, None] * m) / np.sqrt(v) / 2) ** 2)
        a = np.sum((w * m * y)[:, k], 1) / np.sum((w * m * m)[:, k], 1)
    r = (y - a[:, None] * m) / np.sqrt(v); c = np.sum(4 * np.log1p((r / 2) ** 2), 1) if robust else np.sum(r[:, k] ** 2, 1)
    return c + np.sum(np.log(v[:, k]), 1), r


def best(f):
    grid = np.arange(0, 2.501, .1); i = int(np.argmin(f(grid)[0])); g = grid[i] + np.linspace(-.12, .12, 25); c = f(g)[0]; j = int(np.clip(np.argmin(c), 1, 23)); p = np.polyfit(g[j - 1:j + 2] - g[j], c[j - 1:j + 2], 2)
    return g[j] + (np.clip(-p[1] / (2 * p[0]), -.01, .01) if p[0] > 0 else 0)


def slope(x, ex, y, ey, s, clip=3.5):
    """both-axes errors, extra noise s, robust start, then clipping at 3.5 sigma"""
    k = np.ones(len(x), bool); S = best(lambda g: solve(g, x, ex, y, ey, s, k, True)); r = solve(np.array([S]), x, ex, y, ey, s, k, True)[1][0]
    for _ in range(4):
        k = np.abs(r) < clip; S = best(lambda g: solve(g, x, ex, y, ey, s, k, False)); r = solve(np.array([S]), x, ex, y, ey, s, k, False)[1][0]
    return S, k


def band(name, idx):
    y, e = V[name][idx], V[name + '_err'][idx]; q = np.isfinite(y) & (y > 0) & np.isfinite(e); s = float(pred[name]['extra_scatter']); xx, xe, y, e = x[idx][q], ex[idx][q], y[q], e[q]
    if name not in ('BP', 'RP'):   # faint steps: error from the expected flux, not from the noisy reading
        h = np.median(y) * 10 ** (-.4 * (xx - np.median(xx))); e = np.sqrt(np.clip(np.polyval(np.polyfit(y, e ** 2, 1), h), (e.min() * .8) ** 2, None))
    return slope(xx, xe, y, e, s)


out = {}; n = len(x); every = np.arange(n); out['visits'] = n; out['G range'] = [round(float(V['G_mag'].min()), 2), round(float(V['G_mag'].max()), 2)]
print('G from %.2f to %.2f over %d transits' % (*out['G range'], n)); BOOT = 250
for b in ('BP', 'RP'):
    S, k = band(b, every); v = np.array([band(b, rng.integers(0, n, n))[0] for _ in range(BOOT)]); e = 1.4826 * np.median(np.abs(v - np.median(v))); out[b] = [round(float(S), 3), round(float(e), 3), int(k.sum()), len(k)]
    print('%s against G: slope %.3f +- %.3f (%d of %d transits kept)' % (b, S, e, k.sum(), len(k)), ' predicted:', {m: round(float(pred[b][m]), 2) for m in MODELS})
S = np.array([band(k, every)[0] for k in STEPS]); boot = np.array([[band(k, i)[0] for k in STEPS] for i in (rng.integers(0, n, n) for _ in range(BOOT))])
lo, hi = np.nanpercentile(boot, [16, 84], 0); sd = (hi - lo) / 2; C = np.cov(np.clip(boot, S - 4 * sd, S + 4 * sd).T) + np.diag([(float(pred[k]['planted_grey_scatter']) / 2) ** 2 for k in STEPS]); I = np.linalg.inv(C)   # second term: scatter of planted fades in 4 constant stars
out['steps'] = {k: [round(float(a), 3), round(float(b), 3)] for k, a, b in zip(STEPS, S, sd)}
for k, a, b in zip(STEPS, S, sd): print('  %s nm  %.3f +- %.3f' % (k, a, b))
print('chi-square for %d steps, no free number / with a free overall factor' % len(STEPS)); out['chi2'] = {}
for m in MODELS:
    v = np.array([float(pred[k][m]) for k in STEPS]); a = (v @ I @ S) / (v @ I @ v); c = [float((S - v) @ I @ (S - v)), float((S - a * v) @ I @ (S - a * v))]; out['chi2'][m] = [round(z, 1) for z in c]; print('  %-24s %7.1f %7.1f' % (m, *c))
lam = np.array([np.mean([float(z) for z in k.split('-')]) for k in STEPS]); al = np.linspace(-2, 3, 1001); cc = []
for a in al: v = (lam / 600) ** -a; f = (v @ I @ S) / (v @ I @ v); cc.append((S - f * v) @ I @ (S - f * v))
cc = np.array(cc); w = al[cc < cc.min() + 1]; out['alpha'] = [round(float(z), 3) for z in (al[cc.argmin()], w[0], w[-1])]; print('depth ~ wavelength^-alpha: alpha %.3f (%.3f to %.3f)' % tuple(out['alpha']))

print('Same slopes before and after August 2016 (date chosen after seeing the data)'); out['split'] = {}; day = V['time_bjd_tcb_minus_2455197.5']; W = 1 / sd ** 2
halves = {'blue': np.array([float(k.split('-')[1]) <= 515 for k in STEPS]), 'red': np.array([float(k.split('-')[0]) >= 680 for k in STEPS])}
for name, idx in (('before', every[day < 2430]), ('after', every[day >= 2430])):
    f = lambda s, h: (s[..., h] * W[h]).sum(-1) / W[h].sum(); dev = lambda v: float(1.4826 * np.nanmedian(np.abs(v - np.nanmedian(v))))
    s0 = np.array([band(k, idx)[0] for k in STEPS]); picks = [rng.choice(idx, len(idx)) for _ in range(120)]; b0 = np.array([[band(k, i)[0] for k in STEPS] for i in picks]); row = {'visits': len(idx)}
    for h, m in halves.items(): row[h + ' spectra'] = [round(float(f(s0, m)), 2), round(dev(f(b0, m)), 2)]
    row['blue / red'] = [round(float(f(s0, halves['blue']) / f(s0, halves['red'])), 2), round(dev(f(b0, halves['blue']) / f(b0, halves['red'])), 2)]; row['BP photometry'] = [round(float(band('BP', idx)[0]), 2), round(dev(np.array([band('BP', i)[0] for i in picks])), 2)]
    if name == 'after':   # enough passages for a full comparison with the models
        e = (np.nanpercentile(b0, 84, 0) - np.nanpercentile(b0, 16, 0)) / 2; J = np.linalg.inv(np.cov(np.clip(b0, s0 - 4 * e, s0 + 4 * e).T) + np.diag([(float(pred[k]['planted_grey_scatter']) / 2) ** 2 for k in STEPS])); row['chi2'] = {m: round(float((s0 - v) @ J @ (s0 - v)), 1) for m in MODELS for v in [np.array([float(pred[k][m]) for k in STEPS])]}
    out['split'][name] = row; print('  %-7s' % name, row)

g17 = V['G_mag'][(day >= 2610) & (day < 2975)]; g14 = V['G_mag'][day < 2500]; out['bright state'] = {'median G to Oct 2016': round(float(np.median(g14)), 2), 'median G Mar 2017 to Jan 2018': round(float(np.median(g17)), 2), 'scatter': round(float(g17.std()), 3), 'visits': len(g17)}; print('Bright state', out['bright state'])

print('ZTF, 30-day averages: change in r / change in g'); Z = list(csv.DictReader(open('ztf_30day.csv'))); out['ztf'] = {}


def ratio(x, ex, y, ey):
    t = np.linspace(-1.5, 1.5, 30001); k = np.tan(t)[:, None]; w = 1 / (ey ** 2 + k ** 2 * ex ** 2); a = np.sum(w * (y - k * x), 1) / w.sum(1); return float(np.tan(t[np.argmin(np.sum(w * (y - k * x - a[:, None]) ** 2, 1))]))


for star in dict.fromkeys(r['star'] for r in Z):
    q = np.array([[float(r[c]) for c in ('g', 'g_err', 'r', 'r_err')] for r in Z if r['star'] == star]).T; k = ratio(*q); v = [ratio(*q[:, rng.integers(0, q.shape[1], q.shape[1])]) for _ in range(200)]; lo, hi = np.percentile(v, [16, 84]); out['ztf'][star] = [round(k, 3), round((hi - lo) / 2, 3), q.shape[1]]
    print('  %-15s %.3f +- %.3f  (%d averages)' % (star, k, (hi - lo) / 2, q.shape[1]))
if '--save' in sys.argv: json.dump(out, open('numbers.json', 'w'), indent=1)
