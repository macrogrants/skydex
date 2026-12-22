import warnings,json
from pathlib import Path
import numpy as np,pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter,map_coordinates
from trajectory import *
warnings.filterwarnings('ignore')
wd=Path('detectors')
def frames(early=False):
 ll=[];ws=[]
 for f in sorted(wd.glob('*.fits')):
  if (f.stem[4:6]<'19')!=early:continue
  with fits.open(f) as h:
   p=h[0].header;hh=h[1].header
   row=dict(site='W84',nm=f.stem,mjd=Time(p['DATE-OBS']).mjd+p['EXPTIME']/172800,exp=p['EXPTIME'],band=p['FILTER'][0],fw=hh['FWHM'],ext=h[1].name)
   ll.append(row);ws.append(WCS(hh))
 return pd.DataFrame(ll),ws
def search(early=False):
 d,ws=frames(early)
 b=np.load('2025VN47.npz');s=b['s'];cov=b['cov']
 times,obs0=setup(d)
 def sky(ss):return np.array(angles(direction(ss,times,obs0))).T
 sky0=sky(s)
 fac=np.column_stack((np.cos(np.radians(sky0[:,1])),np.ones(len(d))))*3600
 L=np.linalg.cholesky(cov)
 # choose largest mode by angular displacement in a specific 2019 reference
 gg=np.array([(sky(s+u)-sky(s-u))*fac/2 for u in L.T])
 v=np.linalg.svd(gg.reshape(6,-1),full_matrices=False)[0][:,0]
 delta=L@v
 G=np.einsum('i,ijk->jk',v,gg)
 print('secondary sigma modes',np.sqrt(((gg**2).sum(0)-G**2).clip(0)),flush=True)
 rng=np.random.default_rng(2046)
 ang=rng.uniform(-np.pi,np.pi,1023)
 r=np.sqrt(rng.uniform(16**2,42**2,1023))
 offset=np.vstack([[0.,0.],np.column_stack([np.cos(ang)*r,np.sin(ang)*r])])
 steps=np.linspace(-4,4,1601)
 spectra=[]
 for ii,row in d.iterrows():
  w=ws[ii];crd=sky0[ii]
  off=(steps[:,None]*G[ii])
  mid=w.all_world2pix(crd[None,:],0)[0]
  jac=(w.all_world2pix(crd+np.eye(2)/fac[ii],0)-mid)
  track=mid+off@jac;pix=track[None,:,:]+(offset@jac)[:,None,:]
  with fits.open(wd/(row.nm+'.fits')) as h:
   x1,y1=np.maximum(np.floor(pix.min((0,1))).astype(int)-80,0)
   x2,y2=np.minimum(np.ceil(pix.max((0,1))).astype(int)+80,[2046,4094])
   arr=h[1].data[y1:y2,x1:x2].astype(float)
  arr[~np.isfinite(arr)]=np.nanmedian(arr)
  sig=np.clip(row.fw/2.355,1.3,3.3)
  sm=gaussian_filter(arr,sig)-gaussian_filter(arr,6*sig)
  z=sm-np.median(sm);z/=1.4826*np.median(abs(z))
  score=map_coordinates(z,[(pix[:,:,1]-y1),(pix[:,:,0]-x1)],order=1,mode='constant',cval=0)
  spectra.append(score.astype(np.float32));print(row.nm,row.band,mid.round(),G[ii].round(2),round(score[0].max(),1),round(steps[score[0].argmax()],3),flush=True)
 Z=np.array(spectra)
 total=np.clip(Z,-6,6).sum(0)
 idx=total[0].argmax()
 print('peak',steps[idx],total[0,idx],'null',np.percentile(total.max(1)[1:],[50,95,99,100]),'N>=',(total[1:].max(1)>=total[0,idx]).sum())
 print('scores',Z[:,0,idx].round(2))
 np.savez('scores.npz',peak=steps[idx],delta=delta,G=G,sky0=sky0,fac=fac,total=total,steps=steps,offset=offset,obs=Z[:,0],nominal=s)
 d.to_csv('measured.csv',index=False)
if __name__=='__main__':search()
