"""Cross-check the unused exposures by centering within band and fitting the map."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import minimize

def keyset(keys):
    return {Path(k).name.split('_wfi')[0] for k in keys}
z=pd.read_csv('receipt.csv')
assert z.key.is_unique and z.status.eq('ok').all() and len(z)==288
for ep,src,site,rate,phase in [('A',12491,'west',6.5725,.5906128468694757),('B',11637,'center',7.1815,.40138255502677217)]:
    init=pd.read_csv('../'+str(src)+'/light.csv').query("epoch=='D'")
    keys=z.query('epoch==@ep').set_index('i')
    assert not (keyset(init.key)&keyset(keys.key)) and len(keyset(keys.key))==144
    expected=2*np.pi*(rate*(keys.mjd-61361.67598699074)-phase)
    f=pd.read_csv(ep+'_fit.csv').query('location==@site')
    c=pd.read_csv(ep+'_controls.csv').query('location==@site and n>=48')
    points=pd.read_csv(ep+'_curves.csv').query('location==@site and primary')
    for (mask,method),series in points.groupby(['mask','method']):
        np.testing.assert_allclose(series.angle,expected.loc[series.i],atol=1.e-7,rtol=0)
        sig=series.dropna(subset=['corrected']).copy()
        sig['co']=np.cos(sig.angle)
        sig['si']=np.sin(sig.angle)
        data=sig[['co','si','corrected']]
        centered=data-data.groupby(sig.band).transform('mean')
        x,s,y=centered.values.T
        assert sig.band.nunique()==8 and (sig.groupby('band').size()>=3).all()
        coef=x@y/(x@x)
        err=np.sqrt(np.sum((y-x*coef)**2)/(len(x)-9)/(x@x))
        delta=np.arctan2(*np.linalg.lstsq(np.c_[x,s],y,rcond=None)[0][::-1])/(2*np.pi)
        a=f[(f['mask']==mask)&(f.method==method)]
        r=a[a.what=='primary'].iloc[0]
        np.testing.assert_allclose([coef,err,delta],[r.signed,r.se,r.phase],rtol=1.e-6,atol=1.e-8)
        controls=c[(c['mask']==mask)&(c.method==method)].score.dropna()
        assert len(y)==r.n>=48 and abs(delta)<.12 and coef/err>=5 and len(controls)>=30 and controls.max()<coef/err
        for band in sig.band.unique():
            for ix in [sig.band.eq(band),sig.band.ne(band)]: assert x[ix]@y[ix]>0
        assert (a[a.what.isin(['pixel','position'])].signed>0).all()
        assert len(a[a.what.str.startswith('omit_')])==8 and a.signed.min()>0
        sig['sequence']=series.groupby('band').cumcount()
        signs=pd.Series(x*y,index=sig.index).groupby(sig.sequence).sum()
        assert (signs>0).all() and 2**len(signs)==r.nflip and r["ge"]==1
        print(ep,site,mask,method,len(y),len(controls),coef,err,delta,int(r.nflip))
loc=pd.read_csv('locations.csv')
assert len(loc)==18 and loc.to_west.max()<.65*.105 and loc.to_original.min()>.105
for mask in [0,4100]:
    z=pd.read_csv(f'map{mask}.csv').dropna()
    x,y,v=z.values.T
    def loss(a):
        u,w,h=a
        g=np.exp(-((x-u)**2+(y-w)**2)/(2*h**2))
        g-=g.mean()
        return np.sum((v-v.mean()-g*(g@v)/(g@g))**2)
    res=minimize(loss,[-.17,0,.12],method='Nelder-Mead',options={'xatol':1.e-10,'fatol':1.e-12})
    r=loc[(loc['mask']==mask)&(loc.omit=='none')].iloc[0]
    assert res.success
    np.testing.assert_allclose(res.x[:2],[r.east,r.north],atol=1.e-4)
    print('Independent centroid',mask,res.x)
joint=pd.read_csv('joint.csv')
assert len(joint)==6 and (joint.west>joint[['original','eastern','farther']].abs().max(axis=1)).all()
print('West passes as a separate position. The original prediction failed.')
