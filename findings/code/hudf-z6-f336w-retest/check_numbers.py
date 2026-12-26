"""Recomputes the numbers quoted on the page from fluxes.csv, noise.csv, blanks.csv and refill_settings.csv.
Fluxes are in units of the published brightness (F336W 28.52, F275W 28.32, AstroSat N242W 27.16 mag; for F225W the unit is 27.16 mag).  Needs numpy."""
import csv, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + '/'
rows = lambda f: list(csv.DictReader(open(D + f)))
FL, NO = rows('fluxes.csv'), {(r['reduction'], r['image'], r['radius_arcsec']): r for r in rows('noise.csv')}
PUB = {'2026_F336W': .15, '2012_F336W': .15, '2012_F275W': .20, '2012_F225W': .13}          # published error, mag
ERR = {k: v * .4 * np.log(10) for k, v in PUB.items()}
SEVEN = ['G1', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8']                                            # the AstroSat stack
RED = ('first', 'second', 'blind')


def one(red, img, r, names=None):
    """mean flux, its error, number of galaxies; divided by what planted sources return"""
    v = [float(q['flux_in_published_units']) for q in FL if (q['reduction'], q['image'], q['radius_arcsec']) == (red, img, r)
         and (q['galaxy'] in names if names else q['covered'] == 'yes')]
    n = NO[red, img, r]; p = float(n['planted_source_returns'] or 1)
    return np.mean(v) / p, float(n['scatter_of_one_blank_place']) / np.sqrt(len(v)) / p, len(v)


def line(lab, m, s, n, e):
    print(f'   {lab:7s} {n:2d} galaxies: {m:+.2f} +- {s:.2f} of the published light | published value excluded at {(1-m)/s:4.1f} sigma, '
          f'{(1-m)/np.hypot(s, e):.1f} with the published error | a source of that brightness would be {1/s:.1f} sigma')


for img, r, names in (('2026_F336W', '0.30', None), ('2026_F336W', '0.15', None), ('2012_F336W', '0.30', None), ('2012_F275W', '0.30', None),
                      ('2012_F336W', '0.15', None), ('2012_F275W', '0.15', None), ('2012_F225W', '0.30', SEVEN)):
    print(f'{img}, circle of {r} arcsec' + (', the seven AstroSat galaxies' if names else ''))
    for red in RED:
        if (red, img, r) in NO: line(red, *one(red, img, r, names), ERR[img])

print('All ten: eight from 2026, G1 and G5 from the 2012 mosaic, 0.30 arcsec')
for red in RED:
    m, s, n = one(red, '2026_F336W', '0.30'); a, t, k = one(red, '2012_F336W', '0.30', ['G1', 'G5'])
    line(red, (n * m + k * a) / 10, np.hypot(n * s, k * t) / 10, 10, ERR['2012_F336W'])

print('Two-sigma upper limit on the mean light per galaxy, if point-like, 0.30 arcsec: ' + ', '.join(f"{28.52 - 2.5 * np.log10(max(one(q, '2026_F336W', '0.30')[0], 0) + 2 * one(q, '2026_F336W', '0.30')[1]):.1f} mag ({q})" for q in RED))
print('Worst case, 0.30 arcsec: published value lowered by 3.5% (Galactic dust, which the paper corrects for) and by 18% (largest charge-transfer loss measured, fourth/loss.py)')
f = .965 * .823
for red in RED: m, s, n = one(red, '2026_F336W', '0.30'); print(f'   {red}: {(f-m)/s:.1f} sigma, {(f-m)/np.hypot(s, f*ERR["2026_F336W"]):.1f} with the published error')
print('Second reduction without leaving out blank places that hold a source')
B = rows('blanks.csv'); rng = np.random.default_rng(4); p = float(NO['second', '2026_F336W', '0.30']['planted_source_returns'])
b = np.array([float(q['second_r30_no_cut']) for q in B]) / p; m = one('second', '2026_F336W', '0.30')[0]; s = b.std() / 8**.5
print(f'   +- {s:.2f}: {(1-m)/s:.1f} sigma, {(1-m)/np.hypot(s, ERR["2026_F336W"]):.1f} with the published error; '
      f'{np.mean(rng.choice(b, (100000, 8)).mean(1) > 1):.1%} of blank stacks reach the published brightness')
low = np.mean([np.mean(rng.choice(b, (200000, 8)).mean(1) + 1 <= m) for _ in range(20)])
print(f'   blank stacks plus the published light that come out as faint as the galaxies: {low:.4%} (of 4 million)')
print('Blank places that hold a source kept, all three reductions (errors of the first and blind ones: other_tests.csv, from first/nocut.py and blind/nocut.py; 12.24 nJy is the published light in the circle)')
for red, s in (('first', .258), ('second', s), ('blind', 2.52 / 12.24)):
    m = one(red, '2026_F336W', '0.30')[0]; e = ERR['2026_F336W']
    print(f'   {red}: {(1-m)/s:.1f} sigma, {(1-m)/np.hypot(s, e):.1f} with the published error; with the worst case above as well {(f-m)/s:.1f} and {(f-m)/np.hypot(s, f*e):.1f}')
print('Median instead of mean of the eight galaxies, 0.30 arcsec (error: scatter of medians of eight blank places)')
for red in RED:
    p = float(NO[red, '2026_F336W', '0.30']['planted_source_returns'])
    v = np.median([float(q['flux_in_published_units']) for q in FL if (q['reduction'], q['image'], q['radius_arcsec'], q['covered']) == (red, '2026_F336W', '0.30', 'yes')]) / p
    s = np.median(rng.choice([float(q[red + '_r30']) for q in B], (200000, 8)), axis=1).std() / p
    print(f"   {red}: {v:+.3f} +- {s:.2f}: published value excluded at {(1-v)/s:.1f} sigma, {(1-v)/np.hypot(s, ERR['2026_F336W']):.1f} with the published error")
print('Share of stacks of eight blank places that reach the published brightness, 0.30 arcsec (4,000 of the blank places of each reduction)')
for red in RED: b = np.array([float(q[red + '_r30']) for q in B]) / float(NO[red, '2026_F336W', '0.30']['planted_source_returns']); print(f'   {red}: {np.mean(rng.choice(b, (200000, 8)).mean(1) > 1):.3%}')

print('Mask-and-refill imitation, settings that mask 8 to 15% of the pixels (the range given in the paper)')
S = rows('refill_settings.csv')
for lab, k in (('8-15%', [q for q in S if 8 <= float(q['masked_percent']) <= 15]), ('under 6%', [q for q in S if float(q['masked_percent']) < 6])):
    g = lambda c, b=None: [float(q[c]) for q in k if q[c] and (b is None or q['filter_band'] == b)]
    print(f"   {lab} masked, {len(k)} rows: blank stacks average {min(g('blank_stacks_mean_sigma')):+.1f} to {max(g('blank_stacks_mean_sigma')):+.1f} sigma, "
          f"above 3 sigma in {min(g('blank_stacks_above_3_sigma_percent')):.0f} to {max(g('blank_stacks_above_3_sigma_percent')):.0f}%; "
          + '; '.join(f"galaxies in {b} {min(g('galaxies_sigma', b)):+.1f} to {max(g('galaxies_sigma', b)):+.1f} sigma" for b in ('F336W', 'F275W')))
