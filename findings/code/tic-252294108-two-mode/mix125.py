import numpy as np, csv, io,zipfile
from pathlib import Path
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS
def regression(t,y,f):
 p=2*np.pi*t[:,None]*np.array(f)
 D=np.column_stack([np.ones(len(t)),np.cos(p),np.sin(p)])
 c=np.linalg.lstsq(D,y,rcond=None)[0]
 return y-D@c,np.hypot(*c[1:].reshape(2,-1))
def ztf():
 d=list(csv.DictReader(open('125.csv')))
 for b in ['zr','zg']:
  a={r['expid']:(float(r['hjd'])-2459000,float(r['mag'])) for r in d if r['filtercode']==b and int(r['catflags'])==0 and float(r['magerr'])<.08}
  t,y=np.array(list(a.values())).T
  for sub in [t==t,t<np.median(t),t>=np.median(t)]:
   T=t[sub];Y=y[sub]
   def fit(f):
    u,v=f
    return regression(T,Y,[u,v,2*u,2*v,u+v,v-u])
   res=least_squares(lambda f:fit(f)[0],[2.61319,3.56055],max_nfev=25)
   e,A=fit(res.x)
   print(b,len(Y),min(T),max(T),res.x,1/res.x,res.x[0]/res.x[1],A,np.std(e),flush=True)
def tess(p):
 z=zipfile.ZipFile(p);h=fits.open(io.BytesIO(z.read(next(x for x in z.namelist() if x.endswith('fits')))))
 d=h[1].data;x,y=WCS(h[2].header).world_to_pixel_values(73.761341276,55.13393035)
 t=d['TIME'];a=d['FLUX'].astype(float);m=(d['QUALITY']==0)&np.isfinite(t)&np.isfinite(a).all((1,2));a=a[m];t=t[m]
 Y,X=np.indices(a.shape[1:]);R=np.hypot(X-x,Y-y)
 a-=np.median(a[:,R>3],axis=1)[:,None,None]
 b=a[:,R<1.6].sum(1)
 # Remove a separate linear trend per two days from both flux and design
 u,v=2.61319,3.56055
 f=[u,v,2*u,2*v,u+v,v-u,u+1,2*u+v,u+2*v]
 ph=2*np.pi*t[:,None]*f
 M=np.column_stack([b,np.cos(ph),np.sin(ph)])
 day=np.floor(t-t.min()).astype(int)
 keep=np.ones(len(t),bool)
 for j in range(3):
  Q=M.copy()
  for k in np.unique(day//2):
   sel=day//2==k
   D=np.column_stack([np.ones(sel.sum()),t[sel]-t[sel].mean()])
   w=keep[sel];Q[sel]-=D@np.linalg.lstsq(D[w],M[sel][w],rcond=None)[0]
  B=Q[:,1:];c=np.linalg.lstsq(B[keep],Q[keep,0],rcond=None)[0]
  e=Q[:,0]-B@c;keep=abs(e)<6*np.median(abs(e[keep]))
 def co(m):return np.linalg.lstsq(B[m],Q[m,0],rcond=None)[0]
 def amp(c):return np.hypot(*c.reshape(2,-1))
 C=np.array([co(keep&(day!=k)) for k in np.unique(day[keep])])
 err=np.std(C,axis=0)*np.sqrt(len(C)-1)
 print(p,keep.sum(),'amps',amp(co(keep)).round(4),'jackknife combined',amp(err).round(4),flush=True)
if __name__=='__main__':
 ztf()
 for p in sorted(Path('.').glob('cut125_*.zip')):tess(p)
