"""Count selected sites and recheck released classifications using Python 3.

These are classifications from Hubble images of a preselected set of infrared
candidates. The aggregated table supports counting and consistency checks.
Reapplying the exposure cuts would require the original image measurements.
"""
from csv import DictReader
from datetime import date
from math import isfinite
from pathlib import Path

with Path(__file__).with_name('survey-sites.csv').open(newline='', encoding='utf8') as f:
    sites = list(DictReader(f))

if len(set(r['site'] for r in sites)) != len(sites):
    raise ValueError('Duplicate site')

for row in sites:
    earliest, latest = [date.fromisoformat(row[k + '_reference_UTC']) for k in ('bright', 'faint')]
    ra, dec = float(row['RA_deg']), float(row['Dec_deg'])
    high, low, deep, usable = (int(row[k + '_visits']) for k in ('high', 'low', 'deep_low', 'usable'))
    flags = row['repeat_faint_screen'], row['strict_timing']
    valid = (earliest < latest and 0 <= ra < 360 and -90 <= dec <= 90
             and 0 <= deep <= low <= usable and 0 <= high <= usable
             and all(f in ('0', '1') for f in flags)
             and all(isfinite(float(row[k + '_reference_uJy'])) for k in ('bright', 'faint'))
             and (flags[1] == '0' or (min(high, deep) >= 2 and flags[0] == '1')))
    if not valid:
        raise ValueError('Inconsistent measurements at site ' + row['site'])

strict = [r for r in sites if r['strict_timing'] == '1']
n_faint = sum(int(r['repeat_faint_screen']) for r in sites)
print('Selected positions', len(sites))
print('Repeat faint-image passes', n_faint)
print('Strict timing passes', len(strict))
print('HSC identifiers passing strict timing', ', '.join(r['HSC'] for r in strict))
if (len(sites), n_faint, len(strict)) != (219, 215, 8):
    raise ValueError('Counts differ from the published selection')

# Independent 10–60 day comparison. Retain field/dates with both states.
from collections import defaultdict
from statistics import mean
with Path(__file__).with_name('infrared-ranks.csv').open(newline='', encoding='utf8') as f:
    cohort = list(DictReader(f))
blocks = defaultdict(lambda: ([], []))
for r in cohort:
    if r['high'] not in ('True', 'False') or not (10 < abs(float(r['gap'])) <= 60):
        raise ValueError(r)
    blocks[r['field'], r['mjd']][int(r['high']=='True')].append(float(r['meanR']))
gaps = []
for low, high in blocks.values():
    if high and low:
        n = len(low) + len(high)
        weight = len(low) * len(high) / n
        gaps.append((n, weight, mean(high)-mean(low)))
count = sum(n for n, w, g in gaps)
delta = sum(w*g for n, w, g in gaps) / sum(w for n, w, g in gaps)
npositive = sum(g>0 for n, w, g in gaps)
print('Infrared rank comparison', count, 'sites,', npositive, 'of', len(gaps),
      'field-days positive, weighted gap', round(delta, 4))
if (len(cohort), count, npositive, len(gaps), round(delta,3)) != (1344,1297,21,28,0.133):
    raise ValueError('Unexpected rank comparison')

def check_returns():
    import csv, math
    from pathlib import Path
    def rows(stem):
        with Path(__file__).with_name(stem+'.csv').open(encoding='utf-8',newline='') as f:
            return list(csv.DictReader(f))
    def one(stem, **query):
        hit=[r for r in rows(stem) if all(r[k]==str(v) for k,v in query.items())]
        assert len(hit)==1, (stem,query,len(hit))
        return hit[0]
    allsites=rows('m74-screen')
    use=[x for x in allsites if int(x['n'])>=2]
    assert len(allsites)==3824 and len(use)==3490
    for flag,n,count in [('riser',80,16),('mirror',202,35),('quiet',1763,45)]:
        q=[x for x in use if x[flag]=='1']
        assert len(q)==n and sum(int(x['large']) for x in q)==count
        print('M74',flag,count,n)
    order=sorted((x for x in allsites if x['riser']=='1'),key=lambda x:-float(x['bump']))
    assert len(order)==88 and order[4]['id']=='113674'
    for x in order[:6]:
        assert x['chosen']=='1' and float(one('m74-bands',id=x['id'])['held'])>math.log(1.2)
    c=rows('color-groups')
    assert sum(int(x['size_rise'])for x in c)==49 and sum(int(x['sum_rise'])for x in c)==7
    assert abs(sum(float(x['size_rise'])*int(x['sum_quiet'])/int(x['size_quiet']) for x in c)-7.23333)<.001
    u=[float(r['dist'])for r in rows('optical-centers')if r['image'].endswith('-2019')]
    assert len(u)==18 and max(u)<.016
    r=one('infrared-centers',mode='ap',cut=.16,band='F200W',day='2023-01-22')
    assert .708<float(r['after'])/float(r['before'])<.710 and float(r['toBlue'])>.16
    assert math.hypot(float(r['E']),float(r['N']))<.003
    print('M74 18966',round(100*(1-float(r['R'])),1),'percent lost at 2 microns')
    choice=rows('choice')
    assert len(choice)==29 and sum(x['quiet']=='True'for x in choice)==8
    assert [x['peak']for x in choice if x['mirror']=='True'or x['riser']=='True']==['16956']
    assert [x['peak']for x in choice if x['eligible']=='True']==['17737']
    assert one('choice',peak=16956)['visits']==one('choice',peak=17737)['visits']
    for fit in ['shift','lin']:
        for peak in ['16956','17737']:
            q=[x for x in rows('red-light') if x['peak']==peak and x['fit']==fit and float(x['sig'])<.025]
            assert len(q)==19
            v=lambda x:float(x['ap'])
            hi,lo=max(q,key=v),min(q,key=v)
            swing=v(hi)>=.25 and v(lo)<=.5*v(hi) and float(hi['dist'])<.035 and float(lo['core'])<=.5*float(hi['core']) and float(hi['core'])>.37*v(hi)
            assert swing==(peak=='16956')
            if swing:assert v(hi)>2*min(v(x) for x in q if x!=lo)
    for b in ['f125w','f160w']:
        for site in ['16956','17737']:
            q=[float(one('infrared-light',band=b,site=site,mode='ap',date=d)['flux'])for d in ['2014-03-14','2014-08-03']]
            print('NGC 4258',b,site,*[round(v,3)for v in q])
            assert (q[0]/q[1]>2.9)==(site=='16956')
    a,b=[float(one('infrared-model',k=16956,fac=1,visit='icaq'+t,band='f160w')['flux'])for t in ['07','12']]
    assert 1.77<a<1.79 and .97<b<.99
    a,b=[float(one('m33-webb',site=i,band='F090W',ap='f10')['ratio'])for i in [26,206]]
    assert 11<1/a<13 and b>2
    f=rows('forecast')
    assert len(f)==1060 and len({x['id']for x in f})==221
    assert all(x['day'].startswith('2027-') and abs(float(x['robust']))==1 for x in f)
    s=one('scores',tag='main',metric='frac',predictor='pred',test='year')
    assert (int(s['correct']),int(s['n'])-int(s['up']))==(167,183)
    print('NGC 300',len(f),'dated directions for 221 sites')
check_returns()
