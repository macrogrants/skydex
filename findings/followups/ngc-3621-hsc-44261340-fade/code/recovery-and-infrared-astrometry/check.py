#!/usr/bin/env python3
"""Run python3 check.py beside the CSVs. Flux units are microjanskys.
Replays selected calculations on published tables. This does not reduce
images, fit dust models or rerun injection experiments. The historical
index of 87 tests supplies context only.
"""
import csv
import math
from datetime import date
from pathlib import Path
from statistics import mean


def table(name, **selection):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8', newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k] == v for k, v in selection.items())]


def check(value, expected, tolerance=0):
    if abs(value - expected) > tolerance or not math.isfinite(value):
        raise ValueError(f'Expected {expected} within {tolerance}, found {value}')


for method in ('flc', 'drc'):
    for r in table('color_inject', method=method, variant='base'):
        flux = float(r['target']) * float(r['planted']) / float(r['increment'])
        check(flux, float(r['cal']), 0.00001)
        if r['key'] in ('e555', 'e814', 'l814'):
            print(method, r['key'], f'{flux:.3f}')

# Adopted total fluxes include allowances for variation between methods.
early, late = 3.0, 0.10
tau = math.log(early / late)
print(f'F814W decline {1 - late/early:.1%}')
for launch in (date(2004, 1, 28), date(2008, 1, 1), date(2008, 2, 15)):
    ratio = (date(2023, 12, 28) - launch).days / (date(2026, 12, 28) - launch).days
    gain = math.exp(tau * (1 - ratio**2))
    print(f'Direct light, launch {launch}, December 2026 gain {gain:.2f}x')

fits = table('color_M2fit', tail='BT')
for r in fits:
    check(float(r['I26']), late * float(r['A26']), 1e-6)
    print(f"Graphite model, share {float(r['u']):.1%}, F814W 2026 / 2027 and F200W 2027",
          *(f'{float(r[k]):.3f}' for k in ('I26', 'I27', 'F200W27')))
midpoint = mean(float(r['I26']) for r in fits) - late
check(midpoint, 0.0891, 0.0001)
for branch, expected in [('fast', 0.975), ('slow', 0.014)]:
    rows = [r for r in table('depth_results', branch=branch) if r['case'] in ('EL', 'LE')]
    trials = sum(int(r['n']) for r in rows)
    check(trials, 5664)  # Eight pairings reuse the same 708 positions.
    above = sum(round(int(r['n']) * float(r['above'])) for r in rows)
    check(above / trials, expected, 0.0005)
    print(f'Repeat simulation, {branch}, above +{midpoint:.4f}, {above/trials:.1%}')

ks, = table('adopt', band='Ks')
lost = float(ks['stellar_uJy'])
joint, = table('recovery', date='26', ref='13', radius='0.84', nstar='2')
fraction = float(joint['return_fraction'])
check(fraction, -0.027, 0.0005)
print(f"K_s loss {lost}, recovery {fraction:.1%}, control SD {float(joint['sd']):.1%}")
for model, expected in [('CG', 1), ('S08G', 51)]:
    r, = table('oxygen_ks', id=model)
    prediction = float(r['Kdelta']) / lost
    check(prediction, float(r['G']), 1e-6)
    check(int(r['aslow']), expected)
    print(f"{r['name']} K_s prediction {prediction:.1%}, trials as low {r['aslow']}/{r['n']}")

main, = table('paired', tag='main', site='0')
for ch in ('1', '2'):
    visits = table('light', ch=ch)
    late_mean = mean(float(r['flux']) for r in visits if r['date'] >= '2014')
    for r in visits:
        if r['date'].startswith('2004'):
            key = 'may' if r['date'][5:7] == '05' else 'june'
            check(float(r['flux']) - late_mean, float(main[key + ch]), 1e-5)
    # A common 2004 fit weights the two visits differently.
    print(f"Spitzer channel {ch}, fitted decline {float(main['fixed'+ch]):.2f}")
for tag, expected in [('plantH', 38), ('plantN', 5)]:
    sims = table('paired', tag=tag)
    count = sum(float(r['loss']) >= float(main['loss']) for r in sims)
    check(count, expected)
    check(len(sims), 156)
    print(tag, 'at least observed preference for H', count, 'of', len(sims))

for r in table('jack', group='2008R', n='2'):
    print(f"2008 residual vs {r['year']} scene {float(r['F']):+.2f}, local scatter {float(r['mad']):.2f}")
a, b = sorted(table('sss_orphans', date_utc='2009-02-05'), key=lambda r: float(r['MJD']))
factor = 10**(0.4 * (float(a['mag']) - float(b['mag'])))
dt = 1440 * (float(b['MJD']) - float(a['MJD']))
miss = math.hypot(*(float(b[k]) - float(a[k])/factor for k in ('east_as', 'north_as')))
check(miss, 1.91, 0.005)
print(f'Siding Spring {factor:.2f}x in {dt:.1f} minutes, fixed-blend mismatch {miss:.2f} arcsec')
