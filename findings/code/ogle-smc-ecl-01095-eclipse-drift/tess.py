import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from clockfit import *
from astropy.io import fits
from astropy.wcs import WCS
import zipfile,io
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize_scalar
import csv
models=[fit(n) for n in [1,2]]
b,c,_=models[1]
p=np.arange(2000)/2000
shape=10**(-.4*(X(p+center(c))@c[:-1]-15.6))
rows=[]
for s in [1,27,28,67,68,94,95]:
 z=zipfile.ZipFile(f't{s}.zip');h=fits.open(io.BytesIO(z.read(z.namelist()[0])))
 x,y=WCS(h[2].header).world_to_pixel_values(11.68333333,-73.22797222)
 d=h[1].data;k=(d['QUALITY']==0)&np.isfinite(d['FLUX']).all((1,2))&np.isfinite(d['TIME'])
 a=d['TIME'][k]+7000-69.184/86400;F=d['FLUX'][k].astype(float)
 preds=[center(C)+np.polyval(np.r_[B,0],(np.median(a)-7500)/3000) for B,C,_ in models]
 R=np.hypot(*[v-q for v,q in zip(np.indices((9,9)),[y,x])])
 f=F-np.median(F[:,R>3.5],axis=1)[:,None,None]
 f-=gaussian_filter1d(f,.55/np.median(np.diff(a)),axis=0)
 def measure(rad):
  u=f[:,R<rad].sum(1)
  good=abs(u-np.median(u))<7*np.median(abs(u-np.median(u)))
  def loss(off,mask=good):
   v=np.interp(ph(a[mask])-off,p,shape,period=1)
   v-=v.mean()
   return -(u[mask]@v)/np.linalg.norm(v)
  def opt(mask):return minimize_scalar(lambda o:loss(o,mask),bounds=(-.085,.085),method='bounded').x
  best=opt(good);blocks=np.floor((a-a.min())/3)
  jack=np.array([opt(good&(blocks!=j)) for j in np.unique(blocks)])
  v=np.interp(ph(a[good])-best,p,shape,period=1);v-=v.mean()
  amp=np.einsum('i,ijk->jk',v,f[good])/(v@v)
  iy,ix=np.unravel_index(np.argmax(amp),amp.shape)
  return best,jack.std()*np.sqrt(len(jack)-1),ix,iy,amp
 best,err,ix,iy,amp=measure(1.55)
 row=[s,len(a),np.median(a),*preds,best,err,measure(1.0)[0],x,y,ix,iy]
 print(np.round(row,4));rows.append(row)
 np.savez(f's{s}.npz',a=a,flux=f[:,R<1.55].sum(1),amp=amp)
with open('check.csv','w',newline='') as out:
 w=csv.writer(out);w.writerow('sector,n,date,linear,quadratic,observed,jackknife,small,x,y,peakx,peaky'.split(','));w.writerows(rows)
