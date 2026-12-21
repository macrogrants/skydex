"""Reproduce the table checks for P9518. Python 3.9+, no dependencies.

Night 0 = 16 October 2007, 1 = 17 October, 2,3,4 = 1,2,29 September 2008.
Grid columns go west and rows north, 0.2 arcsec per cell. Blanks are masked.
The contrast tables refer to the search centers. The grid values are rounded.
The reported angular fits use the original or remeasured centers as labeled.
This script checks saved results. It does not re-extract pixels or fit orbits.
"""
import math
import csv
from pathlib import Path

def rows(name):
    with Path(__file__).with_name(name+'.csv').open(encoding='utf8',newline='') as h:
        return list(csv.DictReader(h))

def rms(v):
    return math.sqrt(sum(x*x for x in v)/len(v))

def sep(a,b):
    x,y,z,t=map(math.radians,map(float,[a['ra_deg'],a['dec_deg'],b['field_ra_deg'],b['field_dec_deg']]))
    return 3600*math.degrees(math.acos(math.cos(x-z)*math.cos(y)*math.cos(t)+math.sin(y)*math.sin(t)))

obs=rows('positions')
for i,r in enumerate(rows('crossmatch')):
    assert abs(sep(obs[i],r)-float(r['field_arcsec']))<.001
    moons=[float(m['distance']) for m in rows('satellites') if int(m['obs'])==i]
    assert len(moons)==29 and min(moons)==float(r['satellite_arcsec'])
    print(r['date_utc'],'closest satellite',r['closest_satellite'],round(min(moons),2),'arcsec')
print('Closest SkyBoT entry in arcsec',min(float(r['field_arcsec'])for r in rows('crossmatch')))
idx=lambda r:(r['n'],r['path'],r['part'])
centers={idx(r):float(r['c20']) for r in rows('grids') if r['row']=='20'}
assert len(centers)==25
for r in rows('contrasts'):
    assert abs(centers[idx(r)]-float(r['score']))<.005
assert all(centers[str(d),'P9518',part]>0 for part in ['early','late']for d in range(5))
print('October full-night threshold met on both nights',min(centers[str(i),'P9518','full'] for i in [0,1])>=3.)
screen=rows('selection')
for r in screen:
    assert float(r['weakest'])==min(float(r[k]) for k in ('sep01','sep02','sep29'))
p=next(r for r in screen if r['marker']=='P9518')
for sign in ('1','-1'):
    v=[r for r in screen if r['sign']==sign]
    print('September sign',sign,'selected',len(v),'strict passes',sum(int(r['clean'])for r in v),
          'exceeding P9518 on weakest night',sum(float(r['weakest'])>float(p['weakest'])for r in v))
for r in rows('orbits'):
    a=rms([float(r['err'+str(i)]) for i in range(5)])
    assert abs(a-float(r['rms']))<.00001
    print(r['variant'],r['mode'],'radial RMS',round(a,3),'arcsec')
for r in rows('omissions'):
    assert abs(math.hypot(float(r['east']),float(r['north']))-float(r['error']))<.00001
for r in rows('balance'):
    assert int(r['favor_bound'])==(int(r['trials'])if r['oct']=='both' else 0)
