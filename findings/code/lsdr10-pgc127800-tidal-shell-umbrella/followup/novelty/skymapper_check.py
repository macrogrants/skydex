import numpy as np, csv,json
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter,binary_dilation
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
import astropy.units as u
f=fits.open('skymapper-main.fits'); im=f[0].data.astype(float);h=f[0].header; w=WCS(h).celestial;f.close();dq=fits.getdata('skymapper-mask.fits'); yy,xx=np.indices(im.shape);ra,dec=w.pixel_to_world_values(xx,yy);X=(ra-12.113283)*np.cos(np.deg2rad(-59.124091))*3600;Y=(dec+59.124091)*3600;R=np.hypot(X,Y);PA=np.degrees(np.arctan2(X,Y))%360
print('center',w.world_to_pixel_values(12.113283,-59.124091),'size',im.shape,'extent',X.min(),X.max(),Y.min(),Y.max());p=.4974;zp=h['ZPAPPROX'];
hp=im-gaussian_filter(im,5);sig=1.4826*np.median(abs(hp-np.median(hp)));m=binary_dilation((hp>5*sig)&(R>18),iterations=4)|(dq!=0)|(~np.isfinite(im))
for a,d,rr in [(12.171577,-59.115181,22),(12.078926,-59.096030,15),(12.097425,-59.127878,30),(12.156380,-59.123936,10)]:
 e=(a-12.113283)*np.cos(np.deg2rad(-59.124091))*3600;n=(d+59.124091)*3600;m|=(np.hypot(X-e,Y-n)<rr)
# fixed primary and sensitivity sky model, no subtraction of host model
s=(R>=120)&(R<=150)&~m; pts=[]
for i in range(0,im.shape[0],20):
 for j in range(0,im.shape[1],20):
  a=s[i:i+20,j:j+20]
  if a.sum()>160:pts.append([np.mean(X[i:i+20,j:j+20][a]),np.mean(Y[i:i+20,j:j+20][a]),np.median(im[i:i+20,j:j+20][a])])
a=np.array(pts);A=np.c_[np.ones(len(a)),a[:,:2]];v=a[:,2];keep=np.ones(len(a),bool)
for i in range(4):
 coef=np.linalg.lstsq(A[keep],v[keep],rcond=None)[0];res=v-A@coef;keep=abs(res-np.median(res))<3*1.4826*np.median(abs(res-np.median(res)))
print('sky',coef,'blocks',len(a),'keep',keep.sum(),'hp sigma',sig,'unmasked r<100',(~m)[R<100].mean());z=im-(coef[0]+coef[1]*X+coef[2]*Y);z0=im-np.median(im[s]);
rows=[];fig,ax=plt.subplots(1,2,figsize=(11,5));
for lab,l,b in [('WSW',210,285),('South',155,210),('East',45,120)]:
 ang=(PA>=l)&(PA<b);centers=np.arange(40,111,2.5);med=[];nn=[]
 for rr in centers:
  t=(abs(R-rr)<1.25)&ang&~m;med.append(np.median(z[t]));nn.append(t.sum())
 rows.extend([[lab,r,v,n] for r,v,n in zip(centers,med,nn)]);ax[1].plot(centers,med,label=lab)
 print(lab,'60,75,77.5,87.5',[(r,med[np.argmin(abs(centers-r))],nn[np.argmin(abs(centers-r))]) for r in [60,75,77.5,87.5]])
 # Aggregate contrast using mean of 5x(11 or 15 deg) sectors, descriptive variation only
 for zz,label in [(z,'plane'),(z0,'constant')]:
  pp=[]
  for al,ar in zip(np.linspace(l,b,6)[:-1],np.linspace(l,b,6)[1:]):
   a=(PA>=al)&(PA<ar)&~m;q1=a&(R>=72)&(R<82);q2=a&(R>=87)&(R<97)
   pp.append(float(np.mean(zz[q1])-np.mean(zz[q2])))
  rim=ang&~m&(R>=72)&(R<82);outer=ang&~m&(R>=87)&(R<97);print(lab,label,'median rim-outer',np.median(zz[rim])-np.median(zz[outer]),'mean rim-outer',np.mean(zz[rim])-np.mean(zz[outer]),'sector contrasts',pp,'n',rim.sum(),outer.sum())
# map in correct sky orientation using pcolormesh native WCS and smoothed masked raw values
vals=gaussian_filter(np.where(m,0,z),4)/np.maximum(gaussian_filter((~m).astype(float),4),.02);ax[0].pcolormesh(X,Y,vals,cmap='gray_r',vmin=-1.,vmax=7,shading='auto');ax[0].set_xlim(110,-110);ax[0].set_ylim(-110,110);ax[0].set_aspect('equal');ax[0].set_title('SkyMapper 100 s r, 2018-07-14');ax[0].set_xlabel('East (arcsec)');ax[0].set_ylabel('North (arcsec)');ax[1].axvspan(72,82,color='gray',alpha=.1);ax[1].axvspan(87,97,color='gray',alpha=.1);ax[1].legend();ax[1].set_xlabel('Radius (arcsec)');ax[1].set_ylabel('Sky-subtracted median pixel counts');ax[1].set_title('No host-model subtraction');fig.tight_layout();fig.savefig('skymapper_profile.png',dpi=150)
with open('skymapper_profile.csv','w') as f:
 w=csv.writer(f);w.writerow(['sector','radius_arcsec','median_counts','unmasked_pixels']);w.writerows(rows)
