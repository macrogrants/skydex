import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage as nd
from scipy.optimize import least_squares
import sys,glob
from pathlib import Path
E,N=np.array([[226,-111],[-258,-5],[-6,-243],[-36,240],[53,240],[-30,-244]]).T
T=np.array([54039.869,54043.866,54051.079,54055.589,54065.646,54079.836]); di=np.array([48.07515,48.01299,47.89795,47.82439,47.6596,47.43310]); scale=di*149597871/206264806
# Time corrected to emission, constant offset irrelevant
t=T-(di-di[0])/173.145
ang=(t-t[0])*2*np.pi/9.5393
z=np.array([np.cos(ang),np.sin(ang)]);B=np.array([E,N])*scale
A=np.linalg.lstsq(z.T,B.T,rcond=None)[0].T/8980
step=850.; C=384; y,x=np.mgrid[-C:C+1,-C:C+1]; bc=.137
xy=B/step
def fitcen(im,x0,y0):
 ix,iy=np.rint([x0,y0]).astype(int); g=im[iy-3:iy+4,ix-3:ix+4];v,u=np.mgrid[-3:4,-3:4];g=g/g.max()
 def res(p):
  a,b,s,w,h,f=p
  return (g-h-f*np.exp(-0.5*(((u-a)/s)**2+((v-b)/w)**2))).flatten()
 p=least_squares(res,[x0-ix,y0-iy,.9,.9,.04,1],loss='soft_l1',f_scale=.05).x
 return np.array([ix,iy])+p[:2],p[2:4]
def project(h,k):
 w=WCS(h[1].header,h);im=h[1].data;dq=h[3].data;ph=h[0].header
 assert ph['PROPOSID']==10860 and ph['FILTER1']=='F606W' and ph['EXPTIME']==275
 temp=nd.gaussian_filter(np.clip(im[390:630,390:630],0,2000),1.25)
 iy,ix=np.unravel_index(temp.argmax(),temp.shape); cen,width=fitcen(im,ix+390,iy+390)
 assert (width>.55).all() and (width<1.65).all(), (cen,width)
 ra,dec=w.all_pix2world(*cen,0); mas=step/scale[k]
 # interpolate smooth inverse WCS from a 12-pixel mesh via bicubic splines
 from scipy.interpolate import RectBivariateSpline
 grid=np.arange(-C,C+1,12);u,v=np.meshgrid(grid,grid)
 X,Y=w.all_world2pix(ra+u*mas/3.6e6/np.cos(np.deg2rad(dec)),dec+v*mas/3.6e6,0,tolerance=1e-6)
 def dense(a):return RectBivariateSpline(grid,grid,a)(x[0],x[0])
 X,Y=map(dense,[X,Y]); iy,ix=np.gradient(Y);jy,jx=np.gradient(X);jac=abs(iy*jx-ix*jy)
 assert np.max(abs(np.array([X[C,C],Y[C,C]])-cen))<.001
 # ignore DQ 4096 from the sidereal pipeline: also flags the moving objects themselves
 # reject hot/bad pixels and outliers with other dithers; keep the high-SN cores
 good=((dq & (4|16|32|512|2048))==0)&np.isfinite(im)
 good[int(cen[1])-15:int(cen[1])+16,int(cen[0])-15:int(cen[0])+16]=True
 def warp(a):return nd.map_coordinates(a.astype('f'),[Y,X],order=1)
 norm=warp(good); sky=np.nanmedian(im[good]); a=warp(np.where(good,im-sky,0))/np.maximum(norm,.01)*jac
 a[norm<.7]=np.nan
 return a.astype('f'),[*cen,*width,sky,(ph['EXPSTART']+ph['EXPEND'])/2,jac[C,C]]

from views import plt,dates
from twist import loc,bins,grid,filt,mc
h=np.load('map1_200.npz');zz=h['z'];i,j=np.unravel_index(zz.argmax(),zz.shape);l,dr,nr,nt=grid(bins[-1]);rad=l+(i+.5)*dr;phase=j*2*np.pi/nt
fig,aa=plt.subplots(2,8,figsize=(15,4.1),layout='constrained')
for row,k in enumerate([1,4]):
 X,Y=loc(k,rad,phase,1);fs=sorted(glob.glob('j9qs%02d*flt.fits'%(k+6)));print('visit',k,rad*step,phase)
 data=[]
 for m,f in enumerate(fs):
  with fits.open(f) as h:a,meta=project(h,k)
  data.append(a);px,py=np.round([C+X,C+Y]).astype(int);ax=aa[row,m];stamp=a[py-22:py+23,px-22:px+23];ax.imshow(stamp,origin='lower',vmin=-5,vmax=27,cmap='magma');ax.invert_xaxis();ax.set_axis_off();ax.set_title(f[:9],fontsize=10)
  ax.add_patch(plt.Circle((22+X+C-px,22+Y+C-py),4,color='#81fffe',fill=False,lw=1));print(f, np.round(stamp[20:25,20:25],0).astype(float).flatten(), 'max',np.nanmax(stamp))
 data=np.array(data);med=np.nanmedian(data,axis=0);ok=abs(data-med)<(18+1.25*np.maximum(med,0))
 print('central pixel',data[:,py,px],ok[:,py,px]);
 for idx in [[0,1,2,3],[4,5,6,7],[0,2,4,6],[1,3,5,7],list(range(8))]:
  sub=np.where(ok[idx],data[idx],0).sum(axis=0)/np.maximum(ok[idx].sum(axis=0),1)
  print(idx,'filtered amplitude',mc(filt(sub),[[C+Y],[C+X]],order=1)[0])
fig.savefig('dithers.png',dpi=112,bbox_inches='tight')
