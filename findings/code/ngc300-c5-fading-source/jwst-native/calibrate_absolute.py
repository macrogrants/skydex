"""Finite-ePSF -> total-flux scale from isolated stars and CRDS encircled energies.
Median local sky and colour/field-dependent PSF remain systematic limitations.
"""
import json,warnings
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from astropy.io import fits
from astropy.stats import sigma_clipped_stats
from photutils.psf import ImagePSF
from photutils.detection import DAOStarFinder
from photutils.aperture import CircularAperture
warnings.filterwarnings('ignore');R=Path(__file__).parent
_ee=json.loads((R/'calibration/encircled-energy.json').read_text())['rows']
tab=np.array([(v['filter'],v['radius'],v['eefraction']) for v in _ee],dtype=[('filter','U16'),('radius','f8'),('eefraction','f8')])
files=sorted((R/'fits_v2').glob('*nrca[12]_cal.json'))+sorted((R/'fits_long_v3').glob('*.json'));results=[]
for p in files:
 q=json.loads(p.read_text());n=p.stem;info=json.loads((R/'cutouts'/f'{n}.json').read_text());z=np.load(R/'cutouts'/f'{n}.npz');cache=np.load(p.with_suffix('.npz'));h=fits.Header.fromstring(info['headers']['SCI'],sep='\n');d=z['SCI']*h['PIXAR_SR']*1e12*z['AREA']-cache['background'];e=z['ERR']*h['PIXAR_SR']*1e12*z['AREA'];dh=fits.Header.fromstring(info['extensions']['DQ']['header'],sep='\n');dq=z['DQ']+dh.get('BZERO',0);bad=~np.isfinite(d)|~np.isfinite(e)|(e<=0)|(dq!=0);scale=q['pixel_scale'];fw={'F150W':.065,'F277W':.10,'F300M':.11,'F360M':.13}[q['filter']];std=sigma_clipped_stats(d,mask=bad)[2];det=DAOStarFinder(8*std,fwhm=fw/scale)(np.where(bad,0,d));xn='xcentroid'if'xcentroid'in det.colnames else'x_centroid';yn='ycentroid'if'ycentroid'in det.colnames else'y_centroid';peaks=np.c_[det[xn],det[yn]];tree=cKDTree(peaks);nn=tree.query(peaks,k=2)[0][:,1];target=next(v for v in q['targetfit']if v['stamp']==20 and v['bgorder']==1)['scene'][0];psf=ImagePSF(cache['psf'],oversampling=4);rows=[];ee=tab[np.array([str(s).strip()==q['filter']for s in tab['filter']])];ee=ee[np.argsort(ee['radius'])]
 def enc(r):return float(np.interp(r,ee['radius'],ee['eefraction']))
 for i in np.argsort(det['flux'])[::-1]:
  xy=peaks[i];x,y=map(lambda a:int(round(a)),xy)
  if nn[i]*scale<.5 or np.linalg.norm(xy-target)*scale<1.5:continue
  if x<35 or y<35 or x>d.shape[1]-35 or y>d.shape[0]-35:continue
  # Fit isolated core plus constant and slope; fit flux can be compared with independent apertures.
  rad=max(7,int(np.ceil(.23/scale)));Y,X=np.mgrid[y-rad:y+rad+1,x-rad:x+rad+1];sl=np.s_[y-rad:y+rad+1,x-rad:x+rad+1];valid=~bad[sl];model=psf.evaluate(X,Y,1,*xy);A=np.stack([model[valid],np.ones(valid.sum()),(X[valid]-xy[0])/rad,(Y[valid]-xy[1])/rad],axis=1);aw=A/e[sl][valid,None];co,_,_,_=np.linalg.lstsq(aw,d[sl][valid]/e[sl][valid],rcond=1e-8);cov=np.linalg.pinv(aw.T@aw);f=float(co[0]);ferr=float(np.sqrt(cov[0,0]))
  if f<=0 or f/ferr<25:continue
  # A local cutout is enough for all apertures and sky masks.
  rad=int(np.ceil(1.05/scale));Y,X=np.mgrid[y-rad:y+rad+1,x-rad:x+rad+1];sl=np.s_[y-rad:y+rad+1,x-rad:x+rad+1];rr=np.hypot(X-xy[0],Y-xy[1]);ann=(rr>.6/scale)&(rr<.9/scale)&~bad[sl]
  for pk in peaks[np.linalg.norm(peaks-xy,axis=1)<1.1/scale]:
   if np.linalg.norm(pk-xy)>.2/scale:ann&=np.hypot(X-pk[0],Y-pk[1])>.17/scale
  if ann.sum()<40:continue
  sky=float(np.median(d[sl][ann]));pr=psf.evaluate(X,Y,1,*xy);measures=[]
  for radius in [.12,.15,.2,.25]:
   ap=CircularAperture((xy[0]-(x-rad),xy[1]-(y-rad)),r=radius/scale);mask=ap.to_mask(method='exact').to_image(rr.shape);missing=float(np.sum(mask[bad[sl]]*pr[bad[sl]]));modelap=float(np.sum(mask*pr))
   if missing/modelap>.02:continue
   measured=float(np.sum(mask[~bad[sl]]*(d[sl][~bad[sl]]-sky))+f*missing);effective_ee=enc(radius/scale)-(radius**2/(.9**2-.6**2))*(enc(.9/scale)-enc(.6/scale));total=measured/effective_ee;ratio=total/f
   if ratio<=0 or not np.isfinite(ratio):continue
   measures.append(dict(radius_arcsec=radius,flux_ap=measured,ee_effective=effective_ee,total_from_ap=total,psf_to_total=ratio,model_missing_fraction=missing/modelap))
  if len(measures)<2:continue
  rows.append(dict(x=float(xy[0]),y=float(xy[1]),psf_flux=f,formal_error=ferr,training=bool(np.min(np.linalg.norm(cache['training']-xy,axis=1))<2),measure=measures))
  if len(rows)>=50:break
 stats=[]
 for radius in [.12,.15,.2,.25]:
  for heldout in [False,True]:
   values=[m['psf_to_total']for v in rows if not(heldout and v['training'])for m in v['measure']if m['radius_arcsec']==radius]
   if not values:continue
   v=np.array(values);stats.append(dict(radius=radius,heldout_only=heldout,n=len(v),median=float(np.median(v)),mad=float(1.4826*np.median(abs(v-np.median(v)))),p16=float(np.percentile(v,16)),p84=float(np.percentile(v,84))))
 # Preferred 0.15/0.20 radii; all rows used for correction, held-out rows report independent check.
 preferred=[s['median']for s in stats if not s['heldout_only']and s['radius']in[.15,.2]and s['n']>=3]
 factor=float(np.median(preferred))if preferred else None
 t=next(v for v in q['targetfit']if v['stamp']==20 and v['bgorder']==1);record=dict(file=q['file'],filter=q['filter'],date=q['date'],time=q['time'],stats=stats,stars=rows,calibration_factor=factor,finite_psf_flux=t['flux'],formal_error_finite=t['formal_error'],flux_corrected=t['flux']*factor if factor else None,notes='Aperture/finite-ePSF correction, median local sky, CRDS EE. Missing-pixel correction <=2% of model aperture flux. Colour-dependent PSF and sky systematics not fully calibrated. Not a final total uncertainty.');results.append(record);print('CAL',q['file'],'raw',t['flux'],'factor',factor,'corrected',record['flux_corrected'],'stats',stats,flush=True)
(R/'absolute_calibration.json').write_text(json.dumps(results,indent=2))
