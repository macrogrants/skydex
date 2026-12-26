import numpy as np, math
from astropy.io import fits
from scipy.ndimage import gaussian_filter,binary_dilation
ra0,dec0=12.113283,-59.124091;pix=.262
D=fits.getdata('../ls-dr10.fits');ny,nx=D.shape[1:];cx=nx//2;cy=ny//2;patch=D[1,cy-20:cy+21,cx-20:cx+21];py,px=np.unravel_index(np.argmax(patch),patch.shape);cx=cx-20+px;cy=cy-20+py
y,x=np.indices((ny,nx));dx=-(x-cx)*pix;dy=(y-cy)*pix;r=np.hypot(dx,dy);pa=(np.degrees(np.arctan2(dx,dy))+360)%360;gr=.5*(D[0]+D[1]);hp=gr-gaussian_filter(gr,sigma=10);med=np.nanmedian(hp);mad=1.4826*np.nanmedian(abs(hp-med));compact=(hp-med)>4.5*mad;compact[r<18]=False;m=binary_dilation(compact,iterations=9)
for sr,sd,rad in [(12.171577,-59.115181,22),(12.078926,-59.096030,15),(12.097425,-59.127878,15),(12.156380,-59.123936,10)]:
 sx=cx-(sr-ra0)*np.cos(np.deg2rad(dec0))*3600/pix;sy=cy+(sd-dec0)*3600/pix;m|=(x-sx)**2+(y-sy)**2<=(rad/pix)**2
for name,r1,r2,a,b in [('rim',64,82,215,280),('south',52,88,155,210)]:
 sel=~m&(r>=r1)&(r<=r2)&(pa>=a)&(pa<=b);rad=min(np.sqrt(sel.sum()/np.pi),115.); stack=[];total=np.zeros(m.shape,np.int8)
 for k in range(24):
  ang=2*np.pi*k/24;ax=cx+148*np.cos(ang)/pix;ay=cy+148*np.sin(ang)/pix;ap=~m&((x-ax)**2+(y-ay)**2<=rad**2);stack.append(ap);total+=ap
 overlap=sum(np.any(stack[i]&stack[j]) for i in range(24) for j in range(i+1,24));print(name,'n',sel.sum(),'rad arcsec',rad*pix,'adjacent dist arcsec',2*148*np.sin(np.pi/24),'pairs sharing pixels',overlap,'total/unique',total.sum(),(total>0).sum(),'pixels in >1',np.sum(total>1))
# Recompute original symmetric ellipse model on same data, isolate aperture count effect.
def residual(im):
 sky=float(np.nanmedian(im[(~m)&(r>=130)&(r<=175)]));im=im-sky;th=np.deg2rad(116.2);u=dx*np.sin(th)+dy*np.cos(th);v=dx*np.cos(th)-dy*np.sin(th);ell=np.hypot(u,v/.873);edges=np.r_[np.arange(0,30,1.5),np.arange(30,80,3),np.arange(80,165,6)];centers=(edges[:-1]+edges[1:])/2;prof=[]
 for a,b in zip(edges[:-1],edges[1:]):
  sel=~m&(ell>=a)&(ell<b);vals=im[sel];prof.append(max(0,float(np.nanmedian(vals))) if vals.size>20 else 0.)
 prof=np.array(prof)
 for i in range(1,len(prof)):
  if centers[i]>=15 and prof[i]>prof[i-1]:prof[i]=prof[i-1]
 prof[centers>125]=0.;return im-np.interp(ell,centers,prof,left=prof[0],right=0.)
for fn in ['../ls-dr10.fits','../des-dr1.fits']:
 z=residual(fits.getdata(fn)[1]);print(fn)
 for name,r1,r2,a,b,nfree in [('rim',64,82,215,280,20),('south',52,88,155,210,16)]:
  sel=~m&(r>=r1)&(r<=r2)&(pa>=a)&(pa<=b);rad=min(np.sqrt(sel.sum()/np.pi),115.);mf=z[sel].mean()
  for n in (24,nfree):
   means=[]; total=np.zeros(m.shape,np.int8)
   for k in range(n):
    ang=2*np.pi*k/n;ax=cx+148*np.cos(ang)/pix;ay=cy+148*np.sin(ang)/pix;ap=~m&((x-ax)**2+(y-ay)**2<=rad**2);total+=ap
    if ap.sum()>200:means.append(z[ap].mean())
   sd=np.std(means,ddof=1);print(name,'n',n,'overlapPix',(total>1).sum(),'mean',mf,'sky_sd',sd,'descriptive_ratio',mf/sd)
