"""Native F150W pilot: empirical ePSF, simultaneous fixed-position scene, witnesses.
Not a final physical classification or calibrated confidence interval.
"""
import sys,json,csv,warnings,time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS
from astropy.nddata import NDData,StdDevUncertainty
from astropy.table import Table
from astropy.stats import sigma_clipped_stats,SigmaClip
from photutils.background import Background2D,MedianBackground
from photutils.detection import DAOStarFinder
from photutils.psf import EPSFBuilder,extract_stars,ImagePSF
from photutils.aperture import CircularAperture,aperture_photometry
warnings.filterwarnings('ignore');R=Path(__file__).parent
coords=np.array([[13.8001418,-37.7346935],[13.8003166,-37.7348382],[13.800268,-37.7345058]])
cat=list(csv.DictReader((R/'reference_catalogues/dolphot-c5-2379.csv').open()))
cat=[v for v in cat if int(v['type'])==1 and float(v['snr'])>30 and float(v['crowd'])<.1 and abs(float(v['sharp']))<.1 and int(v['ACS_F814W_flag'])==0 and float(v['ACS_F814W_AB'])<24]
radec=np.array([[float(v['ra']),float(v['dec'])]for v in cat])

def run(path):
 name=path.stem;out=R/'fits_long_v3'/f'{name}.json';out.parent.mkdir(exist_ok=True)
 if out.exists():return json.loads(out.read_text())
 t0=time.time();info=json.loads(path.with_suffix('.json').read_text());z=np.load(path);h=fits.Header.fromstring(info['headers']['SCI'],sep='\n');w=WCS(h);origin=np.array(info['origin']);scale=np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600
 area=z['AREA']if 'AREA'in z.files else np.ones_like(z['SCI']);factor=h['PIXAR_SR']*1e12*area;d=z['SCI']*factor;err=z['ERR']*factor;dqh=fits.Header.fromstring(info['extensions']['DQ']['header'],sep='\n');dq=(z['DQ']*dqh.get('BSCALE',1)+dqh.get('BZERO',0)).astype(np.int64);bad=~np.isfinite(d)|~np.isfinite(err)|(err<=0)|(dq!=0)|~np.isfinite(area)|(area<=0)
 bg=Background2D(np.where(bad,0,d),box_size=48,filter_size=3,mask=bad,sigma_clip=SigmaClip(sigma=3),bkg_estimator=MedianBackground(),exclude_percentile=75).background
 ds=d-bg;med,mm,sig=sigma_clipped_stats(ds,mask=bad,sigma=3)
 det=DAOStarFinder(threshold=8*sig,fwhm=({'F150W':.065,'F277W':.10,'F300M':.11,'F360M':.13}[info['filter']])/scale)(np.where(bad,0,ds));xn='xcentroid'if'xcentroid'in det.colnames else'x_centroid';yn='ycentroid'if'ycentroid'in det.colnames else'y_centroid';peaks=np.c_[det[xn],det[yn]];tree=cKDTree(peaks)
 positions=np.array(w.world_to_pixel_values(radec[:,0],radec[:,1])).T-origin;targets=np.array(w.world_to_pixel_values(coords[:,0],coords[:,1])).T-origin
 dist,idx=tree.query(positions);inside=(positions.min(axis=1)>18)&(positions[:,0]<d.shape[1]-18)&(positions[:,1]<d.shape[0]-18)&(np.min(np.linalg.norm(positions[:,None,:]-targets[None,:,:],axis=2),axis=1)*scale>.5)
 good=inside&(dist*scale<.12);delta=peaks[idx]-positions
 for _ in range(5):
  shift=np.median(delta[good],axis=0);rr=np.linalg.norm(delta-shift,axis=1)*scale;good=inside&(dist*scale<.12)&(rr<.025)
 shift=np.median(delta[good],axis=0);targets+=shift;positions+=shift
 # Training stars exclude c5/near neighbours and every HST witness. Separate held-out validation.
 nn=tree.query(peaks,k=2)[0][:,1];targetsep=np.min(np.linalg.norm(peaks[:,None,:]-targets[None,:,:],axis=2),axis=1);witnesssep=np.min(np.linalg.norm(peaks[:,None,:]-positions[good][::2][None,:,:],axis=2),axis=1)
 sel=(nn>12)&(targetsep>32)&(witnesssep>10)&(peaks.min(axis=1)>16)&(peaks[:,0]<d.shape[1]-16)&(peaks[:,1]<d.shape[0]-16)
 print('diagnostics',name,'badfrac',bad.mean(),'detections',len(peaks),'isolated',int(sel.sum()),flush=True);options=[]
 for i in np.where(sel)[0]:
  x,y=map(lambda a:int(round(a)),peaks[i]);sl=np.s_[y-12:y+13,x-12:x+13]
  if bad[y-3:y+4,x-3:x+4].mean()>.15 or bad[sl].mean()>.15:continue
  core=np.s_[y-3:y+4,x-3:x+4];goodcore=~bad[core];sn=np.sum(ds[core][goodcore])/np.sqrt(np.sum(err[core][goodcore]**2))
  if not np.isfinite(sn) or sn<40:continue
  options.append((sn,i))
 options=sorted(options,reverse=True)[:40];psel=np.array([v[1]for v in options]);print('PSF training',name,len(options),'refs',good.sum(),flush=True)
 if len(options)<6:raise RuntimeError('Fewer than six isolated PSF training stars')
 nd=NDData(ds,mask=bad,uncertainty=StdDevUncertainty(err));stars=extract_stars(nd,Table({'x':peaks[psel,0],'y':peaks[psel,1]}),size=25)
 cache=R/'fits'/f'{name}.npz'
 if cache.exists():
  pd=np.load(cache)['psf'];integral=float(pd.sum()/16);pd=pd/integral
 else:
  builder=EPSFBuilder(oversampling=4,maxiters=4,refinement_iters=1,progress_bar=False)
  epsf,fitted=builder(stars);pd=np.array(epsf.data);integral=float(pd.sum()/16);pd/=integral
 psf=ImagePSF(pd,oversampling=4);np.savez_compressed(out.with_suffix('.npz'),psf=pd,background=bg,training=peaks[psel],target_pixels=targets)
 def image(xy,X,Y):return psf.evaluate(X,Y,1,float(xy[0]),float(xy[1]))
 def fit_scene(center,scene=None,stamp=20,bgorder=1,shiftxy=(0,0)):
  x,y=center;xx0=max(0,int(round(x))-stamp);xx1=min(d.shape[1],int(round(x))+stamp+1);yy0=max(0,int(round(y))-stamp);yy1=min(d.shape[0],int(round(y))+stamp+1)
  if scene is not None:
   named=np.asarray(scene)[:3]
   xx0=max(0,min(xx0,int(np.floor(named[:,0].min()))-12));xx1=min(d.shape[1],max(xx1,int(np.ceil(named[:,0].max()))+13))
   yy0=max(0,min(yy0,int(np.floor(named[:,1].min()))-12));yy1=min(d.shape[0],max(yy1,int(np.ceil(named[:,1].max()))+13))
  Y,X=np.mgrid[yy0:yy1,xx0:xx1];ok=~bad[yy0:yy1,xx0:xx1];Xv=X[ok];Yv=Y[ok];vals=ds[yy0:yy1,xx0:xx1][ok];ee=err[yy0:yy1,xx0:xx1][ok]
  if scene is None:
   pp=peaks[np.linalg.norm(peaks-center,axis=1)<stamp+12];pp=pp[np.linalg.norm(pp-center,axis=1)>2];scene=np.vstack([center,pp])
  scene=np.asarray(scene)+np.asarray(shiftxy)
  models=[image(pos,Xv,Yv)for pos in scene];models+=[np.ones(len(Xv))]
  if bgorder:models.extend([(Xv-x)/stamp,(Yv-y)/stamp])
  A=np.stack(models,axis=1);aw=A/ee[:,None];b=vals/ee;coef,_,rank,_=np.linalg.lstsq(aw,b,rcond=1e-8);cov=np.linalg.pinv(aw.T@aw);res=(A@coef-vals)/ee
  return dict(flux=float(coef[0]),formal_error=float(np.sqrt(cov[0,0])),chi2_reduced=float(np.sum(res**2)/max(1,len(vals)-rank)),n_sources=len(scene),scene=scene.tolist(),coeff=coef[:len(scene)].tolist(),offset=shiftxy)
 # Scene contains all three named sources plus other detected neighbours; jointly solved, signed flux.
 center=targets[0];pp=peaks[np.linalg.norm(peaks-center,axis=1)<35];pp=pp[np.min(np.linalg.norm(pp[:,None,:]-targets[None,:,:],axis=2),axis=1)>2];scene=np.vstack([targets,pp]);targetfits=[]
 for stamp in [14,20,28]:
  for bo in [0,1]:
   q=fit_scene(center,scene=scene,stamp=stamp,bgorder=bo);q.update(stamp=stamp,bgorder=bo);targetfits.append(q)
 # Witnesses receive identical fit, not PSF training stars. No assumptions of constant physical luminosity yet.
 refs=[]
 for j in np.where(good)[0]:
  
  if np.min(np.linalg.norm(peaks[psel]-positions[j],axis=1))<10:continue
  q=fit_scene(positions[j]);q.update(ra=float(radec[j,0]),dec=float(radec[j,1]),sep=float(np.linalg.norm(positions[j]-center)*scale));refs.append(q)
 # Reference aperture / PSF scale check with independent CRDS EE for native NRCA2/NRCA1 and F150W.
 # This remains diagnostic: source-masked annulus can remove real wings and PSF colours differ.
 aps=[]
 for j in np.where(good)[0]:
  xy=positions[j];Y,X=np.mgrid[:d.shape[0],:d.shape[1]];rr=np.hypot(X-xy[0],Y-xy[1]);ann=(rr>.4/scale)&(rr<.6/scale)&~bad
  for pk in peaks:
   if .2/scale<np.linalg.norm(pk-xy)<.8/scale:ann&=np.hypot(X-pk[0],Y-pk[1])>.15/scale
  ap=CircularAperture(xy,r=.15/scale);mask=ap.to_mask(method='exact').to_image(d.shape)
  if ann.sum()<20 or np.sum(mask[bad])>0:continue
  sky=float(np.median(ds[ann]));phot=aperture_photometry(ds,ap,error=err,mask=bad,method='exact');aps.append(dict(ra=float(radec[j,0]),dec=float(radec[j,1]),flux=float(phot['aperture_sum'][0]-sky*ap.area)))
 result=dict(file=info['file'],date=info['date'],time=info['time'],expstart=info['expstart'],expend=info['expend'],exptime=info['effexptm'],detector=info['detector'],filter=info['filter'],n_references=int(good.sum()),registration_shift_pixels=shift.tolist(),registration_RMS_mas=float(np.sqrt(np.mean(np.sum((delta[good]-shift)**2,axis=1)))*scale*1000),n_psf_training=len(options),psf_sum_before_norm=integral,psf_sum_after_norm=float(pd.sum()/16),pixel_scale=scale,area_at_target=float(area[tuple(np.rint(center[::-1]).astype(int))]),targetfit=targetfits,references=refs,reference_apertures=aps,bad_fraction=float(bad.mean()),seconds=time.time()-t0)
 out.write_text(json.dumps(result,indent=2));print('FIT',name,'target',[(q['stamp'],q['bgorder'],q['flux'],q['formal_error'],q['chi2_reduced'])for q in targetfits],'seconds',time.time()-t0,flush=True);return result
if __name__=='__main__':
 paths=sorted((R/'cutouts').glob('*.npz'))
 if len(sys.argv)>1:paths=[p for p in paths if sys.argv[1]in p.name]
 for p in paths:
  try:run(p)
  except Exception as e:
   import traceback;traceback.print_exc()
