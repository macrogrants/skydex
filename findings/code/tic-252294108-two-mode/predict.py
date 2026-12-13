import numpy as np,pandas as pd
from astropy.time import Time
from astropy.coordinates import get_body_barycentric,SkyCoord
from astropy.constants import c
import astropy.units as U
from astropy.table import Table
from pathlib import Path
from matplotlib import pyplot as plt
u,v=2.61314638,3.56055533
modes=np.array([[1,0],[0,1],[2,0],[0,2],[1,1],[-1,1]])
freq=modes@[u,v]
n=SkyCoord(73.761341276,55.13393035,unit='deg').cartesian.xyz.value
def hj(t,gaia=False):
 dt=Time(t+2455197.5,format='jd',scale='tcb') if gaia else Time(t,format='mjd',scale='utc')
 p=-get_body_barycentric('sun',dt).xyz
 if not gaia:p+=get_body_barycentric('earth',dt).xyz
 return dt.utc.jd-2459000+n@(p/c).to_value(U.day)
def mat(t):return np.exp(2j*np.pi*np.outer(t,freq))
def fit(t,y):
 M=mat(t);a=np.linalg.lstsq(np.column_stack([np.ones(len(t)),M.real,M.imag]),y,rcond=None)[0]
 return a[1:7]-1j*a[7:]
def readz(b):
 d=pd.read_csv('../125.csv');d=d[(d.filtercode==b)&(d.catflags==0)&(d.magerr<.08)].drop_duplicates('expid')
 return d.hjd.values-2459000,10**(-.4*(d.mag.values-d.mag.median()))
if __name__=='__main__':
 t,y=readz('zr');C=fit(t,y)
 trials=np.exp(2j*np.pi*(modes@np.random.default_rng(125).random((2,10000))))
 rows=[];data=[]
 def check(name,t,y):
  t=np.asarray(t);y=np.asarray(y)/np.median(y);M=mat(t);B=M*C;dy=y-y.mean()
  def stat(a):
   a=a-a.mean(axis=0)
   return (dy@a)/(np.linalg.norm(dy)*np.linalg.norm(a,axis=0))
  full=B.real.sum(1);r=stat(full);s=stat((B@trials).real)
  own=fit(t,y) if len(t)>25 else np.full(6,np.nan+1j*np.nan)
  row=dict(band=name,N=len(y),start=min(t),end=max(t),r=r,R2=r*r,long=stat(B[:,[0,2]].real.sum(1))**2,short=stat(B[:,[1,3]].real.sum(1))**2,additive=stat(B[:,:4].real.sum(1))**2,as_good=int((s>=r).sum()),long_amp=abs(own[0]),short_amp=abs(own[1]),sum_amp=abs(own[4]),closure=np.angle(own[4]/(own[0]*own[1])) if len(t)>25 else np.nan)
  rows.append(row)
  data.append(pd.DataFrame(dict(band=name,time=t,observed=y,predicted=y.mean()+(full-full.mean())*(full@dy)/np.sum((full-full.mean())**2))))
 d=pd.read_csv('gaiaep.tsv',comment='#',sep='\t',dtype=str).iloc[2:];assert set(d.Source.str.strip())=={'273558531649424128'}
 for b in ['G','BP','RP']:
  q=d[(d[b+'rVFlag']=='0')&(d.noisyFlag=='0')].copy()
  if b!='G':q=q[q[b+'rFlag']=='0']
  check('Gaia '+b,hj(q['Time'+b].astype(float).values,True),q['F'+b].astype(float).values)
 w=Table.read('neowise.tbl',format='ascii.ipac').to_pandas()
 q=w[(w.qual_frame>0)&w.cc_flags.str.startswith('0')&w.ph_qual.str[0].isin(['A','B'])&w.moon_masked.str.startswith('0')]
 check('NEOWISE W1',hj(q.mjd.values),10**(-.4*q.w1mpro.values))
 p=pd.read_csv('detection.csv')
 for k,q in p[(p.distance*3600<.5)&(p.psfFlux>0)&(p.psfFlux/p.psfFluxErr>10)&(p.psfQf>.9)].groupby('filterID'):
  print('PS',k,len(q))
  if len(q)>=5:check('PS1 '+'grizy'[k-1],hj(q.obsTime.values),q.psfFlux.values)
 R=pd.DataFrame(rows);print(R.round(5).to_string(index=False));R.to_csv('predictions.csv',index=False);pd.concat(data).to_csv('epochs.csv',index=False)
 fig,axes=plt.subplots(1,3,figsize=(11,4),layout='constrained')
 for ax,d,col in zip(axes,[data[0],data[2],data[3]],['#125652','#9f4a25','#394882']):
  ax.scatter(d.predicted,d.observed,color=col,s=17,alpha=.72)
  ax.axline((1,1),slope=1,color='grey',ls='--',lw=1);ax.set_title(d.band.iloc[0]+'    n = '+str(len(d)));ax.set_xlabel('Predicted relative flux');ax.spines[['right','top']].set_visible(False)
 axes[0].set_ylabel('Measured relative flux')
 fig.suptitle('TIC 252294108    |    ZTF timing held fixed',size=15)
 fig.savefig('prediction.png',dpi=128)


