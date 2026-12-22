"""Gaia DR4 diagnostics for TIC 146454180. Python, numpy, scipy, pandas, astropy, requests."""
from pathlib import Path
import ast,hashlib,sys,json
import numpy as np
import pandas as pd
from astropy.time import Time
from scipy.optimize import least_squares
here=Path(__file__).resolve().parent
raw=here/'raw' if len(sys.argv)==1 else Path(sys.argv[1])
raw.mkdir(exist_ok=True)
ids=[5890291219736839680,5890291224083701888]
for fn,info in json.loads((here/'inputs.json').read_text()).items():
 p=raw/fn
 if not p.exists():
  import requests
  r=requests.get(info['url'],timeout=150)
  r.raise_for_status()
  if r.content[:2]!=b'PK': raise ValueError(fn)
  p.write_bytes(r.content)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=info['sha256']:
  print('ZIP differs from original retrieval (ESA may repackage). Check inputs.',fn)
def read(name,i):
 d=pd.read_csv(raw/(str(name)+'.zip'))
 assert (d.source_id==i).all() and d.transit_id.is_unique
 return d.set_index('transit_id')
a,b=[read(i,i) for i in ids]
A,B=[read('image'+k,i) for k,i in zip('AB',ids)]
def vec(s):return np.fromstring(s[1:-1],sep=',')
def fit(i,offset=0,init=.45):
 R=A.loc[i];S=B.loc[i]
 if R.af19_samples!=S.af19_samples or not isinstance(R.af19_samples,str):return []
 get=lambda k:vec(R[k])[2:]
 dl=(get('sample_pos_al')-vec(S.sample_pos_al)[2:])/get('sample_size_al')
 if not np.isfinite(dl).all() or abs(dl[3])<1.9:return []
 assert R.g_class==1 and S.g_class==1
 dl+=np.sign(dl)*offset
 data=vec(R.af19_samples)[108:].reshape(8,18,12).sum(2)
 x=np.arange(18)
 ret=[]
 for j,f in enumerate(data):
  if not (get('gates')[j]==0 and min(f)>0 and np.isfinite(f).all()):continue
  t=f/1e5
  def err(v):
   m,r,c,s,b=v[:5]
   if len(v)==6:
    fn=lambda z:(1+(z/s)**2/abs(v[5]))**(-abs(v[5]))
   else:
    fn=lambda z:np.exp(-0.5*(z/s)**2)
   return m*(fn(x-c)+r*fn(x-c-dl[j]))+b-t
  v=[max(t),init,-get('sample_pos_al')[j]/get('sample_size_al')[j],.85,.1]
  r=[i,j+2,dl[j],get('scan_pos_angle')[j],t.sum()]
  for z in [v,v+[1.8]]:
   out=least_squares(err,z,method='lm',max_nfev=65)
   r.extend([out.x[1],out.x[0],out.x[2],out.x[3],np.sqrt(np.mean(out.fun**2))/max(t),int(out.success)])
  ret.append(r)
 return ret
P=5.628564;T=2460762.6033;S=.5493;H=1.53
def time(x):return Time(x,2455197.5,format='jd',scale='tcb').tdb.jd
for k in ['bp','rp','g']:
 a[k]=a[k+'_flux']/a[k+'_flux'].median()
