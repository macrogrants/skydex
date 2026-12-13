import numpy as np,pandas as pd
from pathlib import Path
from astropy.timeseries import LombScargle
from scipy.optimize import minimize_scalar
rng=np.random.default_rng(4437)
def design(t,f,g=None,k=4):
 a=t[:,None]*np.r_[np.arange(1,k+1)*f,[] if g is None else [g]]*2*np.pi
 return np.column_stack([np.ones(len(t)),np.sin(a),np.cos(a)])
def fit(t,y,f,g=None,k=4):
 X=design(t,f,g,k);b=np.linalg.lstsq(X,y,rcond=None)[0];e=y-X@b
 amp=np.hypot(b[k+1],b[-1]) if g else 0
 return e,amp,amp/(np.std(e)*np.sqrt(2/(len(y)-len(b))))
def peak(t,e):
 l=LombScargle(t,e);fs,p=l.autopower(minimum_frequency=5,maximum_frequency=40,samples_per_peak=5,method='fast')
 for h in range(1,6):p[abs(fs-h*f)<.003]=0
 j=np.argmax(p);return fs[j],p[j]
def data(z,band):
 z=z[(z.filtercode==band)&(z.catflags==0)&(z.magerr>0)&(z.magerr<.06)].drop_duplicates('expid').copy()
 z=z.groupby('oid').filter(lambda a:len(a)>=20)
 z.mag-=z.groupby('oid').mag.transform('median')
 z=z[abs(z.mag)<.6]
 return z.hjd.values-2458000,z.mag.values
def main(t,y,f0):
 global f
 ff=np.linspace(f0-.002,f0+.002,151)
 score=lambda a:np.std(fit(t,y,a)[0])
 c=min(ff,key=score);f=minimize_scalar(score,bounds=(c-.00004,c+.00004),method='bounded',options={'xatol':1e-10}).x
 e=fit(t,y,f)[0];ok=abs(e)<5*np.median(abs(e))*1.4826
 t,e=t[ok],fit(t[ok],y[ok],f)[0]
 return f,*peak(t,e),t,e
if __name__=='__main__':
 for r in pd.read_csv('ds/stars',sep='\t',comment='#').iloc[2:].itertuples():
  path=Path('ds/'+r.ID+'.csv')
  if not path.exists():continue
  z=pd.read_csv(path);t,y=data(z,'zr');u,v=data(z,'zg')
  if min(len(t),len(u))<80:continue
  f,g,p,a,e=main(t,y,1/float(r.Per))
  print(r.ID,len(t),len(u),f,g,p,fit(t,y,f,g)[1:],fit(u,v,f,g)[1:],flush=True)
  print('neg',max(peak(a,rng.permutation(e))[1] for _ in range(10)))
  fake=z.copy();fake.mag=.11*np.cos(2*np.pi*(z.hjd-2458000)*f)+.03*np.sin(2*np.pi*(z.hjd-2458000)*f/.773)+rng.normal(size=len(z))*z.magerr
  print('inj',f/.773,main(*data(fake,'zr'),1/float(r.Per))[:3],flush=True)
