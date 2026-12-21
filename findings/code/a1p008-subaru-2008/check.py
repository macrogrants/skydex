"""Run with Python 3.9 or newer. Recalculate the table and map checks from saved reductions.

centers.csv contains nominal track centers. halves.csv gives fitted half-night
centroids. The first four rows are shared by the two alternatives. An edge flag
means the centroid hit the search boundary. fit residuals use row numbers 0 to 5
within each alternative. The orbits are conditional. They are not propagated by
this script. The Find_Orb projections in propagated.csv allow a second RMS check.

Frames describe the HDU 10 data pool and path offsets from the search center.
The full, early and late contrast grids use the difference reduction. Rows
increase north, columns east, with 0.20 arcsec cells and a center of (24,24).
The alternative in the last set of grids lies at (row 36, column 24).
endpoints.csv uses the separate, paired September 29 reduction.
"""
import csv
import math
from pathlib import Path

def rows(stem):
    with Path(__file__).with_name(stem+'.csv').open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def sep(a,b):
    x,y,z,t=[math.radians(float(k)) for k in (a['ra'],a['dec'],b['ra'],b['dec'])]
    return math.degrees(math.acos(min(1,math.cos(x-z)*math.cos(y)*math.cos(t)+math.sin(y)*math.sin(t))))*3600

def rms(values):
    return math.sqrt(sum(x*x for x in values)/len(values))

c=rows('centers')
frames=rows('frames')
assert len(frames)==len(set(r['mosaic'] for r in frames))==196
assert [sum(q['date_utc']==r['date_utc'] for q in frames)for r in c[:3]]==[69,68,59]
print('Hours and arcsec between centers',24*(float(c[1]['mjd'])-float(c[0]['mjd'])),sep(c[0],c[1]))
assert abs(sep(c[2],c[3])-2.4)<.0001
for q in rows('nearest'):
    a=next(r for r in c if (r['date_utc'],r['role'])==(q['date_utc'],q['role']))
    assert abs(sep(a,q)-float(q['distance_arcsec']))<.001
    if q['source']=='irregulars':
        pool=[r for r in rows('satellites')if int(r['index'])==min(c.index(a),2)]
        assert len(pool)==10 and abs(min(sep(a,r)for r in pool)-sep(a,q))<.001
    print(q['date_utc'],q['role'],q['object'],q['distance_arcsec'],'arcsec')
grids={(int(r['day']),r['panel']):float(r['c24']) for r in rows('grids') if r['row']=='24'}
assert len(grids)==15
for r in rows('stack_tests'):
    if r['filter']!='difference':
        continue
    day=int(r['date_utc'][-2:])
    panel={'A1P008':'Full','A1N002':'Inverted','R1':'S/2023 U 1'}[r['tag']]
    assert abs(grids[day,panel]-float(r['z']))<.001
    if panel=='Full':
        for k in ('Early','Late'):
            assert abs(grids[day,k]-float(r[k.lower()]))<.001
        print(day, 'full, early, late, even, odd, drop3',*[round(float(r[k]),3) for k in ('z','early','late','even','odd','drop3')])
centroids=rows('halves')
for f in rows('findorb'):
    key=f['trial']
    ct=[q for q in centroids if q['role']in ('candidate','north' if key.startswith('n_') else 'original')]
    model=[q for q in rows('residuals')if q['trial']==key]
    fo=[q for q in rows('propagated')if q['trial']==key]
    assert len(ct)==len(model)==len(fo)==6
    ref=rms([math.hypot(float(q['east']),float(q['north']))for q in model])
    replay=rms([sep(a,b)for a,b in zip(ct,fo)])
    assert abs(ref-float(f['reference_rms']))<1.e-6
    assert abs(replay-float(f['fo_rms']))<.001
    print(key, 'radial RMS and Find_Orb replay in arcsec', round(ref,4),round(replay,4))