d=a.dropna(subset=['bp','rp','bp_obs_time','rp_obs_time']).copy()
d['t']=(time(d.bp_obs_time.to_numpy())+time(d.rp_obs_time.to_numpy()))/2
d['cycle']=np.rint((d.t-T)/P).astype(int)
d['p']=(d.t-T-P*d.cycle)*24
d['s']=((d.t-T+P*(.5-S))%P-P/2)*24
d['v']=d[['bp','rp']].max(axis=1)
d['af0']=d.phot_ccd_proc_flags.apply(lambda s:ast.literal_eval(s)[1:10].count(0))
d['xp']=d.phot_ccd_proc_flags.apply(lambda s:str(ast.literal_eval(s)[-2:]))
d['primary']=abs(d.p)<=H
d['secondary']=abs(d.s)<=H
print('BP/RP pairs, primary, secondary',len(d),d.primary.sum(),d.secondary.sum())
print('A BP/RP processing flags',d.xp.value_counts().to_dict())
print('B photometric FoV transits in common at primary',d[d.primary].index.intersection(b.index).tolist())
print('Joint metric and per-band ranks');print(d[['v','bp','rp','g']].rank()[d.primary])
print('Individual faint BP or RP outside');print(d[~d.primary][['v','bp','rp']].min())
R=pd.DataFrame([r for i in A.index.intersection(B.index) if i in d.index for r in fit(i)],columns='transit_id ccd dl angle total rg mag cg sg eg okg rm mam cm sm em okm'.split())
R.loc[R.okm==0,['rm','mam','cm','sm','em']]=np.nan
R.loc[R.okg==0,['rg','mag','cg','sg','eg']]=np.nan
R.to_csv(here/'fits.csv',index=False)
x=R.groupby('transit_id').median(numeric_only=True).drop(columns='ccd')
x['nccd']=R.groupby('transit_id').size()
u=d.join(x)
cols='cycle t p s primary secondary transit_acq_flags transit_proc_flags af0 xp xp_ccd_info_flags bp rp v g nccd dl angle rg rm eg em'.split()
u[cols].to_csv(here/'visits.csv')
print(u[u.primary][cols].T.to_string())
for mask in [u.rg.notna(),(u.nccd>=6)&(u.af0==9),abs(u.dl)>=2.2]:
 q=u[mask&~u.primary&~u.secondary]
 print('Control N',len(q));print(q[['rg','rm']].agg(['min','median','max']))
 print('Off-window at or below each weaker primary ratio',(q[['rg','rm']]<=u[u.primary][['rg','rm']].max()).sum().to_dict())
for i,j in u[u.primary].iterrows():
 others=u[~u.primary&~u.secondary].dropna(subset=['angle']).copy()
 others['dist']=abs((others.angle-j.angle+180)%360-180)
 print('Closest scan',i,others.nsmallest(1,'dist')[['dist','angle','p','bp','rp','rg','rm']].to_string())
 print('CCD ranges',R[R.transit_id==i][['rg','rm']].agg(['min','max']))
 print('Clock uncertainty h, margin h',24*np.hypot(j.cycle*3e-6,.0003),H-abs(j.p))
 print('Clock drift corners',[(j.t-T-de*.0003-j.cycle*(P+dp*3e-6))*24 for dp in [-3,3] for de in [-3,3]])
# Exploratory phase sweep. Same widths and two or more distinct primary cycles, excluding true eclipse phases.
vs=[]
for shift in np.arange(5000)/5000:
 if min(abs((shift-c+.5)%1-.5)*P*24 for c in [0,S])<=2*H:continue
 cyc=(d.t.to_numpy()-T)/P-shift
 idx=abs(cyc-cyc.round())*24*P<=H
 if len(np.unique(cyc[idx].round()))>=2:vs.append(d.v.to_numpy()[idx].max())
print('Shifted centers, as low or lower',len(vs),sum(np.array(vs)<=d.loc[d.primary,'v'].max()))

print('Fit failures among retained rows',int((1-R.okg).sum()),int((1-R.okm).sum()))
for off,ini in [(-.10,.45),(.10,.45),(0,.25),(0,.7)]:
 print('Shift in absolute separation, starting ratio',off,ini)
 for i in u[u.primary].index:
  j=(u[~u.primary&u.rg.notna()].angle-u.loc[i,'angle']).abs().idxmin()
  vals=[np.median(np.asarray(fit(k,off,ini))[:,[5,11]],axis=0) for k in (i,j)]
  print('Primary and matched control (Gaussian, Moffat)',i,np.round(vals,4).tolist())

# Nearby Gaia source observed in both windows, within 1.1 seconds of A at matching row and FoV.
c=read(5890292701552454272,5890292701552454272)
for i in u[u.primary].index:
 j=c.index[np.argmin(abs((c.index.to_numpy()>>17)-(int(i)>>17)))]
 assert ((int(i)>>12)&31)==((int(j)>>12)&31)
 print('Nearby comparison ID, time offset s, G BP RP',j,86400*(c.loc[j,'g_obs_time']-u.loc[i,'g_obs_time']),[round(float(c.loc[j,k]/c[k].median()),5) for k in ['g_flux','bp_flux','rp_flux']])
