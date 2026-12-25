"""Run with Python 3, no network or packages. Use --fit for optional NumPy refits."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

def rows(label):
    with Path(__file__).with_name('recovery-' + label + '.csv').open(newline='') as f:
        return list(csv.DictReader(f))

def num(row, field):
    return float(row[field] or 'nan')

def by_site(data):
    result = defaultdict(list)
    for r in data:
        result[r['site']].append(r)
    return result

catalog = rows('census')
sites = {x['site']: x for x in catalog}
visits = rows('visits')
v = by_site(visits)
assert len(catalog) == len(sites) == len(set(x['HSC'] for x in catalog)) == 219
assert v.keys() == sites.keys()
assert len(visits) == len(set((x['site'], x['o']) for x in visits)) == 1058
returns, eligible, full, repeat, second_test = (set() for i in range(5))
lags = Counter()
dates = set()
for s, seq in v.items():
    x = sites[s]
    seq.sort(key=lambda r: num(r,'mjd'))
    b, = (r for r in seq if r['role']=='b')
    f, = (r for r in seq if r['role']=='f')
    assert b['date']==x['reference'] and f['date']==x['selected_faint']
    good = []
    for r in seq:
        if not (num(b,'ok')>=2 and all(num(b,k)>0 for k in 'pag') and num(r,'ok')>=2
                and num(r,'cc')>=.4 and num(r,'nstar')>=5 and num(r,'spread')<=.25):
            continue
        a = [num(r,k)/num(b,k) for k in 'pag']
        r.update(t=num(r,'mjd'), low=all(z<.5 for z in a) and num(r,'nb')<2,
                 high=all(z>.5 for z in a), full=all(z>1 for z in a))
        if r['t']>num(b,'mjd'):
            good.append(r)
    if not (num(f,'ok')>=2 and num(f,'nb')<2 and num(f,'nw')>=2 and num(f,'ns')==0):
        assert x['outcome']=='inconclusive', s
        continue
    low = next(r for r in good if r['low'])
    assert low['date']==x['first_low'], (s,x['first_low'],low)
    for days in (365,180,120):
        late = [r for r in good if r['t']>=low['t']+days]
        lags[days,'seen'] += bool(late)
        lags[days,'back'] += any(r['high'] for r in late)
        lags[days,'first'] += bool(late and late[0]['high'])
    assert len(late)==num(x,'later')
    if not late:
        assert x['outcome']=='no eligible later visit'
        continue
    eligible.add(s)
    assert late[0]['date']==x['first_eligible']
    back = next((r for r in late if r['high']),None)
    if not back:
        assert x['outcome']=='no return above half observed'
        continue
    dates.update(r['date'] for r in late if r['high']); returns.add(s)
    assert x['outcome']=='return' and back['date']==x['first_return']
    later = [r for r in late if r['t']>=back['t']+120]
    if later:
        second_test.add(s)
    for when,flag,key,group in [(late,'full','full_date',full),(later,'low','faint_again',repeat)]:
        day = next((r['date'] for r in when if r[flag]),'')
        assert x[key]==day
        if day:
            group.add(s)
assert [len(z) for z in (eligible,returns,full,second_test,repeat)]==[110,35,15,8,8]
assert len({sites[s]['first_return'] for s in returns})==15 and len(dates)==17
assert lags[120,'first']==33
for days,seen,n in [(120,110,35),(180,95,23),(365,76,18)]:
    assert (lags[days,'seen'],lags[days,'back'])==(seen,n)
    print('Minimum lag',days,'days, returned',n,'of',seen)
print(Counter(x['outcome'] for x in catalog))
print('Above full',len(full),'faded again',len(repeat),'of',len(second_test),'retested')
m = {s for s,x in sites.items() if x['field']=='NGC0224'}
g = {s for s in m if num(sites[s],'sep_arcsec')<=.1}
assert [len(z) for z in (m,m&eligible,m&returns,g,g&returns,g&(eligible-returns))]==[110,59,26,65,15,22]
print('M31 returns',len(m&returns),'outside M31',len(returns-m),'Goldman matches',len(g))
scores = {(r['sample'],r['site'],int(r['idx'])):r for r in rows('tests')}
assert len(scores)==(26+110)*13
for name,group,expected in [('dense',m&returns,(6,3,3,3)),('wide',m-returns,(14,49,12,39)),('wide',m&returns,(1,20,1,21))]:
    hits = Counter()
    for s in group:
        for i in range(13):
            r = scores[name,s,i]
            for key in ('masked_vs_mean','wider_vs_mean'):
                if num(r,key)>.25 and num(r,'free_vs_year')>.25:
                    hits[key,bool(i)] += 1
                    if name=='dense' and not i:
                        assert num(r,'hst_contrast')>0
    result = tuple(hits[k,j] for k in ('masked_vs_mean','wider_vs_mean') for j in (False,True))
    print(name, len(group),'sites, center/control pass counts, standard then wider mask',result)
    assert result==expected
if '--fit' in sys.argv:
    import numpy as np
    from datetime import date
    from math import cos, tau, atan2
    def basis(t,periods):
        angle = tau * (t[None,:] - 56108.8663) / np.asarray(periods)[:,None]
        return np.stack([np.ones_like(angle),np.cos(angle),np.sin(angle)],axis=-1)

    def losses(t,y,periods,groups,guards):
        a = basis(t,periods)
        null = basis(t,[365.25])[0]
        err = np.zeros((2+len(guards),y.shape[1]))
        for block in np.unique(groups):
            test = groups==block
            train = ~test
            yr = null[test] @ np.linalg.lstsq(null[train],y[train],rcond=None)[0]
            err[0] += np.sum((y[train].mean(axis=0)-y[test])**2,axis=0)
            err[1] += np.sum((yr-y[test])**2,axis=0)
            coef = np.linalg.pinv(a[:,train]) @ y[train]
            loss = np.sum((a[:,train] @ coef - y[train])**2,axis=1)
            pred = a[:,test] @ coef
            for j,keep in enumerate(guards):
                choice = np.argmin(np.where(keep[:,None],loss,np.inf),axis=0)
                best = pred[choice,:,np.arange(y.shape[1])].T
                err[j+2] += np.sum((best-y[test])**2,axis=0)
        return err

    for name in ['dense','wide']:
        months = by_site(rows(name))
        for s,points in months.items():
            t = np.array([num(r,'mjd') for r in points])
            y = np.array([[num(r,k) for k in ['flux']+['c'+str(i) for i in range(12)]] for r in points])
            p = np.arange(90.,801.)
            dist = np.min(abs(1/p[:,None]-np.arange(1,5)/365.25),axis=1)*np.ptp(t)
            f,a,u,h,w = losses(t,y,p,np.floor((t-58230)/365.25),[dist>=0,dist>1,dist>1.3])
            for i in range(13):
                r = scores[name,s,i]
                expected = [num(r,k) for k in ('free_vs_year','masked_vs_mean','wider_vs_mean')]
                assert np.allclose([1-u[i]/a[i],1-h[i]/f[i],1-w[i]/f[i]],expected,atol=2e-5), (name,s,i)
            p2 = np.arange(90.,800.1,.5)
            x = basis(t,p2)
            coef = np.linalg.pinv(x) @ y[:,0]
            k = np.argmin(np.sum(((x @ coef[:,:,None])[:,:,0]-y[:,0])**2,axis=1))
            assert p2[k]==num(scores[name,s,0],'days')
            if name=='dense':
                phi = atan2(coef[k,2],coef[k,1])
                def phase(key):
                    day = (date.fromisoformat(sites[s][key])-date(1858,11,17)).days
                    return cos(tau*(day-56108.8663)/p2[k]-phi)
                diff = phase('first_return')-phase('first_low')
                assert abs(diff-num(scores[name,s,0],'hst_contrast'))<.0001
            else:
                for r in rows('periods'):
                    if r['site']!=s:
                        continue
                    season = np.array([(int(z['month'])-4)//100 for z in points])
                    f,a,j = losses(t,y,[num(r,'period')],season,[np.array([True])])
                    assert abs(1-j[0]/f[0]-num(r,'cvflat'))<.00001
                    assert abs(1-j[0]/a[0]-num(r,'cvyear'))<.00001
        print(name,'monthly refits OK')
