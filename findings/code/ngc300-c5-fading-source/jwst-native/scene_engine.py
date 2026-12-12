"""Independent checks of native F150W fits: exchanged empirical PSFs, richer HST scene,
astrometric shifts, and alternative-PSF injections through the same linear estimator.
Control-library ranks are descriptive; no physical-coverage confidence claim.
"""
import json,csv,warnings
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.spatial import cKDTree
from photutils.psf import ImagePSF
from photutils.detection import DAOStarFinder
from astropy.stats import sigma_clipped_stats
warnings.filterwarnings('ignore');R=Path(__file__).parent
qs=[json.loads(p.read_text())for p in sorted((R/'fits_v2').glob('*nrca[12]_cal.json'))];cat=list(csv.DictReader((R/'reference_catalogues/dolphot-c5-2379.csv').open()))
ra0,de0=13.8001418,-37.7346935
class Frame:
 def __init__(self,q,altq):
  self.q=q;n=q['file'].replace('.fits','');self.meta=json.loads((R/'cutouts'/f'{n}.json').read_text());z=np.load(R/'cutouts'/f'{n}.npz');h=fits.Header.fromstring(self.meta['headers']['SCI'],sep='\n');self.w=WCS(h);self.origin=np.array(self.meta['origin']);self.shift=np.array(q['registration_shift_pixels']);self.scale=q['pixel_scale'];self.z=np.load(R/q.get('_modeldir','fits_v2')/f'{n}.npz');self.factor=h['PIXAR_SR']*1e12*z['AREA'];self.d=z['SCI']*self.factor-self.z['background'];self.e=z['ERR']*self.factor;dh=fits.Header.fromstring(self.meta['extensions']['DQ']['header'],sep='\n');dq=z['DQ']+dh.get('BZERO',0);self.bad=~np.isfinite(self.d)|~np.isfinite(self.e)|(self.e<=0)|(dq!=0);self.main=ImagePSF(self.z['psf'],oversampling=4);self.alt=ImagePSF(np.load(R/altq.get('_modeldir','fits_v2')/altq['file'].replace('.fits','.npz'))['psf'],oversampling=4);self.target=next(t for t in q['targetfit']if t['stamp']==20 and t['bgorder']==1);self.scene=np.array(self.target['scene']);self.pos=self.scene[:3];std=sigma_clipped_stats(self.d,mask=self.bad)[2];d=DAOStarFinder(8*std,fwhm=({'F150W':.065,'F277W':.10,'F300M':.11,'F360M':.13}[q['filter']])/self.scale)(np.where(self.bad,0,self.d));xn='xcentroid'if'xcentroid'in d.colnames else'x_centroid';yn='ycentroid'if'ycentroid'in d.colnames else'y_centroid';self.peaks=np.c_[d[xn],d[yn]]
 def xy(self,sky):return np.array(self.w.world_to_pixel_values(*sky)).T-self.origin+self.shift
 def operator(self,scene,model=None,center=None):
  model=self.main if model is None else model;scene=np.asarray(scene);center=scene[0]if center is None else center;x,y=center;xx0=max(0,min(int(round(x))-20,int(np.floor(scene[:3,0].min()))-12));xx1=min(self.d.shape[1],max(int(round(x))+21,int(np.ceil(scene[:3,0].max()))+13));yy0=max(0,min(int(round(y))-20,int(np.floor(scene[:3,1].min()))-12));yy1=min(self.d.shape[0],max(int(round(y))+21,int(np.ceil(scene[:3,1].max()))+13));Y,X=np.mgrid[yy0:yy1,xx0:xx1];good=~self.bad[yy0:yy1,xx0:xx1];X=X[good];Y=Y[good];d=self.d[yy0:yy1,xx0:xx1][good];e=self.e[yy0:yy1,xx0:xx1][good];cols=[model.evaluate(X,Y,1,p[0],p[1])for p in scene]+[np.ones(len(X)),(X-x)/20,(Y-y)/20];A=np.stack(cols,axis=1);aw=A/e[:,None];inv=np.linalg.pinv(aw,rcond=1e-8)/e[None,:];coef=inv@d;return dict(flux=float(coef[0]),coef=coef,X=X,Y=Y,weights=inv[0],data=d,formal=float(np.sqrt(np.sum((inv[0]*e)**2))),rank=int(np.linalg.matrix_rank(aw)))
 def at(self,sky):
  c=self.xy(sky);named=c+(self.pos-self.pos[0]);pp=self.peaks[np.linalg.norm(self.peaks-c,axis=1)<35];pp=pp[np.min(np.linalg.norm(pp[:,None,:]-named[None,:,:],axis=2),axis=1)>2];return np.vstack([named,pp])
 # Includes HST sources too faint to have been detected at 8 sigma on native frames.
 def extended_scene(self):
  extra=[]
  for v in cat:
   try:
    if int(v['type'])!=1 or float(v['snr'])<5 or abs(float(v['sharp']))>.2 or float(v['crowd'])>.5 or float(v['ACS_F814W_AB'])>26.5:continue
    xy=self.xy((float(v['ra']),float(v['dec'])))
    if np.linalg.norm(xy-self.pos[0])*self.scale>1.2:continue
    if np.min(np.linalg.norm(self.scene-xy,axis=1))<2:continue
    if extra and np.min(np.linalg.norm(np.array(extra)-xy,axis=1))<1:continue
    extra.append(xy)
   except (ValueError,TypeError):continue
  return np.vstack([self.scene,np.array(extra).reshape(-1,2)])
