from trajectory import *
from astropy.wcs import WCS
from astropy.io import fits
import json, warnings
warnings.filterwarnings('ignore')
folder=Path('ps')
from scipy.ndimage import gaussian_filter,map_coordinates
import hashlib
def stack():
 frames=[]
 for uri in sorted(folder.glob('*.url')):
  f=uri.with_suffix('.fits')
  with fits.open(f) as h:
   r=h[0].header
   frames.append(dict(site='F51',file=f.name,mjd=float(r['MJD-OBS'])+float(r['EXPTIME'])/172800,band=f.name[0],seeing=r.get('CHIP.SEEING',5.),url=uri.read_text(),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
 d=pd.DataFrame(frames)
 s=np.asarray(json.load(open('stats.json'))['combined']['state'])
 d['ra'],d['dec']=angles(direction(s,*setup(d)))
 rng=np.random.default_rng(427)
 ang=rng.uniform(-np.pi,np.pi,1023)
 rad=np.sqrt(rng.uniform(4.**2,12.**2,1023))
 xy=np.vstack([[0,0],np.c_[rad*np.sin(ang),rad*np.cos(ang)]])
 data={}
 for i,row in d.iterrows():
  with fits.open(folder/row.file) as h:
   im=h[0].data.astype(float);w=WCS(h[0].header)
   pos=w.all_world2pix(np.array([row.ra,row.dec])[None,:]+xy/3600/[np.cos(np.deg2rad(row.dec)),1],0)
   ok=np.isfinite(im)
   if ok.mean()<.55:continue
   sig=np.clip(row.seeing/2.355,1.45,4.)
   if not np.isfinite(sig):sig=2.15
   im[~ok]=np.nanmedian(im)
   z=gaussian_filter(im,sig)-gaussian_filter(im,6*sig)
   mask=gaussian_filter(ok.astype(float),sig)>.96
   z-=np.median(z[mask]);z/=1.4826*np.median(abs(z[mask]));z[~mask]=np.nan
   sc=map_coordinates(z,pos[:,::-1].T,order=1,cval=np.nan)
   if not np.isfinite(sc[0]) or np.isfinite(sc).sum()<512:continue
   data[row.file]=sc
 Z=pd.DataFrame(data)
 d['used']=d.file.isin(data)
 d.to_csv('psrecords.csv',index=False)
 Z.to_csv('pscontrols.csv',index=False,float_format='%.4f')
 print('frames',len(d),len(data))
 dates=Time(d[d.used].mjd.values,format='mjd').iso
 for yr in ['20','2010','2011','2012','2013','2014']:
  sub=Z.loc[:,[x.startswith(yr) for x in dates]].clip(-4,4)
  if sub.shape[1]==0:continue
  z=sub.mean(1)
  print(yr,sub.shape[1],len(set(x[:10] for x in dates if x.startswith(yr))),z[0],z[1:].median(),z[1:].max(),(z[1:]>=z[0]).sum(),flush=True)
if __name__=='__main__':stack()
