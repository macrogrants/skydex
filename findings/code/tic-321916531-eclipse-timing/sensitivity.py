"""Aperture, common-profile and near-date comparisons from the attached measurements."""
import pandas as pd,numpy as np
from pathlib import Path
b=Path(__file__).resolve().parent
rng=np.random.default_rng(10975)
P=1.9017693969745546
E=2459501.194311181
def delta(t,k):return (t-E-P*k+P/2)%P-P/2
def load():
 w=pd.read_csv(b/'w1.csv')
 w['band']='w1'
 z=pd.read_csv(b/'ztf.csv')
 z['band']=z.filtercode
 z['raw']=z.mag
 z['visit']=z.yr
 return w,z
curves={}
for path in sorted(b.glob('sector*.csv')):
 v=pd.read_csv(path)
 curves[int(path.stem[6:])]=v.bjd.to_numpy(),v.flux.to_numpy()
e=pd.read_csv(b/'apertures.csv')
for col in ['small','large']:
 tab=e.pivot_table(index='sector',columns='phase',values=col,aggfunc='mean')
 print('Aperture',col,tab[.5].mean()/tab[0].mean())
# Build one median shape for each eclipse from the TESS light curves.
rows=[]
for sec,(t,y) in curves.items():
  for k in [0,.5]:
   off=delta(t,k);idx=np.abs(off)<.14
   baseline=np.median(y[(np.abs(off)>.10)&(np.abs(off)<.20)])
   curve=pd.Series(baseline-y[idx]).groupby(np.floor(off[idx]/.005)).median()
   rows.extend([sec,k,(i+.5)*.005,v] for i,v in curve.items())

tpl=pd.DataFrame(rows,columns='sector k t loss'.split()).groupby(['k','t']).loss.median().reset_index()
def shapes(t):
 parts=[]
 for k in [0,.5]:
  off=delta(t,k);p=tpl[tpl.k==k]
  norm=np.mean(np.interp(np.linspace(-.04,.04,2000),p.t,p.loss))
  parts.append(np.where(abs(off)<=.10,np.interp(off,p.t,p.loss)/norm,0))
 return np.column_stack(parts)
def data():
 u,z=load()
 w=u[u.band=='w1']
 for band,v in [('red',z[z.band=='zr']),('green',z[z.band=='zg']),('W1',w),('adjusted',w)]:
  tag='adjusted' if band=='adjusted' else 'raw'
  ref=(abs((v.bjd-E+P/8)%(P/4)-P/8)>.1)
  med=v[ref].groupby('visit')[tag].median()
  y=1-10**(-.4*(v[tag]-v.visit.map(med)))
  yield band,pd.DataFrame({'t':v.bjd,'loss':y,'group':v.visit}).dropna()
 tabs=[]
 for sec,(t,y) in curves.items():
  ref=np.minimum(abs(delta(t,0)),abs(delta(t,.5)))>.10
  tabs.append(pd.DataFrame(dict(t=t,loss=np.median(y[ref])-y,group=sec)))
 yield 'TESS',pd.concat(tabs,ignore_index=True)
def fit(v,h,trend,clip):
 mats=[]
 for group,r in v.groupby('group'):
  t=r.t.values;y=r.loss.values
  if clip:
   # TESS only. Keep deep eclipses. Centered on median at identical phase is not assumed.
   ok=abs(y-np.median(y))<max(25.,8*1.4826*np.median(abs(y-np.median(y))))
   t=t[ok];y=y[ok]
  T=shapes(t)
  X=np.column_stack([*T.T]+[m(2*np.pi*(t-E)*k/P) for k in range(1,h+1) for m in [np.cos,np.sin]]+[y])
  X-=X.mean(0)
  if trend:
   q=t-t.mean()
   X-=np.outer(q,q@X/(q@q))
  mats.append(X.T@X)
 G=np.array(mats)
 n=len(G);d=G.shape[-1]
 draw=rng.multinomial(n,np.full(n,1/n),size=16000)
 D=np.r_[[G.sum(0)],(draw@G.reshape(n,-1)).reshape(-1,d,d)]
 beta=np.linalg.solve(D[:,:-1,:-1],D[:,:-1,-1:])
 return beta[:,:,0]
def main():
 q=dict(data());rows=[];diff=[]
 for h,trend,clip in [(0,0,0),(1,0,0),(2,0,0),(0,1,0),(2,1,0),(0,0,1),(2,0,1)]:
  ratios={}
  for key,u in q.items():
   v=fit(u,h,trend and key=='TESS',clip and key=='TESS')
   vals=v[:,1]/v[:,0]
   ratios[key]=vals
   rows.append([key,h,trend,clip,*v[0,:2],vals[0],*np.percentile(vals[1:],[2.5,97.5]),*v[0,2:],*([np.nan]*(4-2*h))])
  for a,c in [('TESS','red'),('W1','TESS'),('W1','red'),('adjusted','TESS'),('adjusted','red')]:
   z=ratios[a]-ratios[c]
   diff.append([h,trend,clip,a,c,z[0],*np.percentile(z[1:],[2.5,97.5])])
 g=pd.DataFrame(rows,columns='band h tess_trend tess_clip P S ratio lo hi cos1 sin1 cos2 sin2'.split())
 print("Common TESS profiles")
 print(g.query("tess_trend==0 and tess_clip==0").round(4).to_string(index=False))
 d=pd.DataFrame(diff,columns='h trend clip a b delta lo hi'.split())
 print(d.query("trend==0 and clip==0").round(4).to_string(index=False))
 assert abs(d.query("h==2 and trend==0 and clip==0 and a=='W1' and b=='red'").delta.iloc[0]-.5514)<.0003
main()
def paired(u,band):
 ir=band=='w1'
 a=u[u.band==band].copy()
 ref=np.minimum(abs(delta(a.bjd,0)),abs(delta(a.bjd,.5)))>.1
 if ir:ref&=np.minimum(abs(delta(a.bjd,.25)),abs(delta(a.bjd,.75)))>.1
 med=a[ref].groupby('visit').raw.agg(['median','count'])
 a['loss']=1-10**(-.4*(a.raw-a.visit.map(med[med['count']>=4]['median'])))
 a['day']=a.visit if ir else np.floor(a.mjd)
 return pd.DataFrame({name:a[abs(delta(a.bjd,k))<.04].groupby('day').loss.mean() for name,k in [('P',0),('S',.5)]})
u,z=load()
w=paired(u,'w1')
w['bjd']=w.index.map(u.groupby('visit').bjd.median())
w=w.dropna(subset=['P','S']).sort_values('bjd')
for band in ['zr','zg']:
 v=paired(z,band)
 v['bjd']=v.index.map(z.groupby(np.floor(z.mjd)).bjd.mean())
 dt=np.abs(v.bjd.to_numpy()[:,None]-w.bjd.to_numpy()[None,:])
 v['nearest']=w.index.to_numpy()[dt.argmin(axis=1)]
 for days in [1,7,30,60,90]:
  a=v[dt.min(axis=1)<=days].groupby('nearest')[['P','S']].mean().dropna()
  h=w.loc[a.index]
  print(band,'within days',days,'paired visits',len(h),'W1 and optical',h.S.mean()/h.P.mean(),a.S.mean()/a.P.mean())
