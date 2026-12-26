import numpy as np, csv, json
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates,gaussian_filter,binary_dilation,maximum_filter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ra0,dec0=12.113283,-59.124091; p=.524; n=700; y,x=np.indices((n,n)); X=-(x-(n-1)/2)*p;Y=(y-(n-1)/2)*p;R=np.hypot(X,Y);PA=np.degrees(np.arctan2(X,Y))%360
ref0=fits.open('ls-dr10.fits'); h=ref0[0].header; rw=WCS(h,naxis=2).celestial; ra,dec=rw.pixel_to_world_values(2*x+.5,2*y+.5);ref=ref0[0].data[1].reshape(n,2,n,2).mean(axis=(1,3)); ref0.close()
# fixed foreground mask, uses high-frequency compact structure only, not shell regions
hp=ref-gaussian_filter(ref,5); sig=1.4826*np.median(abs(hp-np.median(hp)));mask=binary_dilation((hp>5*sig)&(R>18),iterations=4)
for a,d,rad in [(12.171577,-59.115181,22),(12.078926,-59.096030,15),(12.097425,-59.127878,45),(12.156380,-59.123936,10)]:
 e=(a-ra0)*np.cos(np.deg2rad(dec0))*3600; nor=(d-dec0)*3600;mask|=(np.hypot(X-e,Y-nor)<rad)
# Fixed bright point-source aperture reference, for flux scaling only; no diffuse fitting to coadd
peaks=(ref==maximum_filter(ref,size=13))&(R>110)&(R<160)&(hp>15*sig)&(ref<2)
sy,sx=np.nonzero(peaks);stars=list(zip(sy,sx));print('reference peaks',len(stars),flush=True)
def flux(a,cy,cx):
 dy,dx=np.indices((21,21))-10; s=np.hypot(dx,dy); v=a[cy-10:cy+11,cx-10:cx+11];
 if v.shape!=(21,21) or not np.isfinite(v[s<9]).all():return np.nan
 return np.sum(v[s<=5]-np.median(v[(s>=7)&(s<=9)]))
def load(name):
 f=fits.open(name+'.fits.gz');h=f[1].header;v=f[1].data.astype(float); w=WCS(h).celestial; ix,iy=w.world_to_pixel_values(ra,dec); z=map_coordinates(v,[iy,ix],order=1,mode='constant',cval=np.nan,prefilter=False);f.close()
 d=fits.getdata(name+'-dq.fits.gz',1);dq=map_coordinates(d,[iy,ix],order=0,mode='constant',cval=1,prefilter=False); z[dq!=0]=np.nan
 ratio=[]
 for cy,cx in stars:
  a,b=flux(ref,cy,cx),flux(z,cy,cx)
  if a>0 and b>0:ratio.append(a/b)
 scale=np.median(ratio);print(name,'stellar scale',scale,'n',len(ratio),'coverage',np.isfinite(z[R<100]).mean(),flush=True)
 z*=scale
 # robust plane local sky; median block fit, reject residual outliers
 sky=(R>=120)&(R<=175)&~mask&np.isfinite(z); pts=[]
 for i in range(0,n,20):
  for j in range(0,n,20):
   m=sky[i:i+20,j:j+20]
   if m.sum()>200:pts.append([np.mean(X[i:i+20,j:j+20][m]),np.mean(Y[i:i+20,j:j+20][m]),np.median(z[i:i+20,j:j+20][m])])
 a=np.array(pts);A=np.c_[np.ones(len(a)),a[:,:2]];v=a[:,2];keep=np.ones(len(a),bool)
 for i in range(4):
  coef=np.linalg.lstsq(A[keep],v[keep],rcond=None)[0];res=v-A@coef;keep=abs(res-np.median(res))<3*1.4826*np.median(abs(res-np.median(res)))
 print('sky plane',coef,'blocks',len(a),'retained',keep.sum(),flush=True)
 return z-(coef[0]+coef[1]*X+coef[2]*Y)
names=['687877-S9','697936-S27','797090-N8']; arr=[load(nm) for nm in names];stackA=np.nanmean(arr[:2],axis=0);stackB=arr[2]
# exact same pixel masks and support in both epoch groups
common=~mask&np.isfinite(stackA)&np.isfinite(stackB); print('common r<100 coverage',common[R<100].mean(),flush=True)
fig,axs=plt.subplots(2,2,figsize=(11,9));rows=[];out={}
for i,(name,z) in enumerate([('2017 Oct+Nov (2 exposures)',stackA),('2018 Nov (1 exposure)',stackB)]):
 out[name]={}
 for lab,a,b in [('WSW',210,285),('South',155,210),('East',45,120)]:
  ang=(PA>=a)&(PA<b);centers=np.arange(40,111,2.5);ms=[];ns=[]
  for rr in centers:
   s=(abs(R-rr)<1.25)&ang&common;ms.append(np.median(z[s]));ns.append(s.sum())
  axs[i,1].plot(centers,ms,label=lab);rows.extend([[name,lab,r,m,n] for r,m,n in zip(centers,ms,ns)])
  rim=(R>=72)&(R<82)&ang&common;outer=(R>=87)&(R<97)&ang&common;inner=(R>=55)&(R<65)&ang&common
  out[name][lab]=[float(np.median(z[s])) for s in [inner,rim,outer]]; print(name,lab,'inner, rim, outer',out[name][lab],flush=True)
  if lab=='WSW':
   # disjoint angular strips, descriptive sign consistency; not Gaussian probabilities
   diffs=[]
   for q in np.arange(210,285,15):
    a=(PA>=q)&(PA<q+15)&common;dif=np.median(z[a&(R>=72)&(R<82)])-np.median(z[a&(R>=87)&(R<97)]);diffs.append(float(dif))
   print('WSW 5 sector rim-minus-outer',diffs,flush=True);out[name]['WSW_angular_diffs']=diffs
 vals=gaussian_filter(np.where(common,z,0),4)/np.maximum(gaussian_filter(common.astype(float),4),.02);axs[i,0].imshow(vals,origin='lower',extent=[183.4,-183.4,-183.4,183.4],cmap='gray_r',vmin=-.001,vmax=.005);axs[i,0].set_xlim(110,-110);axs[i,0].set_ylim(-110,110);axs[i,0].set_xlabel('East (arcsec)');axs[i,0].set_ylabel('North (arcsec)');axs[i,0].set_title(name+' r band');axs[i,1].axvspan(72,82,color='gray',alpha=.1);axs[i,1].axvspan(87,97,color='gray',alpha=.1);axs[i,1].legend();axs[i,1].set_xlabel('Radius (arcsec)');axs[i,1].set_ylabel('Median relative flux (nMgy/reference pixel)');axs[i,1].set_title('Total light, no host subtraction')
fig.tight_layout();fig.savefig('split45_profiles.png',dpi=150)
with open('split45_profiles.csv','w') as f:
 w=csv.writer(f);w.writerow(['epoch_group','sector','r_arcsec','median_relative_flux','n_common_pixels']);w.writerows(rows)
json.dump(out,open('split45_contrast.json','w'),indent=2)
