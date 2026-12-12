"""Reproduce TIC 321916531 fractional eclipse depths with NumPy and pandas."""
from pathlib import Path
import numpy as np,pandas as pd
b=Path(__file__).resolve().parent
rng=np.random.default_rng(32931)
P=1.9017693969745546
E=2459501.194311181
def delta(t,k):return (t-E-k*P+P/2)%P-P/2
def estimate(data,ir,col):
 u=data.copy()
 u['group']=u.visit if ir else u.yr
 u['id']=u.visit if ir else np.floor(u.mjd)
 ref=np.minimum(abs(delta(u.bjd,0)),abs(delta(u.bjd,.5)))>.1
 if ir:ref&=np.minimum(abs(delta(u.bjd,.25)),abs(delta(u.bjd,.75)))>.1
 means=u[ref].groupby('group')[col].agg(['median','count'])
 u['loss']=1-10**(-.4*(u[col]-u.group.map(means[means['count']>=4]['median'])))
 phases={k:u[abs(delta(u.bjd,k))<.04].groupby('id').loss.mean() for k in [0,.5,.25,.75]}
 tab=pd.DataFrame(phases)
 print('counts',tab.count().values,'P S control control',tab.mean().values)
 x=tab[[0,.5]].dropna(how='all').to_numpy()
 n=len(x)
 weights=rng.multinomial(n,np.full(n,1/n),size=20000)
 with np.errstate(invalid='ignore',divide='ignore'):
  depths=(weights@np.nan_to_num(x))/(weights@np.isfinite(x).astype(float))
  ratios=depths[:,1]/depths[:,0]
 ratio=tab[.5].mean()/tab[0].mean()
 print('ratio, 95% group resampling interval',ratio,np.nanpercentile(ratios,[2.5,97.5]))
 return ratio,ratios
w=pd.read_csv(b/'w1.csv')
z=pd.read_csv(b/'ztf.csv')
print('NEOWISE W1')
a,r=estimate(w,True,'raw')
assert .9189<a<.9191
for band,target in [('zr',.40385),('zg',.40095)]:
 print('ZTF',band)
 c,s=estimate(z[z.filtercode==band],False,'mag')
 assert abs(c-target)<.0002
 print('W1 minus',band,a-c,np.nanpercentile(r-s,[2.5,97.5]))
print('W1 with comparison-star adjustment')
estimate(w,True,'adjusted')
