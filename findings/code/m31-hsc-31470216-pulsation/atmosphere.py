"""Run with python3 atmosphere.py. Checks of derived numbers only, no image or template downloads."""
import csv
from math import hypot, log10
from pathlib import Path
from statistics import median


def data(name):
    with Path(__file__).with_name('atm-' + name + '.csv').open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def close(measured, quoted, tol=0.005):
    if abs(measured - quoted) > tol:
        raise ValueError((measured, quoted))


red, blue = (next(r for r in data('optical') if r['band'] == band and r['kernel'] == '2')
             for band in ('814', '475'))
ratio = float(red['ap16']) / float(blue['ap16'])
distance = hypot(*(float(red[k]) - float(blue[k]) for k in ['east', 'north']))
close(ratio, 40.1, 0.05)
close(distance, .008, .0005)
print('HST red/blue change and separation (arcsec)', ratio, distance)

mag = []
for col, flux, conv, zp in [('d110', 23.1014297, .06802620124, 26.042),
                            ('d160', 30.3706265, .15289829374, 24.662)]:
    correction = median(float(r[col]) for r in data('zeropoints'))
    mag.append(zp - 2.5 * log10(flux / conv) - correction)
    print(col, 'corrected microJy, Vega mag', flux * 10**(.4 * correction), mag[-1])
expected = 24.407 - 6.29 - 3.35 * (log10(323.4) - 2.3)
print('F110W-F160W, predicted F160W mean, single-epoch offset', mag[0]-mag[1], expected, mag[1]-expected)
close(mag[0] - mag[1], .84)
close(mag[1]-expected, 1.25)

for group, n, central in [('target', 1, .856), ('m', 72, .801), ('c', 11, .259)]:
    v = [float(r['ratio']) for r in data('cn') if r['type'] == group]
    close(len(v), n)
    close(median(v), central, .0005)
    print('CN/TiO', group, len(v), median(v), 'max', max(v))
rises = data('rises')
for r in rises:
    changing = float(r['ratio']) * (1-1/float(r['CNrise'])) / (1-1/float(r['TiOrise']))
    close(changing, float(r['varratio']), .00001)
    close(changing / float(r['mmedian']), float(r['var_vs_m']), .00001)
    if (r['method'], r['lim'], r['norm']) == ('f3','21.3','median'):
        print('CFHT CN and TiO flux factors, changing ratio', r['CNrise'], r['TiOrise'], changing)
relative = [float(r['var_vs_m']) for r in rises]
print('relative to M median', len(relative), min(relative), max(relative))

for r in data('ztf'):
    if r['test'] in ('phase','phase_no22','summer_fall'):
        x, y = float(r['e']), float(r['n'])
        print('ZTF', r['test'], 'T/N change and separation', r['T'], r['N'], hypot(x,y), hypot(x+.269,y-.741))
irac = data('irac')
near = sum(float(r['sepHSC']) < float(r['sepNW']) for r in irac)
close(near, 144)
print('IRAC fits closer to HSC', near, 'of', len(irac))
for r in irac:
    if (r['method'],r['high'],r['sigma'],r['size']) == ('aligned','both','0.8','4.9'):
        print('IRAC channel, target change, target and neighbor distances',
              r['channel'], r['HSC'], r['sepHSC'], r['sepNW'])

fields = 'd475 d814 low814 low110 low160 d36 d45'.split()
obs = [.60,27.,3.4,28.14,38.43,23.,20.]
scales = [.115,3.,1.1,3.,4.,7.,7.]
for r in data('models') + data('patches'):
    costs = [((float(r[k])-v)/s)**2 for k,v,s in zip(fields,obs,scales)]
    selection = r.get('selection','patches')
    score = sum(costs[:5] if selection == 'HST' else costs)
    if selection == 'patches':
        # Squared penalties for exceeding the soft luminosity and contamination bounds.
        score += (100 * max(0., float(r['L'])/15000-1))**2
        if float(r['blend']):
            score += sum((100 * max(0., float(r[c])/float(r['blend'])-1))**2
                         for c in ('contamI','contamJ','contamH'))
    close(score, float(r.get('score') or r['cost']), .001)
    print(r.get('kind') or 'blend '+r['blend'], selection, round(score,3), 'IR', r['d36'], r['d45'])

a = (2*(323.4/365.25)**2)**(1/3)
T1 = 278.3 * 5000**.25
print('illustrative orbit AU, K, 1500 K radius AU', a, T1/a**.5, (T1/1500)**2)
close(a, 1.16)
close((T1/1500)**2, 2.43)
