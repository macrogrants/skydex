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
  self.q=q;n=q['file'].replace('.fits','');self.meta=json.loads((R/'cutouts'/f'{n}.json').read_text());z=np.load(R/'cutouts'/f'{n}.npz');h=fits.Header.fromstring(self.meta['headers']['SCI'],sep='\n');self.w=WCS(h);self.origin=np.array(self.meta['origin']);self.shift=np.array(q['registration_shift_pixels']);self.scale=q['pixel_scale'];self.z=np.load(R/'fits_v2'/f'{n}.npz');self.factor=h['PIXAR_SR']*1e12*z['AREA'];self.d=z['SCI']*self.factor-self.z['background'];self.e=z['ERR']*self.factor;dh=fits.Header.fromstring(self.meta['extensions']['DQ']['header'],sep='\n');dq=z['DQ']+dh.get('BZERO',0);self.bad=~np.isfinite(self.d)|~np.isfinite(self.e)|(self.e<=0)|(dq!=0);self.main=ImagePSF(self.z['psf'],oversampling=4);self.alt=ImagePSF(np.load(R/'fits_v2'/altq['file'].replace('.fits','.npz'))['psf'],oversampling=4);self.target=next(t for t in q['targetfit']if t['stamp']==20 and t['bgorder']==1);self.scene=np.array(self.target['scene']);self.pos=self.scene[:3];std=sigma_clipped_stats(self.d,mask=self.bad)[2];d=DAOStarFinder(8*std,fwhm=.065/self.scale)(np.where(self.bad,0,self.d));xn='xcentroid'if'xcentroid'in d.colnames else'x_centroid';yn='ycentroid'if'ycentroid'in d.colnames else'y_centroid';self.peaks=np.c_[d[xn],d[yn]]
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

frames=[]
for i,q in enumerate(qs):
 same=[j for j,v in enumerate(qs)if v['date'][:4]==q['date'][:4]];alt=qs[same[(same.index(i)+1)%len(same)]];frames.append(Frame(q,alt))
assert len(frames)==6
rows=[]
for f in frames:
 base=f.operator(f.scene);alt=f.operator(f.scene,model=f.alt);extended=f.operator(f.extended_scene());shifts=[]
 for dx,dy in [(0,0),(.15,0),(-.15,0),(0,.15),(0,-.15),(.3,0),(-.3,0),(0,.3),(0,-.3)]:
  s=f.scene.copy();s[0]+=[dx,dy];shifts.append(dict(dx=dx,dy=dy,flux=f.operator(s)['flux']))
 refs=[]
 for r in f.q['references']:
  xy=f.xy((r['ra'],r['dec']));pp=f.peaks[np.linalg.norm(f.peaks-xy,axis=1)<32];pp=pp[np.linalg.norm(pp-xy,axis=1)>2];scene=np.vstack([xy,pp]);m=f.operator(scene);a=f.operator(scene,model=f.alt);refs.append(dict(ra=r['ra'],dec=r['dec'],flux=m['flux'],altflux=a['flux'],formal=m['formal']))
 # At-target injection tests the response to an independent empirical PSF. Removing the fitted
 # target is conditional on the adopted scene; this is explicitly not a physical null test.
 p0=f.pos[0];own=f.main.evaluate(base['X'],base['Y'],1,*p0);other=f.alt.evaluate(base['X'],base['Y'],1,*p0);response=float(base['weights']@other)
 q=dict(file=f.q['file'],date=f.q['date'],time=f.q['time'],main=base['flux'],alternate_psf=alt['flux'],extended_scene=extended['flux'],n_scene=len(f.scene),n_extended_scene=len(f.extended_scene()),shifts=shifts,reference=refs,injection_alt_response=response,main_response=float(base['weights']@own));rows.append(q);print('CHECK',q['file'],q['main'],q['alternate_psf'],q['extended_scene'],q['injection_alt_response'],flush=True)
# Common witnesses, preserving non-training status from each fit.
keys=set.intersection(*[{(r['ra'],r['dec'])for r in q['reference']}for q in rows]);keys=sorted(keys);epoch=np.array([0 if q['date'].startswith('2025')else 1 for q in rows]);goodkeys=[];M=[];A=[]
for key in keys:
 r=[next(v for v in q['reference']if(v['ra'],v['dec'])==key)for q in rows]
 if all(v['flux']>0 and v['altflux']>0 and v['flux']/v['formal']>10 for v in r):goodkeys.append(key);M.append([v['flux']for v in r]);A.append([v['altflux']for v in r])
