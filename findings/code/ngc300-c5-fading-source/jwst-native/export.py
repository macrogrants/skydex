import json,csv,hashlib,warnings
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings('ignore');R=Path(__file__).parent
cal=json.loads((R/'absolute_calibration.json').read_text());v150=json.loads((R/'validation_f150.json').read_text());vlong=json.loads((R/'validation_long.json').read_text());val={q['file']:q for q in v150['frames']+vlong};frames=[];sky=[];samples=[]
for i,c in enumerate(cal):
 md='fits_v2'if c['filter']=='F150W'else'fits_long_v3';q=json.loads((R/md/c['file'].replace('.fits','.json')).read_text());meta=json.loads((R/'cutouts'/c['file'].replace('.fits','.json')).read_text());h=fits.Header.fromstring(meta['headers']['SCI'],sep='\n');w=WCS(h);origin=np.array(meta['origin']);shift=np.array(q['registration_shift_pixels']);pool=[]
 for star in c['stars']:
  if star['training']:continue
  measures=[m for m in star['measure']if m['radius_arcsec']in[.15,.2]]
  if not measures:continue
  ra,de=w.pixel_to_world_values(star['x']+origin[0]-shift[0],star['y']+origin[1]-shift[1]);sky.append([(ra-13.8001418)*np.cos(np.deg2rad(-37.7346935))*3600,(de+37.7346935)*3600]);pool.append((len(sky)-1,measures))
 samples.append(pool);frames.append(q)
