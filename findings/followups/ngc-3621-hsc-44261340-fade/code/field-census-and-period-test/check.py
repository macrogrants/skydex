"""Offline check of the reported numbers. Needs numpy only: python3 check.py

Measured fluxes come from the attached tables. Published luminosities, rates, distance and extinction are typed in below.
"""
import csv, math, os
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
rd = lambda f: list(csv.DictReader(open(os.path.join(H, f))))

# 1. census ---------------------------------------------------------------------------------------------------------
S = rd('sources.csv'); V = {r['id']: r for r in rd('inspected.csv')}
num = lambda r, k: float(r[k])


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

early = [r for r in S if r['selected'] == 'early' and r['target'] == '0']; late = [r for r in S if r['selected'] == 'late']
red = [r for r in early if r['color'] and num(r, 'color') > 1.8]; T = [r for r in S if r['target'] == '1'][0]
q = np.array([num(r, 'late') / num(r, 'early') for r in red])
print('comparison stars: %d early-selected (%d red), %d late-selected' % (len(early), len(red), len(late)))
print('red stars, late/early flux: median %.3f, central 68%% %.3f-%.3f' % (np.median(q), *np.percentile(q, [16, 84])))
print('target: %s -> %s nJy (aperture), ratio %.4f, fade %.2f mag, F555W-F814W %s' % (T['early'], T['late'], num(T, 'late') / num(T, 'early'), 2.5 * math.log10(num(T, 'early') / num(T, 'late')), T['color']))
counts(list(V.values()))
a = V['115653']
print('star A, change from 2003: %.2f mag in May 2023, %.2f in December 2023, %.2f in January 2025' % tuple(2.5 * math.log10(num(a, 'early') / num(a, k)) for k in ('may2023', 'late', 'jan2025')))
multi = [r for r in early if (r['may2023'] or r['jan2025']) and not r['moved_arcsec']]
deep = [r for r in multi if 2.5 * math.log10(num(r, 'early') / max(20., min(num(r, k) for k in ('late', 'may2023', 'jan2025') if r[k]))) >= 2]
print('unmoved stars with more than one late date: %d (%d red); at least 2 mag below 2003 on any late date: %s' % (len(multi), sum(bool(r['color']) and num(r, 'color') > 1.8 for r in multi), [r['id'] for r in deep]))

# star A in the red-star-census follow-up, which gives one mean flux for all late visits
other = os.path.join(H, '..', 'red-star-census', 'census.csv')
if os.path.exists(other):
    O = [r for r in csv.DictReader(open(other)) if r['in_sample'] == '1' and not r['rejected_as'] and num(r, 'f814w_2003_ujy') < 1.5]
    least = lambda r: -2.5 * math.log10((max(num(r, 'f814w_late_ujy'), 0) + 3 * num(r, 'f814w_late_err_ujy')) / num(r, 'f814w_2003_ujy'))
    six = [r for r in O if least(r) > 1.5]; s = [r for r in O if r['id'] == '83182'][0]
    off = 3600 * math.hypot((num(s, 'ra_deg') - num(a, 'ra')) * math.cos(math.radians(num(a, 'dec'))), num(s, 'dec_deg') - num(a, 'dec'))
    print('red-star-census: %d faint red stars faded by more than 1.5 mag at 3 sigma: ids %s' % (len(six), [r['id'] for r in six]))
    print('  star A is its id 83182 (%.2f arcsec away): %s -> %s uJy, mean of %s late visits, %.2f mag' % (off, s['f814w_2003_ujy'], s['f814w_late_ujy'], s['late_visits'], 2.5 * math.log10(num(s, 'f814w_2003_ujy') / num(s, 'f814w_late_ujy'))))

# 2. can any strictly repeating light curve hold every epoch? -----------------------------------------------------------
E = [r for r in rd('epochs.csv') if r['state'] != 'unclear']


def scan(rows, lo=100., hi=8000., step=0.004):
    """Fraction of trial periods (even in log P) for which one phase arc holds all bright epochs and no faint epoch."""
    B = np.array([num(r, 'mjd') for r in rows if r['state'] == 'bright']); F = np.array([num(r, 'mjd') for r in rows if r['state'] == 'faint'])
    base = max(B.max(), F.max()) - min(B.min(), F.min()); P = lo; n = ok = 0; w = tot = 0.
    while P < hi:
        p = np.sort((B / P) % 1); g = np.diff(np.r_[p, p[0] + 1]); f = (F / P) % 1
        good = any(np.all(((f - a) % 1 > 0) & ((f - a) % 1 < d)) for a, d in zip(p, g))
        dl = step * P / base; tot += dl; w += dl * good; n += 1; ok += good; P += dl * P
    return n, ok, w / tot, len(B), len(F)


print('\nperiods 100-8000 d')
print('  all epochs: %d trial periods, %d allowed (%.3f); %d bright, %d faint' % scan(E))
for g in ('optical', 'nir', 'mir'):
    print('  without %-7s: %d trial periods, %d allowed (%.3f); %d bright, %d faint' % ((g,) + scan([r for r in E if r['group'] != g])))
one = [scan([r for k, r in enumerate(E) if k != i])[1] for i in range(len(E))]; print('  leaving out any one epoch: at most %d allowed' % max(one))
print('  without April 2009: faint span %.1f yr' % ((60744.1 - 55179.0) / 365.25))
print('  optical only   : %d trial periods, %d allowed (%.3f); %d bright, %d faint' % scan([r for r in E if r['group'] == 'optical']))
b = [num(r, 'mjd') for r in E if r['state'] == 'bright']; f = [num(r, 'mjd') for r in E if r['state'] == 'faint']
print('  bright span %.1f yr, gap %.1f yr, faint span %.1f yr' % ((max(b) - min(b)) / 365.25, (min(f) - max(b)) / 365.25, (max(f) - min(f)) / 365.25))

# 3. variability before the fade ----------------------------------------------------------------------------------------
r, e = 98.92 / 46.58, 98.92 / 46.58 * math.hypot(5.49 / 98.92, 5.14 / 46.58)
print('\nKs 2000.2/2004.0: %.2f +- %.2f (%.2f mag) from ks.csv; 31/9 uJy = %.2f mag in the first reduction; 2002.2/2004.0 excess 2.63 = %.2f mag' % (r, e, 2.5 * math.log10(r), 2.5 * math.log10(31 / 9.), 2.5 * math.log10(2.63)))

# 4. luminosity -----------------------------------------------------------------------------------------------------------
mu, AI, V2AB = 29.11, 0.071 * 1.526, 0.42
for lab, ab in (('profile fit', 23.164), ('aperture', 23.164 - 0.42)):
    print('M_F814W (Vega) %-11s %.2f   (LBT search limit -6.38)' % (lab, ab - V2AB - mu - AI))
Lp = 9850.
print('late/early luminosity:', ', '.join('%.2f (early %.1e)' % (Lp / L, L) for L in (9.2e4, 5.1e4, 3.2e4, 2.7e4)))

# 5. expected counts --------------------------------------------------------------------------------------------------------
yr = (60306.8 - 52673.8) / 365.25
for f_ in (0.16, 0.39):
    print('failed supernovae expected in NGC 3621 over %.1f yr, failed fraction %.2f: %.3f-%.3f' % (yr, f_, .006 * yr * f_, .010 * yr * f_))
