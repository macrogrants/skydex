"""Fixed-sky differential photometry of LCO and ZTF science cutouts."""
import numpy as np
import pandas as pd
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS,FITSFixedWarning
from scipy.ndimage import map_coordinates,gaussian_filter

import warnings,sys
warnings.filterwarnings('ignore',category=FITSFixedWarning)
warnings.filterwarnings('ignore',category=RuntimeWarning)
a,d=23.294458,30.454083
cs=np.cos(np.radians(d))
def sources():
    t=pd.read_csv('controls.csv',dtype={'source_id':str})
    use=t.phot_g_mean_mag.between(15,19.7) & t.phot_variable_flag.ne('VARIABLE')
    s=t[use].sort_values('phot_g_mean_mag').copy()
    x=(s.ra-a)*3600*cs;y=(s.dec-d)*3600
    xy=[(0,0)]
    for xx,yy in zip(x,y):
        if max(abs(xx),abs(yy))>78 or np.linalg.norm(np.array(xy)-[xx,yy],axis=1).min()<7:continue
        xy.append((xx,yy))
    return np.array(xy)
def frames():
    for archive in ['ztf','lco']:
        for f in sorted(Path('raw',archive).glob('*.fits')):
            try:
                h=fits.getheader(f)
                band='r' if archive=='ztf' else h['FILTER'][0]
                date=(h.get('OBSJD') if archive=='ztf' else None)
                day=h['DATE-OBS'][:10] if archive=='lco' else (pd.Timestamp('2000-01-01 12:00:00')+pd.Timedelta(days=date-2451545)).strftime('%Y-%m-%d')
                seeing=float(h['SEEING']*1.012 if archive=='ztf' else h['L1FWHM'])
                yield f,dict(id=f.stem,archive=archive,band=band,day=day,year=day[:4],seeing=seeing,inst=h.get('INSTRUME','ztf') if archive=='lco' else str(h['FIELDID']),exptime=h['EXPTIME'])
            except Exception as e:print('header',f,e,flush=True)
def stamps(f,xy,fwhm,sz=10,step=.5):
    data,h=fits.getdata(f,header=True)
    w=WCS(h)
    scale=np.mean([x.value*3600 for x in w.proj_plane_pixel_scales()])
    x,y=w.all_world2pix(a+xy[:,0]/cs/3600,d+xy[:,1]/3600,0)
    cx,cy=w.all_world2pix([a+1/3600/cs,a],[d,d+1/3600],0)
    v=(cx-x[0],cy-y[0])
    i=np.arange(-sz,sz+step/2,step)
    u,vv=np.meshgrid(i,i)
    r=np.hypot(u,vv)
    valid=np.isfinite(data)
    fill=np.nanmedian(data)
    data=np.where(valid,data,fill).astype('f8')
    sigma=np.sqrt(max(0,fwhm[1]**2-fwhm[0]**2))/2.355/scale
    if sigma>.1:data=gaussian_filter(data,sigma)
    def cut(dx,dy):
        px=x[:,None,None]+v[0][0]*(u+dx)+v[0][1]*(vv+dy)
        py=y[:,None,None]+v[1][0]*(u+dx)+v[1][1]*(vv+dy)
        z=map_coordinates(data,[py,px],order=3,cval=np.nan)
        z[map_coordinates(valid.astype('i1'),[py,px],order=0,cval=0)==0]=np.nan
        return z
    def centered(z):
        b=np.nanmedian(z[:,(r>6)&(r<9)],axis=1)
        return z-b[:,None,None]
    z=centered(cut(0,0))
    w=z*np.exp(-.5*(r/2.5)**2)
    def cen(k):
        off=np.nansum(w*k,axis=(1,2))/np.nansum(w,axis=(1,2))
        return off*1.5
    dx,dy=cen(u),cen(vv)
    keep=(np.arange(len(x))>0)&(np.hypot(dx,dy)<1.6)
    dx,dy=np.nanmedian(dx[keep]),np.nanmedian(dy[keep])
    if not np.isfinite(dx+dy):dx=dy=0.
    z=centered(cut(dx,dy))
    z[~np.isfinite(z[:,r<7]).all(1)]=np.nan
    return z,dx,dy,r
def fit(scale=4.2):
    xy=sources()
    rows=[];images=[]
    for f,row in frames():
        if not 1<=row['seeing']<=scale: continue
        try:
            z,dx,dy,r=stamps(f,xy,(row['seeing'],scale))
            row.update(dx=dx,dy=dy)
            rows.append(row);images.append(z)
        except Exception as e:print(f,'error',e,flush=True)
    t=pd.DataFrame(rows)
    t['series']=t.archive+'_'+t.band
    pd.DataFrame(xy,columns=['east','north']).to_csv('results/positions.csv',index=False,float_format='%.6f')
    images=np.array(images)

    for width,lab in [(2.0,'main'),(1.1,'small'),(3.5,'wide')]:
        w=np.exp(-.5*(r/width)**2)*(r<6)
        amps=np.nansum(images*w[None,None,:,:],axis=(2,3))
        m=-2.5*np.log10(np.where(amps>0,amps,np.nan))
        for j in range(m.shape[1]): t[lab+str(j)]=m[:,j]
    t.to_csv('apertures.csv',index=False,float_format='%.8f')
    pix=images[:,0,8:33:2,8:33:2].reshape(len(t),-1)
    pd.DataFrame(pix,index=t.id).to_csv('pixels.csv',float_format='%.6g')
if __name__=='__main__':
    Path('results').mkdir(exist_ok=True)
    fit()