M=np.array(M);A=np.array(A);scale=np.median(M/np.median(M[:,epoch==0],axis=1)[:,None],axis=0);ascale=np.median(A/np.median(A[:,epoch==0],axis=1)[:,None],axis=0)
def summarize(fs,sc):
 vals=np.array(fs)/sc;f0=float(np.median(vals[epoch==0]));f1=float(np.median(vals[epoch==1]));return dict(flux=vals.tolist(),median2025=f0,median2026=f1,ratio=f1/f0,delta_mag=float(-2.5*np.log10(f1/f0)))
results=dict(frames=rows,witnesses=goodkeys,frame_scale=scale.tolist(),alternate_frame_scale=ascale.tolist(),variants={})
for key,sc in [('main',scale),('alternate_psf',ascale),('extended_scene',scale)]:results['variants'][key]=summarize([q[key]for q in rows],sc)
for i,s in enumerate(rows[0]['shifts']):results['variants'][f"shift_{s['dx']}_{s['dy']}"]=summarize([q['shifts'][i]['flux']for q in rows],scale)
print('WITNESSES',len(goodkeys),'VARIANTS',results['variants'],flush=True)
# Fixed celestial control centres, spatially separated by at least 1.8 arcsec.
rng=np.random.default_rng(2753);controls=[]
for _ in range(5000):
 east,north=rng.uniform(-6.5,6.5,2)
 if not 2.0<np.hypot(east,north)<6.5:continue
 if any(np.hypot(east-c[0],north-c[1])<1.8 for c in controls):continue
 sky=(ra0+east/(3600*np.cos(np.deg2rad(de0))),de0+north/3600);ok=True
 for f in frames:
  xy=f.xy(sky)
  if cKDTree(f.peaks).query(xy)[0]*f.scale<.12:ok=False;break
  x,y=np.rint(xy).astype(int);bad=f.bad[y-3:y+4,x-3:x+4]
  if bad.shape!=(7,7)or bad.mean()>.3:ok=False;break
 if ok:controls.append((east,north,*sky))
 if len(controls)>=24:break
controlrows=[];f0=results['variants']['main']['median2025']
for ix,c in enumerate(controls):
 vals=[]
 for fi,f in enumerate(frames):
  scene=f.at(c[2:]);o=f.operator(scene);X,Y=o['X'],o['Y'];w=o['weights'];named=scene[:3];red=f.alt.evaluate(X,Y,float(f.target['coeff'][1]),*named[1]);blue=f.alt.evaluate(X,Y,float(f.target['coeff'][2]),*named[2]);other=f.alt.evaluate(X,Y,1,*named[0]);base=o['flux']+float(w@(red+blue));gain=float(w@other);vals.append(dict(null=base,gain=gain))
 grid=[]
 for frac in [0,.1,.2,.3,.5,1.]:
  # Recovery of an injected constant/variable trajectory across both epochs, no added shot noise.
  fs=np.array([v['null']+v['gain']*f0*scale[i]*(1 if epoch[i]==0 else frac)for i,v in enumerate(vals)])/scale
  grid.append(dict(ratio_in=frac,median2025=float(np.median(fs[epoch==0])),median2026=float(np.median(fs[epoch==1])),ratio_out=float(np.median(fs[epoch==1])/np.median(fs[epoch==0]))))
 controlrows.append(dict(east=c[0],north=c[1],ra=c[2],dec=c[3],frame=vals,grid=grid));print('CONTROL',ix+1,'/',len(controls),flush=True)
results['controls']=controlrows;results['control_notes']='Spatially separated artificial-neighbour tests use an empirical PSF from another exposure. Existing data noise is retained; no additional source Poisson noise is added. No binomial/physical coverage confidence claim follows. Control crowding is not guaranteed identical to c5.'
for frac in [0,.1,.2,.3,.5,1.]:
 a=[next(g for g in c['grid']if g['ratio_in']==frac)['ratio_out']for c in controlrows];print('RECOVERY',frac,len(a),np.percentile(a,[0,16,50,84,100]),flush=True)
(R/'validation_f150.json').write_text(json.dumps(results,indent=2))
