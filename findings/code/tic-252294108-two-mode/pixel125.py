from pathlib import Path
import numpy as np,zipfile,io
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter
from astropy.timeseries import LombScargle
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
F=[3.560548,3.613148,1/.38267415840117336]
def test(p):
 z=zipfile.ZipFile(p); h=fits.open(io.BytesIO(z.read(next(x for x in z.namelist() if x.endswith('fits')))))
 d=h[1].data; x,y=WCS(h[2].header).world_to_pixel_values(73.761341276,55.13393035)
 t=d['TIME'];a=d['FLUX'].astype(float);m=(d['QUALITY']==0)&np.isfinite(t)&np.isfinite(a).all((1,2));a=a[m];t=t[m]
 Y,X=np.indices(a.shape[1:]);R=np.hypot(X-x,Y-y)
 a-=np.median(a[:,R>3],axis=1)[:,None,None]
 l=int(.65/np.median(np.diff(t)))//2*2+1
 A=a.reshape(len(t),-1);A-=median_filter(A,size=(l,1),mode='nearest')
 b=A[:,R.ravel()<1.6].sum(1);m=np.abs(b)<6*np.median(abs(b));t,A,b=t[m],A[m],b[m]
 print(p,x,y,len(t),min(t),max(t),flush=True)
 def fit(f):
  B=2*np.pi*t[:,None]*np.array(f);D=np.column_stack([np.ones(len(t)),np.cos(B),np.sin(B)])
  c=np.linalg.lstsq(D,A,rcond=None)[0];amp=np.hypot(*c[1:].reshape(2,-1,A.shape[1])).reshape(-1,*R.shape)
  return amp,(A-D@c)[:,R.ravel()<1.6].sum(1)
 amp,e=fit(F);print('rms',np.std(b),np.std(e),'powers',LombScargle(t,b).power(F,method='cython'))
 fig,ax=plt.subplots(1,4,figsize=(12,3),layout='constrained')
 f=np.linspace(2.3,4,1701);power=LombScargle(t,b).power(f);ax[0].plot(f,power);ax[0].set_xlabel('Cycles per day');ax[0].set_ylabel('Power')
 for j,f in enumerate(F):
  ax[0].axvline(f,color='coral',lw=.8)
  z=amp[j];print(f,'peak',np.unravel_index(z.argmax(),z.shape),'max',z.max(),'near',z[R<1.6].max(),'outer median',np.median(z[R>3]),'omit rms',np.std(fit(F[:j]+F[j+1:])[1]))
  ax[j+1].imshow(z,origin='lower');ax[j+1].plot(x,y,'w+',ms=14);ax[j+1].set_title(f'{f:.5f} cycles/day')
 fig.suptitle(p.stem+'   /   TESS pixel semiamplitude   /   + Gaia position');fig.savefig(p.with_suffix('.png'),dpi=125);plt.close()
for p in sorted(Path('.').glob('cut125_*.zip')):
 try:test(p)
 except Exception as e: print(repr(e))
