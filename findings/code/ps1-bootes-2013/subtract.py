"""PS1 image subtraction for the Boötes candidate. See verify.py for usage.
All inputs are public. The two selections reuse exposures.
"""
from pathlib import Path
from dataclasses import dataclass
import warnings,itertools
import numpy as np,pandas as pd
from scipy.ndimage import map_coordinates,shift,gaussian_filter
from scipy.signal import fftconvolve,convolve2d
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from astropy.wcs import WCS,FITSFixedWarning
from astropy.io import fits
from astropy.stats import mad_std,sigma_clip
from astropy.time import Time
warnings.filterwarnings('ignore',category=FITSFixedWarning)
# Calibration radius 7 pixels. Match within radius 5.5 px after convolution.
R=7;S=14
yy,xx=np.mgrid[-S:S+1,-S:S+1]; r=np.hypot(xx,yy)
stamp=np.s_[S-R:S+R+1,S-R:S+R+1]
dy,dx=np.mgrid[-10:11,-10:11];dist=np.hypot(dy,dx)
rcore=dist<=6; aper=dist<=R;sky=(dist>8)&(dist<=10)
def patches(im,x,y,n):
 i,j=np.mgrid[-n:n+1,-n:n+1]
 return map_coordinates(im,[np.asarray(y)[:,None,None]+i,np.asarray(x)[:,None,None]+j],order=1,cval=np.nan,prefilter=False)
def mag(flux):return 22.5-2.5*np.log10(flux) if flux>0 else np.nan
def flux(m):return 10**((22.5-m)/2.5)
def clip(z):
 return np.asarray(sigma_clip(z,sigma=3,maxiters=4,stdfunc='mad_std').filled(np.nan),dtype=float)
def clipmed(a):
 a=clip(a);return np.nanmedian(a),mad_std(a,ignore_nan=True),np.isfinite(a).sum()
def getmask(p,k,a,d):
 # The cutout server returns NaNs for unflagged pixels in some mask cutouts.
 # Read the lossless integer masks, not the floating-point mask cutouts.
 f=p/'fullmask'/k.replace('.fits','.mask.fits')
 if not f.is_file():return None
 with fits.open(f) as hd:
  h=hd[1] if len(hd)>1 else hd[0];w=WCS(h.header)
  x,y=map(float,w.all_world2pix(a,d,0));i,j=round(x),round(y)
  v=h.section[j-24:j+25,i-24:i+25].copy()
  if v.shape!=(49,49)or v.dtype.kind not in 'ui':raise ValueError(f)
  ys,xs=np.mgrid[j-24:j+25,i-24:i+25];rad=np.hypot(xs-x,ys-y)
  return dict(mask0=int(v[24,24]),flagged6=int(np.count_nonzero(v[rad<=6])),flagged7=int(np.count_nonzero(v[rad<=7])),bits7=int(np.bitwise_or.reduce(v[rad<=7])),nearest_flag_pix=np.min(rad[v!=0]) if np.any(v!=0) else 24.)
def wtcheck(p,k,a,d):
 f=p/'pix328'/k.replace('.fits','.wt.fits')
 if not f.exists():return {}
 w,h=fits.getdata(f,header=True);x,y=WCS(h).all_world2pix(a,d,0)
 s,t=np.indices(w.shape);val=w[np.hypot(t-x,s-y)<=7]
 return dict(var_ok=int(np.sum(np.isfinite(val)&(val>0))),var_pix=int(len(val)))
