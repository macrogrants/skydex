"""Register SDSS positions using Gaia DR3 stellar references."""
from pathlib import Path
import numpy as np,pandas as pd
from transforms import extract, inverse
from fit import observer
from scipy.optimize import least_squares
from astropy.io import fits
from pixels import stamp_name
def gaia(yr):
 g=pd.read_csv(f'gaia{int(yr)}.tsv',sep='\t',comment='#',dtype=str)
 g=g.iloc[2:].copy()
 g=g.apply(lambda col:pd.to_numeric(col.str.strip(),errors='coerce'))
 return g.query('RUWE < 1.4 and 15.0 < Gmag < 19.5 and -3 < Plx < 10').dropna().reset_index(drop=True)
def catalog(r,g):
 t,pos=observer([r.t],['705'])
 alpha,delta=np.radians(g.RA_ICRS),np.radians(g.DE_ICRS)
 dt=(r.t-57388.5)/365.25
 H=np.array([-np.sin(alpha),np.cos(alpha),np.zeros(len(g))])
 V=np.array([-np.sin(delta)*np.cos(alpha),-np.sin(delta)*np.sin(alpha),np.cos(delta)])
 a=g.RA_ICRS+(g.pmRA*dt-g.Plx*(pos[0]@H))/3.6e6/np.cos(delta)
 d=g.DE_ICRS+(g.pmDE*dt-g.Plx*(pos[0]@V))/3.6e6
 return a.values,d.values
Y,X=np.mgrid[-7:8,-7:8]
def centers(im,x,y):
 ix=np.rint(x).astype(int);iy=np.rint(y).astype(int)
 s=im[iy[:,None,None]+Y,ix[:,None,None]+X].astype(float)
 base=np.median(s[:,X**2+Y**2>36],axis=1)
 noise=1.4826*np.median(np.abs(s[:,X**2+Y**2>36]-base[:,None]),axis=1)
 peak=np.max(s[:,X**2+Y**2<10],axis=1)-base
 valid=(noise>0)&(peak>5*noise)&(peak<18000)
 out=[]
 for j in np.where(valid)[0]:
  def resid(z):
   xx,yy,sig,h,b=z
   return (s[j]-b-h*np.exp(-((X-xx)**2+(Y-yy)**2)/(2*sig**2))).ravel()
  z0=[x[j]-ix[j],y[j]-iy[j],1.8,peak[j],base[j]]
  z=least_squares(resid,z0,method='lm',max_nfev=40).x
  xx,yy,sig,h,b=z
  if np.hypot(xx-z0[0],yy-z0[1])>2.5 or sig<.62 or sig>3.5 or h<5*noise[j]:continue
  if np.std(resid(z))>np.hypot(2*noise[j],.04*h):continue
  out.append([j,xx-z0[0],yy-z0[1],sig,h/noise[j]])
 return np.asarray(out)
def fitstars(q,D,mask=None):
 A=np.column_stack([np.ones(len(q)),q])
 ok=np.full(len(q),True) if mask is None else mask.copy()
 fit0=np.median(D[ok],axis=0)
 ok&=np.linalg.norm(D-fit0,axis=1)<1.0
 for cut in [.7,.55,.5,.5]:
  b=np.linalg.lstsq(A[ok],D[ok],rcond=None)[0]
  err=D-A@b
  ok&=np.linalg.norm(err,axis=1)<cut
 return b[0],np.median(D[ok],axis=0),err,ok
def register(r,g,img,tf):
 a,d=catalog(r,g);x,y=inverse(tf,a,d)
 keep=(x>=9)&(x<2038)&(y>=9)&(y<1479)
 ii=np.where(keep)[0]
 cc=centers(img,x[ii],y[ii])
 i=ii[cc[:,0].astype(int)];D=cc[:,1:3]
 q=np.column_stack([x[i]-r.x,y[i]-r.y])/1000
 aff,med,e,ok=fitstars(q,D)
 # Near-systematic check with validation folds independent of detector coordinates
 rng=np.random.default_rng(1943)
 fold=rng.permutation(len(q))%5
 validation=e.copy()
 for k in range(5):
  test=fold==k
  if test.any():validation[test]=fitstars(q,D,~test)[2][test]
 B=g.iloc[i][['Source','Gmag','BP-RP']].copy()
 B['run']=r.run;B['band']=r.band;B['x']=x[i];B['y']=y[i]
 B['dx']=D[:,0];B['dy']=D[:,1];B['ok']=ok
 B['cv_x']=validation[:,0];B['cv_y']=validation[:,1];B['sig']=cc[:,3];B['snr']=cc[:,4]
 return [ok.sum(),*aff,*med,*np.median(validation,axis=0),*np.median(abs(validation),axis=0)],B
def measure():
 refs={yr:gaia(yr) for yr in [2005,2006,2007]}
 m=pd.read_csv('measure.csv')
 v=pd.read_csv('extra.csv')
 v=v[(v.run==5670)&(v.primary==1)].assign(year=2005,held=False)
 d=pd.concat([m,v],ignore_index=True)
 rows=[];stars=[]
 for r in d.itertuples():
  g=refs[r.year]
  g=g[(abs(g.RA_ICRS-(r.ra%360))<.26)&(abs(g.DE_ICRS-r.dec)<.26)].reset_index(drop=True)
  img=fits.getdata('sdss/'+stamp_name(r.run,r.band,r.cam,r.field))
  with fits.open(f'sdss/asTrans-{r.run:06d}.fit') as t:
   tf=extract(t,r.run,r.cam,r.band,r.field)
   row,B=register(r,g,img,tf)
  stars.append(B)
  print(r.run,r.band,np.round(row,3),flush=True)
  rows.append(row)
 tab=pd.DataFrame(rows,columns=['n','dx','dy','med_x','med_y','cv_x','cv_y','mad_x','mad_y'])
 d=pd.concat([d,tab],axis=1)
 d.to_csv('registration.csv',index=False,float_format='%.11f')
 pd.concat(stars)[['Source','run','band','ok','cv_x','cv_y']].to_csv('stars.csv',index=False,float_format='%.5f')
if __name__=='__main__':measure()