# Cluster sky-identical calibration stars across exposures and filters. Training stars are excluded.
parent=np.arange(len(sky))
def root(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
for a,b in cKDTree(np.array(sky)).query_pairs(.08):
 a=root(a);b=root(b);parent[a]=b
roots=[root(i)for i in range(len(sky))];mapping={v:i for i,v in enumerate(sorted(set(roots)))};ids=np.array([mapping[v]for v in roots]);N=len(mapping);rng=np.random.default_rng(2753);B=1000;weights=rng.multinomial(N,np.full(N,1/N),size=B);factors=np.zeros((B,len(frames)))
def wmedian(x,ws):
 order=np.argsort(x);x=np.array(x)[order];ws=np.array(ws)[order]
 if ws.sum()==0:return float(np.median(x))
 return float(x[np.searchsorted(np.cumsum(ws),ws.sum()/2)])
for j,pool in enumerate(samples):
 for b in range(B):
  ss=[]
  for radius in [.15,.2]:
   x=[];ws=[]
   for idx,ms in pool:
    for m in ms:
     if m['radius_arcsec']==radius:x.append(m['psf_to_total']);ws.append(weights[b,ids[idx]])
   if x:ss.append(wmedian(x,ws))
  factors[b,j]=np.median(ss)
 factors[:,j]*=cal[j]['calibration_factor']/np.median(factors[:,j])
groups={}
for i,c in enumerate(cal):groups.setdefault((c['date'],c['filter']),[]).append(i)
out=[];variantsout={};perframe=[]
for c,q in zip(cal,frames):
 t=next(t for t in q['targetfit']if t['stamp']==20 and t['bgorder']==1);perframe.append(dict(file=c['file'],date=c['date'],time=c['time'],filter=c['filter'],finite_psf_flux=t['flux'],formal_error_finite=t['formal_error'],aperture_correction=c['calibration_factor'],flux_uJy=c['flux_corrected'],formal_error_uJy=t['formal_error']*c['calibration_factor'],n_apcorr_stars=len(c['stars']),n_psf_training=q['n_psf_training'],registration_rms_mas=q['registration_RMS_mas'],local_chi2_reduced=t['chi2_reduced']))
for (date,filt),ix in sorted(groups.items()):
 fs=np.array([cal[i]['flux_corrected']for i in ix]);raw=np.array([cal[i]['finite_psf_flux']for i in ix]);er=np.array([cal[i]['formal_error_finite']for i in ix]);draw=(raw[None,:]+rng.normal(size=(B,len(ix)))*er[None,:])*factors[:,ix];medraw=np.median(draw,axis=1);p16,p50,p84=np.percentile(medraw,[16,50,84]);v={'main':float(np.median(fs))}
 for stamp in [14,20,28]:
  for bo in [0,1]:v[f'window_{stamp}_background_{bo}']=float(np.median([next(t for t in frames[i]['targetfit']if t['stamp']==stamp and t['bgorder']==bo)['flux']*cal[i]['calibration_factor']for i in ix]))
 if filt=='F150W':
  for key in ['extended_scene','alternate_psf']:
   vv=[]
   for i in ix:
    q=val[cal[i]['file']];ratio=np.median([r['altflux']/r['flux']for r in q['reference']if r['flux']>0 and r['altflux']>0 and r['flux']/r['formal']>10]);vv.append(q[key]*cal[i]['calibration_factor']/(ratio if key=='alternate_psf'else 1))
   v[key]=float(np.median(vv))
 else:
  for key in ['extended_calibrated','alternate_calibrated']:v[key]=float(np.median([val[cal[i]['file']][key]for i in ix]))
 for k in range(len(val[cal[ix[0]]['file']]['shifts'])):
  sh=val[cal[ix[0]]['file']]['shifts'][k];v[f"shift_{sh['dx']}_{sh['dy']}"]=float(np.median([val[cal[i]['file']]['shifts'][k]['flux']*cal[i]['calibration_factor']for i in ix]))
 for radius in [.12,.15,.2,.25]:
  for held in [False,True]:
   vv=[]
   for i in ix:
    st=[s for s in cal[i]['stats']if s['radius']==radius and s['heldout_only']==held and s['n']>=3]
    if st:vv.append(cal[i]['finite_psf_flux']*st[0]['median'])
   if len(vv)==len(ix):v[f'aperture_{radius}_heldout_{held}']=float(np.median(vv))
 vv=np.array(list(v.values()));r=dict(date=date,instrument='JWST/NIRCam',filter=filt,n_exposures=len(ix),flux_uJy=float(np.median(fs)),flux_err_uJy='',conditional_bootstrap_p16_uJy=float(p16),conditional_bootstrap_p84_uJy=float(p84),frame_min_uJy=float(fs.min()),frame_max_uJy=float(fs.max()),frame_std_uJy=float(np.std(fs,ddof=1)),model_test_min_uJy=float(vv.min()),model_test_max_uJy=float(vv.max()),type='positive PSF counterpart',method='native cal simultaneous scene; empirical PSF; field-star aperture correction using CRDS EE',notes='Conditional propagation only: formal ERR plus sky-cluster bootstrap of held-out aperture calibrators. No complete Gaussian uncertainty or physical confidence interval; model ranges are sensitivity tests, not confidence bounds. Common zeropoint, chromatic PSF, residual scene errors remain. Explore 10 and 20 percent systematic floors explicitly as modelling choices, not measured errors.');out.append(r);variantsout[date+'_'+filt]=v
with (R/'jwst_native_epoch_fluxes.csv').open('w')as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
with (R/'jwst_native_perframe_fluxes.csv').open('w')as f:
 w=csv.DictWriter(f,fieldnames=list(perframe[0]));w.writeheader();w.writerows(perframe)
(R/'epoch_summary.json').write_text(json.dumps(dict(epoch=out,variants=variantsout,calibration_bootstrap_clusters=N,bootstrap_draws=B,reference='jwst_nircam_apcorr_0005.fits',warnings='Conditional/partial uncertainty propagation only, not a physical coverage guarantee.'),indent=2))
print('calibration stars clustered',N,'measurements',len(sky));print(json.dumps(out,indent=2))
# Inventory only within the five association scope, including native pixel coverage diagnostics.
inv=json.loads((R/'inventory.json').read_text());covered=[]
for q in sorted([q for q in inv if q['inside']],key=lambda q:q['expstart']):
 z=np.load(R/'cutouts'/q['file'].replace('.fits','.npz'));meta=json.loads((R/'cutouts'/q['file'].replace('.fits','.json')).read_text());x,y=np.rint(np.array(q['pixel'])-meta['origin']).astype(int);sl=np.s_[y-2:y+3,x-2:x+3];covered.append(dict(file=q['file'],filter=q['filter'],date=q['date'],time=q['time'],expstart_mjd=q['expstart'],expend_mjd=q['expend'],effective_exposure_s=q['effexptm'],detector=q['detector'],target_SCI_finite_core_5x5=int(np.isfinite(z['SCI'][sl]).sum()),target_ERR_positive_core_5x5=int((np.isfinite(z['ERR'][sl])&(z['ERR'][sl]>0)).sum()),url=q['url'],cutout_sha256=meta['cutout_sha256']))
with (R/'native_coverage_manifest.csv').open('w')as f:w=csv.DictWriter(f,fieldnames=list(covered[0]));w.writeheader();w.writerows(covered)
