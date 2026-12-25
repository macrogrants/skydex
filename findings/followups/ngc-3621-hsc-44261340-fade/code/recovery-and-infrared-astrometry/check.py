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

# December update. Verify derived tables without downloading anything.
import json
from statistics import pstdev

def bundle(name):
    return json.loads(Path(__file__).with_name(name+'.json').read_text(encoding='utf-8'))

def select(rows, **wanted):
    return [r for r in rows if all(r[k] == str(v) for k,v in wanted.items())]

def get(rows, **wanted):
    r, = select(rows, **wanted)
    return r

screens = bundle('screens')
for row in screens['ceiling']:
    launch, c, e, l = (float(row[k]) for k in ('launch','C','e','l'))
    for yr in (26,27):
        p = ((2023.99-launch)/(2000.99+yr-launch))**2
        check(c+(e-c)*((l-c)/(e-c))**p, float(row['max'+str(yr)]), 1e-8)
    if launch == 2008 and c in (0,.05):
        print('Steady light',c,'maximum 2026 flux',row['max26'])
        if not c:
            check(float(row['max27'])-float(row['max26']),.071,.0005)

for row in screens['future']:
    p, q = [(15.99/t)**2 for t in (18.99,19.99)]
    c, x, y = (float(row[k]) for k in ('Cmax','lowX','highX'))
    for a, col, col2 in ((p,'F26','F26'),(q,'F27low','F27high')):
        check(.10*x**(a-1),float(row[col]),1e-8)
        check(c+(3-c)*y**a,float(row[col2]),1e-8)
    if row['F26']=='0.2':
        print('At 0.200, 2027 range',row['F27low'],row['F27high'])
for label, expected in [('repeat',.44),('long',.75)]:
    rows = select(screens['repeats'],label=label,test='fast27')
    check(mean(float(r['fraction']) for r in rows),expected,.005)

sky = table('february')
check(len(sky),285)
for field, ref in [('Jloss',5.31),('Hloss',6.63),('J',-.31),('H',-1.07),('dK',.54)]:
    check(float(sky[0][field]),ref,.005)
for tag, keys, scatter, count in [('K',['dK'],.98,0),('JHK',['J','H','dK'],3.71,1)]:
    target, *background = [sum(float(r[k]) for k in keys) for r in sky]
    check(pstdev(background),scatter,.005)
    for r in table('minima',tag=tag):
        floor = .15*float(r['lower'])
        check(floor,float(r['min015']),1e-7)
        check(target,float(r['observed']),1e-7)
        rank = sum(v+floor<=target for v in background)
        check(rank,int(r['aslow015']))
        if r['launch']=='2008' and r['av']=='2.1' and r['s']=='1.5':
            check(rank,count)
            print(tag,'s=1.5 floor',round(floor,3),'measured',round(target,3),
                  'field SD',round(pstdev(background),3),'as low',rank,len(background))
for r in screens['alternate']:
    check(float(r['ratio']),float(r['minimum'])*float(r['gain'])/float(r['assumedKloss']),1e-7)
for r in screens['fitted']:
    check(float(r['optical'])+float(r['infrared']),float(r['cost']),1e-5)
    check(float(r['Y'])/float(r['L']),float(r['R']),1e-6)
for tag,s,expected in [('nominal',0,.41),('nominal',1.5,20.12),('alllow',1.5,9.27)]:
    forced, free = [float(get(screens['fitted'],tag=tag,s=s,test=t)['cost']) for t in ('D0.15','free')]
    check(forced-free,expected,.01)
    print(tag,'s',s,'increase in fit cost',round(forced-free,2))

positions = bundle('positions')
check(max(int(r['exceed']) for r in positions['injected']),1)
for r in positions['spitzer']:
    check(float(r['qH'])-float(r['qnorth']),float(r['split']),2e-5)
for r in positions['colors']:
    check(float(r['Y26'])/.1,float(r['direct']),1e-7)
for rad,jitter,n in [(10,5,520),(40,5,25),(40,12,86)]:
    check(int(get(positions['trials'],kind='old_giant',r=rad,jitter=jitter)['as_faint']),n)
shells = bundle('shells')
for growth,expected in [(0,12.89),(70,8.47)]:
    rows = select(shells['predicted'],E=growth,yr=2026.99)
    check(mean(float(r['F1000']) for r in rows),expected,.005)
check(float(get(shells['growth'],T=1400)['E']),69,.1)

cycle = bundle('cadence')
for model in cycle['proposed']:
    worst = max(abs(float(model[r['night']+r['ref']])-float(r['tgt']))/float(r['sd'])
                for r in cycle['measured'] if r['night'].startswith('S2025'))
    check(worst,float(model['worst25']),1e-5)
for r in cycle['windows']:
    term=(2*math.pi*7*float(r['gap'])/float(r['minPeriod']))**2
    check(1-term*(float(r['peak'])+.2)/16-1e-7,float(r['bound']),1e-8)

archives = bundle('archives')
check(sum(float(r['mflux'])>0 for r in archives['comparisons']),40)
check(len(archives['comparisons']),41)
first,last = archives['south']
for key,ratio in [('pA',1.03),('fA',1.48)]:
    check(float(last[key])/float(first[key]),ratio,.005)
check(float(get(archives['release'],key='hst')['lateF814W']),0)
check(int(get(archives['release'],key='S33072')['status']),404)
check(sum(int(r['hits']) for r in archives['index']),4)
print('Archive snapshot and update checks passed.')
