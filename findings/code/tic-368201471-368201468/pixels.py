from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from astropy.time import Time
import numpy as np, io,zipfile,pandas as pd
from pathlib import Path
def fitmap(m):
 y,x=np.indices(m.shape);valid=np.isfinite(m);a=np.nanmax(m)
 def res(p):
  u,v,w,z,b=p
  return (z*np.exp(-((x-u)**2+(y-v)**2)/(2*w*w))+b-m/a)[valid]
 p=least_squares(res,[5,5,.8,1,0],bounds=([2,2,.3,0,-1],[8,8,2,4,1])).x
 return p[:2]
def measure(T,F,xy,freq):
 day=(T-T.min()).astype(int)
 X=np.array([fun(2*np.pi*k*f*T) for f in freq for k in range(1,5) for fun in (np.cos,np.sin)]).T
 Y=F.reshape(len(T),-1).astype(float)
 for k in np.unique(day):
  s=day==k
  A=np.stack([np.ones(s.sum()),T[s]-T[s].mean()],1)
  for M in (X,Y):M[s]-=A@np.linalg.lstsq(A,M[s],rcond=None)[0]
 coef=np.linalg.lstsq(X,Y,rcond=None)[0]
 maps=np.hypot(coef[2::8],coef[3::8]).reshape(-1,11,11)
 maps[:,~validpix]=np.nan
 peaks=maps[:,2:9,2:9].max(axis=(1,2))
 cent=np.stack([fitmap(m) for m in maps[:2]])
 return cent,peaks,maps[:2]
stars=pd.read_csv('gaia_source85.csv').sort_values('phot_g_mean_mag')
f=pd.read_csv('vari_eclipsing_binary85.csv').set_index('source_id').loc[stars.source_id].frequency.values
rows=[]
for sec in (15,41,55,82):
 z=zipfile.ZipFile(f'tess{sec}.zip')
 with fits.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('.fits'))))) as h:
  w=WCS(h[2].header);xy=w.all_world2pix(stars[['ra','dec']].values,0)
  d=h[1].data;F=d['FLUX'].astype(float);t=d['TIME']
  validpix=np.isfinite(F).any(axis=0);F[:,~validpix]=0
  ok=(d['QUALITY']==0)&np.isfinite(F).all(axis=(1,2))&np.isfinite(t)
  T=Time(2457000+t[ok],format='jd',scale='tdb').tcb.jd-2455197.5
  F=F[ok]
  for name,s in [('all',np.ones(len(T),bool)),('early',T<np.median(T)),('late',T>=np.median(T))]:
   c,a,m=measure(T[s],F[s],xy,np.r_[f,f[0]-.19,f[0]+.19,f[1]-.19,f[1]+.19])
   if name=='all':np.save(f'maps{sec}.npy',m)
   delta=c[1]-c[0];want=xy[1]-xy[0]
   rows.append([sec,name,s.sum(),*want,*delta,np.linalg.norm(delta-want),*np.linalg.norm(c-xy,axis=1),*a[:2],max(a[2:])])
tab=pd.DataFrame(rows,columns='sector split n dx_pred dy_pred dx_obs dy_obs error distA distB ampA ampB max_off'.split())
tab.to_csv('pixels.csv',index=False);print(tab.round(3).to_string(index=False))

