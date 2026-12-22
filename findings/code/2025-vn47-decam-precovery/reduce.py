from predict import *
import hashlib,io
from scipy.ndimage import gaussian_filter,map_coordinates
def refs(fname):
 t=[x for x in fname.read_text().splitlines() if not x.startswith('#') and x.strip()]
 return pd.read_csv(io.StringIO('\n'.join(t[:1]+t[3:])),sep='\t',dtype=str).apply(pd.to_numeric,errors='coerce')
def calib(w,im,r):
 ga=refs(Path('refs')/(r.nm[:10]+'.tsv'))
 g=ga[(ga.RUWE<1.4)&(ga.Gmag>=16)&np.isfinite(ga.pmRA)]
 dt=(r.mjd-57388.5)/365.25
 ra=g.RA_ICRS+g.pmRA*dt/3600000/np.cos(np.radians(g.DE_ICRS))
 dec=g.DE_ICRS+g.pmDE*dt/3600000
 pp=w.all_world2pix(np.c_[ra,dec],0)
 st=[]
 for ((x,y),iid) in zip(pp,g.index):
  if np.hypot(x-r.x,y-r.y)>1120:continue
  xx,yy,d,rel,pk,sn,sc=cent(im,x,y,r.fw)
  if d<4 and sn>15 and .6<rel<1.45 and pk<400 and sc<6:
   st.append([x,y,xx-x,yy-y])
 st=np.array(st)
 if len(st)<4:return np.zeros(2),0,np.nan
 vals=st[:,2:]
 keep=norm(vals-np.median(vals,0))<1.
 for _ in range(2):
  center=np.median(vals[keep],axis=0);d=norm(vals-center);keep=d<max(.15,3.*np.median(d[keep]))
 y=vals[keep]
 return np.median(y,axis=0),len(y),np.sqrt(np.mean((y-np.median(y,axis=0))**2))*.263
def sigma_measure(im,w,r,offset,sky):
 x,y=w.all_world2pix(sky[None,:],0)[0]+offset
 if min(x,y,2046-x,4094-y)<12:return []
 rng=np.random.default_rng(790)
 # identical sky translations kept across nights
 a=rng.uniform(0,np.pi*2,1023);radius=np.sqrt(rng.uniform(5**2,18**2,1023))
 shifts=np.c_[np.cos(a)*radius/np.cos(np.radians(sky[1])),np.sin(a)*radius]/3600
 uv=w.all_world2pix(sky+np.vstack(([0.,0.],shifts)),0)+offset
 x0=max(int(x)-114,0);y0=max(int(y)-114,0)
 sub=im[y0:int(y)+114,x0:int(x)+114].astype(float)
 sub[~np.isfinite(sub)]=np.nanmedian(sub)
 sig=np.clip(r.fw/2.355,1.3,3.3)
 sm=gaussian_filter(sub,sig)-gaussian_filter(sub,6*sig)
 z=(sm-np.median(sm))/(1.4826*np.median(abs(sm-np.median(sm))))
 return map_coordinates(z,[uv[:,1]-y0,uv[:,0]-x0],order=1,mode='constant',cval=np.nan)
def reduce():
 out=[];scores={};patch={}
 for early in (False,True):
  d,ws=frames(early)
  b=np.load('scores.npz');st=(np.load('prediction.npz')['s'] if early else b['nominal']+b['peak']*b['delta'])
  p=positions(d,ws,st)
  sky=np.array(angles(direction(st,*setup(d)))).T
  for i,r in p.iterrows():
   w=ws[i];f=wd/(r.nm+'.fits')
   o=dict(r);o['sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
   o.update(nref=0,dx=0.,dy=0.,rms=np.nan,used=False)
   if not np.isfinite(r.dist):
    out.append(o);continue
   with fits.open(f) as h:
    im=h[1].data
    shift,n,sc=calib(w,im,r)
    # Astrometric residual of Gaia stars in detector pixels, observed minus catalog.
    ra,de=w.all_pix2world([[r.cx-shift[0],r.cy-shift[1]]],0)[0]
    scores[r.nm]=sigma_measure(im,w,r,shift,sky[i])
    pix=np.mgrid[-22:23,-22:23]
    pp=map_coordinates(im,[r.y+shift[1]+pix[0],r.x+shift[0]+pix[1]],order=1)
    patch[r.nm]=np.nan_to_num((pp-np.nanmedian(pp))/(1.4826*np.nanmedian(abs(pp-np.nanmedian(pp)))),nan=0)
   used=bool(latercut(r) and n>=5 and sc<.25)
   o.update(ra=ra,dec=de,nref=n,dx=shift[0],dy=shift[1],rms=sc,used=used)
   print(r.nm,'%.2f %.2f'%(r.sn,r.rel),n,shift.round(2),round(sc,3),used,flush=True)
   out.append(o)
 p=pd.DataFrame(out)
 p.to_csv('red.csv',index=False,float_format='%.12g')
 np.savez('stamps.npz',**patch)
 pd.DataFrame(scores).to_csv('forced.csv',index=False,float_format='%.5f')
if __name__=='__main__':reduce()