def starpixels(im,w,cat,b):
 t=cat.copy();t['x'],t['y']=w.all_world2pix(t.ramean,t.decmean,0)
 t=t[t.x.between(17,im.shape[1]-17)&t.y.between(17,im.shape[0]-17)].reset_index(drop=True)
 t['sep']=cKDTree(t[['x','y']]).query(t[['x','y']],k=2)[0][:,1]
 t['m']=t[b+'meanpsfmag'];t['sig']=t[b+'meanpsfmagerr']
 t['dc']=(t.rmeanpsfmag-t.rmeankronmag).abs();t['di']=(t.imeanpsfmag-t.imeankronmag).abs()
 s=t[(t.nstackdetections>=3)&(t.ndetections>=20)&t.m.between(15,20.05)&t.sig.between(.00001,.09)&((t.dc<.11)|(t.di<.11))&(t.sep>18)&(t[b+'meanpsfmagnpt']>=3)].sort_values('m').copy()
 pts=patches(im,s.x,s.y,10);ok=np.isfinite(pts).all((1,2));s=s[ok].copy();pts=pts[ok]
 z=np.where(rcore,np.maximum(pts-np.median(pts[:,sky],axis=1)[:,None,None],0.),0.)
 norm=z.sum((1,2)).clip(min=.01)
 s['ux']=(dx*z).sum((1,2))/norm;s['uy']=(dy*z).sum((1,2))/norm
 s=s[np.hypot(s.ux,s.uy)<1.25].copy()
 pts=patches(im,s.x+s.ux,s.y+s.uy,10)
 pts-=np.median(pts[:,sky],axis=1)[:,None,None]
 s['flux']=pts[:,aper].sum(1)
 s['scale']=s.flux/flux(s.m)
 ok=(np.isfinite(pts).all((1,2)))&(s.scale>0)&(abs(s.scale-s.scale.median())<.45*s.scale.median())
 s=s[ok].copy();pts=pts[ok]
 if len(s)<3:raise ValueError('Fewer than three clean calibration stars')
 # Second-brightest star held back to test a separately measured PSF.
 keep=np.arange(len(s))!=1 if len(s)>=6 else np.ones(len(s),bool)
 ind=np.flatnonzero(keep)[:12]
 prof=np.median(pts[ind]/s.flux.to_numpy()[ind,None,None],axis=0)
 prof=gaussian_filter(prof,.42);prof[~aper]=0.;prof/=prof.sum()
 fit=prof[aper]-prof[aper].mean();fit/=fit@fit
 s['psf']=pts[:,aper]@fit
 s['zp']=s.m+2.5*np.log10(s.psf.clip(lower=.01))
 zp,scatter,n=clipmed(s.zp[keep].to_numpy())
 if not np.isfinite(zp)or n<3:raise ValueError('Insufficient calibration')
 scale=10**(.4*(zp-22.5))
 out=np.zeros(r.shape);out[S-10:S+11,S-10:S+11]=prof
 inj=np.zeros_like(out)
 if not keep[1]:
  inj[S-10:S+11,S-10:S+11]=np.where(aper,pts[1],0.)/(scale*flux(s.m.iloc[1]))
 else:inj[:]=np.nan
 s['in_psf']=False;s.loc[s.index[ind],'in_psf']=True;s['held_out']=~keep
 return out,inj,dict(zp=zp,scale=scale,cal_scatter=scatter,ncal=n,npsf=len(ind),ox=s.ux[keep].median(),oy=s.uy[keep].median()),s,t
@dataclass
class Frame:
 rec:dict
 images:np.ndarray
 psf:np.ndarray
 test:np.ndarray
 stars:pd.DataFrame
