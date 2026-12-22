"""Independent MegaCam extension. Measure only at the published-observation fit."""
import warnings
from astropy.wcs import WCS,FITSFixedWarning
from scipy.ndimage import gaussian_filter,map_coordinates
from register import *
from fit import obs,fit,init,propagate
warnings.simplefilter('ignore',FITSFixedWarning)
def predicted(y,t,site):
 tt,o=observer(np.asarray(t),[site]*len(t));v=propagate(y,tt,o)[:,0]
 return np.degrees(np.arctan2(v[:,1],v[:,0]))%360,np.degrees(np.arcsin(v[:,2]))
def centroid(im,x,y,width):
 R=12;Y,X=np.mgrid[-R:R+1,-R:R+1]
 ix=int(round(x));iy=int(round(y));s=im[iy+Y,ix+X].astype(float)
 b=np.nanmedian(s[X*X+Y*Y>9**2]);sd=np.nanmedian(np.abs(s-b))*1.4826
 def resid(z):
  xx,yy,sig,h,b=z
  return (s-b-h*np.exp(-((X-xx)**2+(Y-yy)**2)/(2*sig**2))).ravel()
 z=least_squares(resid,[x-ix,y-iy,width,max(1,np.nanmax(s[R-2:R+3,R-2:R+3])-b),b],bounds=([-6,-6,.6,0,-np.inf],[6,6,6,np.inf,np.inf]),max_nfev=50).x
 return np.r_[z[:2]+[ix-x,iy-y],z[2],z[3]/sd,np.std(resid(z))/sd]
from plate import refit,rawgaia
def cal(r,g,w,im,x0,y0):
 a,d=catalog(r,g)
 x,y=w.all_world2pix(a,d,0,quiet=True)
 return refit(im,x,y,x0,y0,centroid)
def scores(im,w,ra,dec,shift,psf,lin):
 rng=np.random.default_rng(11574)
 a=rng.uniform(0,np.pi*2,1023);rho=np.sqrt(rng.uniform(6**2,30**2,1023))
 dx=np.r_[0,rho*np.cos(a)]/3600/np.cos(np.radians(dec));dy=np.r_[0,rho*np.sin(a)]/3600
 x,y=w.all_world2pix(ra+dx,dec+dy,0);delta=np.c_[x-x[0],y-y[0]]@lin+shift;x+=delta[:,0];y+=delta[:,1]
 x0,y0=round(x[0]),round(y[0])
 R=195;u=max(x0-R,0);v=max(y0-R,0)
 patch=im[v:y0+R,u:x0+R].astype(float)
 clean=np.isfinite(patch)&(patch>0)&(patch<60000)
 patch[~clean]=np.nanmedian(patch[clean])
 sig=psf
 S=gaussian_filter(patch,sig)-gaussian_filter(patch,5*sig)
 S-=np.nanmedian(S);S/=1.4826*np.nanmedian(np.abs(S))
 S[gaussian_filter(clean.astype(float),sig)<.98]=np.nan
 z=map_coordinates(S,[y-v,x-u],order=1,mode='constant',cval=np.nan)
 edge=np.minimum.reduce([x,y,im.shape[1]-x,im.shape[0]-y]);z[edge<14]=np.nan
 return z
def collect():
 y=init(pd.read_csv('elements.csv').iloc[0]);d=obs(Path('official.txt').read_text())
 y=fit(y,d)[0];m=[];frames={}
 for p in sorted(Path('additional').glob('*p.fits')):
  with fits.open(p) as h:
   a=next(a for a in h if a.data is not None)
   z=a.header;t=z['MJD-OBS']+z['EXPTIME']/172800
   m.append([p.stem,t,z['EXPTIME'],int(z['DATE-OBS'][:4])]);frames[p.stem]=p
 f=pd.DataFrame(m,columns=['image','t','exptime','year'])
 f['ra'],f['dec']=predicted(y,f.t,'568')
 refs={yr:rawgaia(yr) for yr in f.year.unique()}
 rows=[];sc={}
 for r in f.itertuples():
  try:
   with fits.open(frames[r.image]) as h:
    for ix,z in enumerate(h):
     if z.data is None:continue
     w=WCS(z.header);im=z.data
     x0,y0=w.all_world2pix([[r.ra,r.dec]],0)[0]
     if min(x0,y0,im.shape[1]-x0,im.shape[0]-y0)<14:continue
     a,b,psf,nref,rms,lin=cal(r,refs[r.year],w,im,x0,y0)
     x,y=a+[x0,y0]
     if min(x,y,im.shape[1]-x,im.shape[0]-y)<14:raise ValueError("target falls outside calibrated frame")
     p=centroid(im,x,y,psf)
     ra,de=w.all_pix2world([np.linalg.solve(np.eye(2)+lin.T,p[:2])+[x0,y0]],0)[0]
     dr,dd=(ra-r.ra)*3600*np.cos(np.radians(de)),(de-r.dec)*3600.
     score=scores(im,w,r.ra,r.dec,a,psf,lin)
     row=[r.image,ix,x,y,nref,rms,psf,*a,*b,p[2]/psf,p[3],p[4],dr,dd,ra,de,score[0]]
     sc[r.image]=score;rows.append(row)
     print(r.image,r.year,nref,np.round(row[5:16],3),round(score[0],2),flush=True)
     break
  except Exception as e:print('skip',repr(e),flush=True)
 out=pd.DataFrame(rows,columns='image HDU x y nref rms width dx dy medx medy ratio peak chi east north ra_obs dec_obs z'.split())
 f.merge(out,how='left').to_csv('megacam.csv',float_format='%.10f',index=False)
 pd.DataFrame(sc).to_csv('megacontrols.csv',float_format='%.4f',index=False)
if __name__=='__main__':collect()
