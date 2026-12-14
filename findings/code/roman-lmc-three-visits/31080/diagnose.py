import sys
import pandas as pd,numpy as np
from pathlib import Path
from alternate import estimate
base=Path(".")
def sensitivity(t,y,x,g,rate,phase):
 a=np.pi*(rate*t-phase)
 m=np.column_stack([x,*[f(h*a) for h in [2,4,6] for f in [np.cos,np.sin]]])
 w=-np.sin(a)
 def project(i):
  X=m[i];z=w[i];u=y[i]
  v=z-X@np.linalg.lstsq(X,z,rcond=None)[0]
  r=u-X@np.linalg.lstsq(X,u,rcond=None)[0]
  assert v@v>1.e-9
  coef=(r@v)/(v@v)
  return coef,np.sqrt(np.mean((r-v*coef)**2)),np.mean(v**2)
 b,scatter,power=project(slice(None))
 checks=np.array([project(g!=k)[0] for k in np.unique(g)])
 return dict(fixed=b,fixed_min=checks.min(),fixed_max=checks.max(),scatter=scatter,power=power)
def inputs(idx,ep,col,im):
 if im:
  b=pd.read_csv(base/'pixels.csv').query("epoch==@ep").copy()
  y=b[col+'_uncut'].values
  limit=5*max(.003,1.4826*np.nanmedian(np.abs(y)))
  b['signal']=np.clip(y,-limit,limit)
  b=b.dropna(subset=['t','signal','x','y'])
  t=b.t.to_numpy()
  x=np.column_stack([np.ones(len(t)),t-t.mean(),*[fun(h*2*np.pi*v) for v in (b.x,b.y) for h in (1,2) for fun in (np.sin,np.cos)]])
  return t,b.signal.values,x,b.i.values
 b=pd.read_csv(base/'light.csv').query("epoch==@ep").dropna(subset=[col])
 t=b.t.to_numpy()
 x=np.column_stack([pd.get_dummies(b.filt,dtype=float).to_numpy(),t-t.mean()])
 return t,b[col].to_numpy(),x,b.i.to_numpy()
def generate(idx,im):
 alts=pd.read_csv(base/'rates.csv').rename(columns={'rate':'frequency','peak':'ph_A'})
 s=alts.iloc[1]
 assert s.frequency==6.473
 records=[];other=[]
 for ep in ('AB' if im else 'DAB'):
  for col in (['smooth','circle'] if im else ['flux','aper']):
   t,y,x,i=inputs(idx,ep,col,im)
   for size in (12,24):
    g=i//size
    res=estimate(t,y,x,g,s.frequency,s.ph_A)
    assert res['n']==len(t)
    meta=dict(id=idx,ep=ep,col=col,size=size,ncycle=np.ptp(t)*s.frequency/2)
    records.append(dict(**meta,**res,**sensitivity(t,y,x,g,s.frequency,s.ph_A)))
    for a in alts.itertuples():
     other.append(dict(**meta,rate=a.frequency,peak=a.ph_A,**sensitivity(t,y,x,g,a.frequency,a.ph_A)))
 return records,other
if __name__=='__main__':
 for im in [True,False]:
  star=31080
  label='alternation' if im else 'catalog'
  allrows=[];other=[]
  records,alternatives=generate(star,im)
  allrows+=records;other+=alternatives
  print(star,flush=True)
  f=pd.DataFrame(allrows);f.to_csv(label+'.csv',index=False)
  pd.DataFrame(other).to_csv(label+'_aliases.csv',index=False)
  print(f[f.id.eq(31080)][['ep','col','size','ncycle','contrast','bootstrap_low','bootstrap_high','n_ok','fixed','fixed_min','fixed_max']].round(5).to_string(index=False))
