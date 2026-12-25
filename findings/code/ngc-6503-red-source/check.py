"""NGC 6503. Offline repeat of fits on calibrated HST pixels and the comparison tables.
Run with Python 3, NumPy and SciPy. Read methods.md for the scope of this check.
"""
import csv
import json
import hashlib
from itertools import combinations
from pathlib import Path
from datetime import date
import numpy as np
from scipy.ndimage import map_coordinates
ROOT=Path(__file__).resolve().parent
def rows(name):
    with (ROOT/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def js(name):
    return json.loads((ROOT/(name+'.json')).read_text())
def array(name):
    return {key:np.array(value) for key,value in js(name).items()}
def col(tab,key):
    return np.array([float(row[key]) for row in tab])
def same(x,y,tol=2.e-7):
    np.testing.assert_allclose(x,y,atol=tol,rtol=0)
def close(group,key):
    return [row for row in group if row['frame']==key]
def magflux(delta):
    return 10**(-.4*delta)
meta=js('calibration')
years=['03','12','13']
a={}
for name in ['visit'+k for k in years]+['pair03_12','pair03_13','pair12_13','chip13a','chip13b','chip13c']:
    a.update(array(name))
# 6x sampled empirical profile, a constant sky and two sky gradients.
Y,X=np.mgrid[-6:7,-6:7]
def fit(signal,psf,phase,scale,valid=1,detector=False):
    x=X-phase[0]
    y=Y-phase[1]
    p=map_coordinates(psf,[(y+6)*6,(x+6)*6],order=3)
    weight=valid*np.clip((3.5-scale*np.hypot(x,y))/(1. if detector else .95),0,1)
    b=np.stack([p,np.ones_like(x),x,y],axis=2).reshape(-1,4)
    adj=b.T*weight.ravel()
    coef=np.linalg.solve(adj@b+np.eye(4)*(1e-10 if detector else 0),adj@signal.ravel())
    return coef[0],weight>0
def visits():
    records=rows('profile')
    base=close(records,'03')
    bright=col(base,'scale')==1
    xy=np.array([[0.,0.],[-1.14,7.12]])
    assert bright.sum()==161
    for k in years:
        tab=close(records,k)
        assert [r['id'] for r in tab]==[r['id'] for r in base]
        m=meta[k]
        reg=a[k+'_reg']
        loc=np.array([m['x'],m['y']])+reg[0]+xy@reg[1:]
        f=[]
        for j,phase in enumerate(loc-np.rint(loc)):
            raw=a[k+'_stamps'][j]*magflux(m['zp_AB']-23.90)
            f.append(fit(raw,a[k+'_psf'],phase,m['pix']/.05)[0])
        same(f,col(tab,'fixed3')[:2])
        rel=col(tab,'fixed3')/col(base,'fixed3')
        rel/=np.median(rel[bright])
        same(rel[:2],col(tab,'fixed3_rel')[:2])
        print(m['DATE-OBS'],'fixed fractions, target and neighbor',rel[:2].round(5))
    print('Days between last visits:',(date.fromisoformat(meta['13']['DATE-OBS'])-date.fromisoformat(meta['12']['DATE-OBS'])).days)
    for k in ['03_12','03_13','12_13']:
        b=np.column_stack([a[k+'_psf'][6:-6,6:-6].ravel(),np.ones(X.size),X.ravel(),Y.ravel()])
        adj=b.T*np.clip(5.-np.hypot(X,Y),0.,1.).ravel()
        projection=np.linalg.solve(adj@b,adj)[0]
        e,l,d=[projection@a[k+'_'+tag].ravel() for tag in ('early','late','diff')]
        same(e-l,d)
        ref=next(r for r in rows('paired') if r['pair']==k and r['id']=='-1')
        same([e,l,d,l/e],[float(ref[x]) for x in ('first','second','delta','ratio')])
        print(k,'matched fraction',round(l/e,5))
    for day in ('2012-04-22','2013-08-21'):
        tab=[r for r in rows('variants') if r['date']==day]
        ratios=col(tab,'later')/col(tab,'first')
        same(ratios,col(tab,'frac'))
        print(day,len(tab),'fit variants, sensitivity range',ratios.min().round(4),ratios.max().round(4))
def detector():
    support=[]
    controls={}
    cent=[]
    for k in ['13a','13b','13c']:
        m=meta[k]
        key='n'+k
        center=np.array(m['center'])
        cent.append(center)
        xy=np.rint(center).astype(int)
        z=a[key+'_field'][15:28,15:28]*magflux(m['zp_AB']-23.90)/m['EXPTIME']
        weight=a[key+'_dq'][15:28,15:28]==0
        flux,used=fit(z,a[key+'_psf'],center-xy,m['scale'],weight,True)
        support.append(set(zip((X+xy[0])[used],(Y+xy[1])[used])))
        obs=close(rows('chip_fits'),k)
        same(flux,float(obs[0]['forced']))
        ratios=col(obs,'forced')/col(obs,'ref')
        ratio=ratios[0]/np.median(ratios[col(obs,'scale')==1])
        same(ratio,float(obs[0]['ratio']))
        grid=close(rows('grid'),k)
        signals=col(grid,'flux')
        limit=max(np.percentile(signals,99),np.median(signals)+3*1.4826022*np.median(abs(signals-np.median(signals))))
        good=(signals>limit)&(col(grid,'mas')<=30.)
        assert flux>limit and m['offset_mas']<=30.
        controls[k]={r['id']:passed for r,passed in zip(grid,good)}
        print(m['ROOTNAME'],'active pixels',int(used.sum()),'fraction',round(ratio,5),'flux and threshold in microJy',round(flux,4),round(limit,4))
    assert not any(x&y for x,y in combinations(support,2))
    print('Detector shifts in pixels:',[round(float(np.linalg.norm(x-y)),2) for x,y in combinations(cent,2)])
    common=set.intersection(*(set(q) for q in controls.values()))
    n=sum(all(q[i] for q in controls.values()) for i in common)
    print('Controls passing on all three exposures:',n,'/',len(common))
    assert (n,len(common))==(2,583)
    # Post-selection diagnostic. Break the sky coincidences, retaining each exposure's hits.
    ids=sorted(common,key=int)
    u,v,w=[np.array([g[i] for i in ids]) for g in controls.values()]
    mismatches=sum(int((u & np.roll(v,r) & np.roll(w,2*r)).sum()) for r in range(1,len(ids)))
    print('Individual control hits:',*[int(t.sum()) for t in (u,v,w)])
    print('Cyclically mismatched triples passing:',mismatches,'/',len(ids)*(len(ids)-1))
    print('Maximum centroid offset, mas:',max(meta[k]['offset_mas'] for k in ('13a','13b','13c')))
def context():
    sample=rows('screen')
    total=sum(int(r['n']) for r in rows('coverage'))
    flags=sum(int(r['declines']) for r in rows('coverage'))
    assert (flags,total,len(sample))==(37,20750,1)
    print('Selected flags and eligible records:',flags,total)
    s=next(r for r in sample if r['name']=='G051_0_17217')
    print('Original position',s['ra'],s['dec'],'screen fractions',s['prev_ratio'],s['ratio'])
    colors=rows('color')
    c=col(colors,'V12')/col(colors,'I12')
    print('F606W/F814W',round(c[0],5),'controls this red or redder',int(np.sum(c[1:]<=c[0])),'/',len(c)-1)
    assert colors[0]['id']=='-1' and len(c)==210
    for key in ['hsc3','hsc4']:
        assert hashlib.sha256((ROOT/(key+'.csv')).read_bytes()).hexdigest()==js(key)['sha256']
    cat=sorted([r for r in rows('hsc4') if r['matchid']=='80305817' and r['filter']=='F814W'],key=lambda r:float(r['startmjd']))
    selected=rows('catalog')
    assert len(cat)==len(selected)==3
    for r,t in zip(cat,selected):
        for key,value in t.items():
            assert r[key]==value,(key,value,r[key])
    from datetime import datetime,timedelta
    for k,r in zip(years,cat):
        instant=datetime(1858,11,17)+timedelta(days=float(r['startmjd']))
        assert instant.date().isoformat()==meta[k]['DATE-OBS']
        print('F814W catalog start MJD, UTC date:',r['startmjd'],instant.date())
    print('Profile scale stars:',int(sum(int(r['scale']) for r in rows('profile') if r['frame']=='03')))
    print('Neighbor separation in arcsec:',round(.05*np.hypot(-1.14,7.12),4))
    print('HSC v4 flags',[r['flags'] for r in cat])
    for key in ['magaper2','magauto']:
        mags=col(cat,key)
        print(key,'nominal ratios',magflux(mags-mags[0]).round(4))

def ring_check(arr):
    # Independent analytic integral of a disk over square detector pixels.
    tests=rows('rings')
    table=[]
    for k in ('03','12','13'):
        m=meta[k];reg=arr[k+'_reg']
        p=np.array([m['x'],m['y']])+reg[0];phase=p-np.rint(p)
        yy,xx=np.mgrid[-30:31,-30:31]
        x=xx-phase[0];y=yy-phase[1];d=np.hypot(x,y)
        raw=arr[k+'_field'].astype(float)*10**(.4*(23.90-m['zp_AB']))
        fx,fy,amplitude=arr[k+'_neighbor']
        neighbor=amplitude*map_coordinates(arr[k+'_psf'],[(6+yy-fy)*6,(6+xx-fx)*6],order=3,mode='constant')
        def circle(radius):
            q=radius*.05/m['pix']
            def cumulative(a,b):
                u=np.minimum(q,np.abs(a));v=np.minimum(q,np.abs(b))
                # Flat strip until the crossing, circular segment thereafter.
                cross=np.minimum(u,np.sqrt(np.maximum(0.,q*q-v*v)))
                def primitive(z):
                    return .5*(z*np.sqrt(np.maximum(0.,q*q-z*z))+q*q*np.arcsin(z/q))
                return np.sign(a)*np.sign(b)*(cross*v+primitive(u)-primitive(cross))
            area=cumulative(x+.5,y+.5)-cumulative(x-.5,y+.5)-cumulative(x+.5,y-.5)+cumulative(x-.5,y-.5)
            return np.clip(area,0.,1.)
        aperture=circle(3.8)
        check=[]
        for row in tests:
            if row['frame']!=k or float(row['radius'])!=3.8:continue
            ann=circle(float(row['outer']))-circle(float(row['inner']))
            net=aperture-ann*aperture.sum()/ann.sum()
            calc=[np.sum(net*raw),np.sum(aperture*(raw-np.median(raw[ann>.5]))),np.sum(net*(raw-neighbor))]
            ref=[float(row[name]) for name in ['net','use_median','remove_north']]
            assert np.allclose(calc,ref,atol=.0001,rtol=0.),(k,calc,ref)
            check.append(calc)
        assert len(check)==6
        table.append(check)
        if k=='13': print('2013 six ring tests [mean sky, median sky, remove neighbor] in microJy',np.round(check,5),sep='\n')
    print('Sky-ring experiment replayed from pixels, all 54 values within 0.0001 µJy')

if __name__=='__main__':
    context()
    visits()
    detector()
    ring_check(a)