def load_frame(p,rec,catalog,a,d,size=1216):
 k=rec['path'];im,h=fits.getdata(p/('warps'+str(size))/k,header=True)
 w=WCS(h);x,y=map(float,w.all_world2pix(a,d,0));b=h['FPA.FILTER'][0]
 assert b==rec['band'] and abs(x-rec['x']-(size-328)/2)<.02 and abs(y-rec['y']-(size-328)/2)<.02
 epoch=Time(h['MJD-OBS']+.5*h['EXPTIME']/86400,format='mjd',scale=h['TIMESYS'].lower()).utc
 assert abs(epoch.jd-rec['mid'])*86400<.05
 prof,inj,ss,s,t=starpixels(im,w,catalog,b)
 # Omit comparison apertures within 20 pixels of any comparison source.
 margin=34+max(0,(size-1216)//2)
 gy,gx=np.mgrid[margin:im.shape[0]-margin:32,margin:im.shape[1]-margin:32]
 xy=np.column_stack([gx.ravel()+x-round(x),gy.ravel()+y-round(y)])
 near=cKDTree(np.r_[t[['x','y']].to_numpy(),[[x,y]]]).query(xy)[0]
 xy=np.r_[[[x,y]],xy[near>=20]];xy[:,0]+=ss['ox'];xy[:,1]+=ss['oy']
 images=patches(im.astype(float),*xy.T,S)/ss['scale']
 reg=prof[r<=7];basis=reg-reg.mean();basis/=basis@basis
 vals=images[:,r<=7]@basis
 blank=vals[1:][np.isfinite(vals[1:])]
 sky,noise,nblank=clipmed(blank)
 signal=vals[0]-sky; rec.update(ss)
 rec.update(nblank=nblank,one_flux=signal,one_noise=noise,one_snr=signal/noise,one_mag=mag(signal),one_limit=mag(5*noise))
 return Frame(rec,images,prof,inj,s.assign(path=k))
def conv(x,y):
 return fftconvolve(x,y,mode='same')
def delta(f,g,label):
 # Equivalent linear estimator. Cross-convolve each image with the other
 # exposure's PSF. Fit a constant and the matched PSF. The adjoint filters
 # evaluate the identical statistic for all comparison apertures.
 assert f.rec['band']==g.rec['band'] and len(f.images)==len(g.images)
 a,b=f.images,g.images;P=f.psf;Q=g.psf
 model=conv(P,Q)
 valid=(r<=5.5)
 for frame,kernel in ((a,Q),(b,P)):
  z=convolve2d(~np.isfinite(frame[0]),(kernel[stamp]!=0).astype(float),mode='same')
  valid&=(z==0)
 if valid.sum()<32:raise ValueError('Insufficient cross-convolved core pixels')
 U=model[valid];U=U-U.mean()
 weight=np.zeros_like(model);weight[valid]=U/(U@U)
 F=conv(weight,Q[::-1,::-1]);G=conv(weight,P[::-1,::-1])
 def project(x,w):
  sel=abs(w)>1.e-11
  return x[:,sel]@w[sel]
 fluxes=project(a,F)-project(b,G)
 av=conv(np.nan_to_num(a[0],nan=0.),Q)
 bv=conv(np.nan_to_num(b[0],nan=0.),P)
 direct=((av-bv)*weight).sum()
 assert abs(direct-fluxes[0])<1.e-5 and np.isfinite(fluxes[0])
 field=fluxes[1:][np.isfinite(fluxes[1:])]
 if len(field)<40:raise ValueError('Few comparison apertures')
 bg=np.median(field);noise=mad_std(field)
 signal=fluxes[0]-bg
 # Independent PSF injection, calibrated without using this star.
 test=project(f.test[None],F)[0]
 inj=(field-bg+flux(20.)*test)/flux(20.)
 diff=av-bv;diff-=np.median(diff[valid]-signal*model[valid])
 def residual(params):
  i,j,z,c=params
  return (diff[valid]-z*shift(model,(j,i),order=3)[valid]-c)
 opt=least_squares(residual,[0.,0.,signal,0.],bounds=([-3,-3,-np.inf,-np.inf],[3,3,np.inf,np.inf]))
 i,j,zz,_=opt.x
 corr=np.corrcoef(diff[valid],model[valid])[0,1]
 rec=dict(pair=label,band=f.rec['band'],image=f.rec['path'],reference=g.rec['path'],phase=f.rec['phase'],refphase=g.rec['phase'],epoch=f.rec['epoch'],refepoch=g.rec['epoch'],image_id=f.rec['id'],catmag=f.rec['mag'],npix=valid.sum(),blank_n=len(field),sky_shift_nmgy=bg,diff_nmgy=signal,noise_nmgy=noise,snr_blank=signal/noise,mag=mag(signal),limit5=mag(5*noise),dx_pix=i,dy_pix=j,offset_as=.25*np.hypot(i,j),corr=corr,control_max=(field.max()-bg)/noise,control_min=(field.min()-bg)/noise,control_ge=int((field>=fluxes[0]).sum()),injected_ratio=np.median(inj),injected_scatter=mad_std(inj))
 return rec,np.stack([av,bv,diff,model,weight]),(field-bg)/noise
def run(p,selection,size=1216,variance=True):
 selected=pd.read_csv(selection)
 cat=pd.read_csv(p/'calref.csv')
 rows=[];frames={};stars=[];pairs=[];stamps={};sn=[]
 a,d=None,None
 for entry in selected.sort_values('mid').to_dict('records'):
  rec={k:entry[k]for k in ['epoch','band','mid','path','id','phase','x','y','q','mag','err']}
  path=rec['path'];h=fits.getheader(p/'warps328'/path)
  aa,dd=map(float,WCS(h).all_pix2world(rec['x'],rec['y'],0))
  if a is None:a,d=aa,dd;print('Center',a,d)
  assert abs(aa-a)+abs(dd-d)<.000001
  rec['ra']=a;rec['dec']=d
  mask=getmask(p,path,a,d);rec.update(mask or {})
  rec.update(wtcheck(p,path,a,d));rows.append(rec)
  if mask is None:rec['decision']='missing mask';continue
  if mask['flagged7']>0:rec['decision']='masked';continue
  if rec['q']<.9999:rec['decision']='incomplete';continue
  if variance and 'var_ok' not in rec:rec['decision']='missing variance';continue
  if rec.get('var_ok',1)!=rec.get('var_pix',1):rec['decision']='no variance';continue
  if not(p/('warps'+str(size))/path).exists():rec['decision']='no large cutout';continue
  try:f=load_frame(p,rec,cat,a,d,size)
  except ValueError as e:rec['decision']=str(e);continue
  rec['decision']='measured';frames[path]=f
  stars.append(f.stars)
 t=pd.DataFrame(rows)
 if not stars:raise ValueError('No suitable exposures')
 for b in 'grizy':
  v=[f for f in frames.values()if f.rec['band']==b]
  before=[f for f in v if f.rec['phase']=='before']
  after=[f for f in v if f.rec['phase']=='after']
  during=[f for f in v if f.rec['phase']=='during']
  for a1,a2,kind in [(during,before+after,'event'),(after,before,'baseline')]:
   for f,g in itertools.product(a1,a2):
    try:r0,st,noise=delta(f,g,kind)
    except ValueError as e:print('dropped',f.rec['path'],g.rec['path'],e);continue
    key='p%03d'%len(pairs);r0['name']=key
    pairs.append(r0);stamps[key]=st;sn.append(pd.DataFrame(dict(name=key,control=range(1,len(noise)+1),snr=noise)))
 u=pd.DataFrame(pairs)
 if u.empty:raise ValueError("No image pairs")
 return t,u
