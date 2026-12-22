"""SPHEREx image fits. Use Python 3.12, Astropy, scipy, pandas and numpy."""
import pandas as pd, numpy as np
from pathlib import Path
from astropy import log
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.spatial.distance import cdist
import warnings,sys,os
log.setLevel('ERROR')
warnings.filterwarnings('ignore',module='astropy')
RA=23.294458; DEC=30.454083
def catalog():
    cat=pd.read_csv('tmass.csv').rename(columns={'designation':'id'}).sort_values('k_m')
    t=pd.read_csv('allwise.csv').rename(columns={'designation':'id'}).sort_values('w1mpro')
    t=t[t.w1mpro<15.5]
    src=[]
    for row in pd.concat([cat,t]).itertuples():
        x=(row.ra-RA)*np.cos(np.deg2rad(DEC))*3600;y=(row.dec-DEC)*3600
        if any((x-r['x'])**2+(y-r['y'])**2<6**2 for r in src):continue
        src.append(dict(x=x,y=y,ra=row.ra,dec=row.dec,id=row.id,k=row.k_m,j=row.j_m,w1=row.w1mpro,r=np.hypot(x,y)))
    stars=pd.DataFrame(src).sort_values('r').reset_index(drop=True)
    assert stars.id[0]=='01331067+3027146'
    stars.loc[0,['ra','dec','x','y']]=[RA,DEC,0.,0.]
    b=stars.query('r<151 and k<=15.6 and j<=16.8').index
    stars['use']=stars.index.isin(b)
    return stars
def measure(row,stars,details=False):
    with fits.open(row.file,memmap=False) as f:
        h=f[1].header
        assert row.d==h['DETECTOR']
        w=WCS(h)
        x,y=w.all_world2pix(stars.ra,stars.dec,0)
        wave=WCS(h,f,key='W');wave.sip=None
        wl,bw=wave.all_pix2world(x,y,0)
        eps=f[5].data
        xy=np.c_[x+1-h['CRPIX1A'],y+1-h['CRPIX2A']]
        loc=cdist(xy,np.c_[eps['XCENTER'],eps['YCENTER']]).argmin(axis=1)
        radiance=f[1].data.astype(float); var=f[3].data.astype(float)
        # Convert MJy per sr to mJy per detector pixel
        scale=w.proj_plane_pixel_area().to_value('sr')*1e9
        flags=f[2].data.astype(int);good=(flags & ~(1<<21))==0
        good &= np.isfinite(radiance)&np.isfinite(var)&(var>0)
        X,Y=np.meshgrid(np.arange(radiance.shape[1]),np.arange(radiance.shape[0]))
        out=[];stamps=[]
        for i in stars.index[stars.use]:
            inside=(abs(x-x[i])<8.0)&(abs(y-y[i])<8.0)
            ind=np.r_[i,np.where(inside&(np.arange(len(x))!=i))[0]]
            select=(abs(X-x[i])<=4.5)&(abs(Y-y[i])<=4.5)&good
            if select.sum()<30:continue
            xp=X[select];yp=Y[select];v=radiance[select];err=np.sqrt(var[select])
            dx=xp-x[i];dy=yp-y[i];rr=np.hypot(dx,dy)
            use=np.where((np.abs(x[ind,None]-xp)<3.2).any(axis=1)&(np.abs(y[ind,None]-yp)<3.2).any(axis=1))[0]
            ind=ind[use]
            if not len(ind) or ind[0]!=i:continue
            ps=np.stack([map_coordinates(eps['EPSF'][loc[j]],[16+(yp-y[j])*5,16+(xp-x[j])*5],order=3,mode='constant')*25 for j in ind],axis=1)
            if ps[:,0].sum()<.78 or ps[:,0].max()<.09:continue
            q=dict(file=row.file,star=i,wave=wl[i],bw=bw[i],cover=ps[:,0].sum(),x=x[i],y=y[i],angle=np.degrees(np.arctan2(w.pixel_scale_matrix[1,0],w.pixel_scale_matrix[0,0])))
            for key,halfw,tilt,weighted in [('flux',4.5,True,True),('alt',3.5,False,False)]:
                keep=(abs(dx)<=halfw)&(abs(dy)<=halfw)
                if keep.sum()<16:continue
                active=ps[keep].max(0)>.07
                A=np.column_stack([ps[:,active],np.ones(len(v)),dx,dy])
                if not tilt:A=A[:,:-2]
                sig=err if weighted else np.full(len(err),np.median(err))
                B=A[keep]/sig[keep,None]
                ai=np.linalg.pinv(B)
                coeff=ai@(v[keep]/sig[keep])
                res=v-A@coeff
                q[key]=coeff[0]*scale
                if key=='flux':
                    q['stat']=np.linalg.norm(ai[0])*scale
                    q['redchi2']=((res[keep]/sig[keep])**2).sum()/max(1,len(B)-len(coeff))
                    q['peak']=ps[:,0].max()
                    q['background']=coeff[-3]
                    q['core_rms']=np.sqrt(np.mean(res[rr<1.5]**2))*scale
                    if i==0:
                        # Retain the neighbor and background subtracted stamp for position tests.
                        if details:
                            stamps.append((q,row,dx,dy,scale*(res+ps[:,0]*coeff[0]),err*scale,ps[:,0],eps['EPSF'][loc[0]].copy(),w.pixel_scale_matrix.copy()))
            out.append(q)
        return out,stamps
def run():
    stars=catalog();stars.to_csv('stars.csv',index_label='star')
    data=[];stamps=[]
    m=pd.read_csv('manifest.csv')
    for j,row in enumerate(m.itertuples()):
        if not Path(row.file).exists():continue
        try:
            obs,st=measure(row,stars,True);data.extend(obs);stamps.extend(st)
        except Exception as e:print(row.file,repr(e),flush=True)
        if j%30==0:print(j,len(data),len(stamps),flush=True)
    pd.DataFrame(data).merge(m.drop(columns='url')).to_csv('flux.csv',index=False,float_format='%.9g')
    np.savez_compressed('residuals.npz',**{s[0]['file'].split('/')[-1].split('.')[0]:np.r_[s[-1].ravel(),s[-2].ravel(),np.array(s[2:7]).ravel()] for s in stamps})
if __name__=='__main__':run()
