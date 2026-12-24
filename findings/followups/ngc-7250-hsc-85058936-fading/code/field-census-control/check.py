"""Offline check of the reported numbers. Needs numpy only: python3 check.py

Measured fluxes come from the attached tables. The 2023 confusion noise (from f350lp.py), distance, extinction,
published bright fluxes and rates are typed in below.
"""
import csv, math, os
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
rd = lambda f: list(csv.DictReader(open(os.path.join(H, f)))); num = lambda r, k: float(r[k])


def moved_stars(rows):
    """A star that moved appears twice in the list, once per search direction. Count positions more than 0.8 arcsec apart."""
    p = [(num(r, 'ra') * math.cos(math.radians(num(r, 'dec'))) * 3600, num(r, 'dec') * 3600) for r in rows if r['verdict'] == 'moved']; n = []
    for a in p:
        if all(math.hypot(a[0] - b[0], a[1] - b[1]) > 0.8 for b in n):
            n.append(a)
    return len(p), len(n)


def counts(rows):
    for thr in (1.0, 2.0, 3.0):
        f = [r for r in rows if r['selected'] == 'early' and r['verdict'] == 'variable' and num(r, 'change_mag') >= thr]
        b = [r for r in rows if r['selected'] == 'late' and r['verdict'] == 'variable' and num(r, 'change_mag') >= thr]
        print('changed by >= %.0f mag and confirmed by eye: %d faders besides the target (%d red), %d brighteners' % (thr, len(f), sum(bool(r['color']) and num(r, 'color') > 1.8 for r in f), len(b)))
    v = lambda k: sum(r['verdict'] == k for r in rows)
    print('inspected entries besides the target: %d = %d variable, %d artefact, %d moved (%d distinct stars)' % ((len(rows) - 1, v('variable'), v('artefact')) + moved_stars(rows)))

S, V, L, P = rd('sources.csv'), rd('inspected.csv'), rd('lightcurves.csv'), rd('f350lp_red.csv')

early = [r for r in S if r['selected'] == 'early' and r['target'] == '0']; late = [r for r in S if r['selected'] == 'late']
red = [r for r in early if r['color'] and num(r, 'color') > 1.8]; T = [r for r in S if r['target'] == '1'][0]
q = np.array([num(r, 'late') / num(r, 'early') for r in red])
print('comparison stars: %d early-selected (%d red), %d late-selected' % (len(early), len(red), len(late)))
print('red stars, 2023/2013 flux: median %.3f, central 68%% %.3f-%.3f' % (np.median(q), *np.percentile(q, [16, 84])))
print('target: %s (2013) -> %s (2015) -> %s nJy (2023), fade %.2f mag, F555W-F814W %s' % (T['early'], T['oct2015'], T['late'], 2.5 * math.log10(num(T, 'early') / num(T, 'late')), T['color']))
counts(V)
print('\nid      F814W 2013   2015    2023   F160W   (nJy, aperture; F160W in a 0.20 arcsec aperture)')
for i in dict.fromkeys(r['id'] for r in L):
    g = lambda flt, a, b: [num(r, 'flux_nJy') for r in L if r['id'] == i and r['filter'].startswith(flt) and a < num(r, 'mjd') < b]
    m = lambda x: '%7.0f' % np.median(x) if x else '      -'
    print('%-7s' % i, m(g('F814W', 56000, 57000)), m(g('F814W', 57000, 58000)), m(g('F814W', 60000, 61000)), m(g('F160W', 0, 1e5)))
lp = np.array([num(r, 'flux_nJy') for r in L if r['id'] == '6876' and r['filter'] == 'F350LP'])
print('star A (6876) in F350LP: median %.0f nJy, robust scatter %.1f%%, largest deviation %+.0f%%, %d visits' % (np.median(lp), 148.26 * np.median(abs(lp - np.median(lp))) / np.median(lp), 100 * (lp[np.argmax(abs(lp - np.median(lp)))] / np.median(lp) - 1), len(lp)))

# local confusion noise in 2023, from 1500 apertures 0.3-2 arcsec away: half the 16-84% range, nJy (measured with census images)
for n, e, l in (('target', 443, 25.4), ('6876', 391, 7.6)):
    print('%s: 2023 flux %.0f +- 17 nJy, fade above %.1f mag at 3 sigma' % (n, l, 2.5 * math.log10(e / (l + 3 * 17.))))

c = [r for r in P if num(r, 'dchi2') > 20 and num(r, 'chi2_quad') < 30 and num(r, 'quad_swing') >= 0.2 and r['target'] == '0']; t = [r for r in P if r['target'] == '1'][0]
print('\nF350LP over 75 days: target swing %.0f%%; %d of %d other red stars swing by 20%% or more, %d by as much as the target' % (100 * num(t, 'quad_swing'), len(c), len(P) - 1, sum(num(r, 'quad_swing') >= num(t, 'quad_swing') for r in c)))


def allowed(lo, hi, step=0.004):
    """Share of trial periods (even in log P) for which one phase arc holds the 2013 epochs and neither the 2015 nor the 2023 epochs."""
    B = np.array([num(r, 'mjd') for r in L if r['id'] == '949' and num(r, 'mjd') < 57000]); F = np.array([57306.9, 60234.5, 60240.4, 60240.7, 60244.3])
    base = F.max() - B.min(); q = lo; ok = tot = 0.
    while q < hi:
        p = np.sort((B / q) % 1); g = np.diff(np.r_[p, p[0] + 1]); f = (F / q) % 1; dl = step * q / base
        ok += dl * any(np.all(((f - a) % 1 > 0) & ((f - a) % 1 < d)) for a, d in zip(p, g)); tot += dl; q += dl * q
    return ok / tot


print('strictly repeating light curves allowed by the target epochs: ' + ', '.join('%.0f%% of periods at %d-%d d' % (100 * allowed(a, b), a, b) for a, b in ((100, 300), (300, 1000), (1000, 3000), (100, 3000))))
mu, AI, V2AB = 31.48, 0.153 * 1.526, 0.42
for f in (587., 713.):
    print('M_F814W (Vega) at %.0f nJy: %.2f' % (f, 31.4 - 2.5 * math.log10(f) - V2AB - mu - AI))
yr = (60240 - 56598) / 365.25
print('failed supernovae expected in %.1f yr per 1 Msun/yr of star formation: %.3f (0.01 core collapses per Msun, failed fraction 0.16)' % (yr, .01 * yr * .16))
