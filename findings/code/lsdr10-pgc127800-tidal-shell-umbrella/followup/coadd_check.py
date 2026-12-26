import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter,binary_dilation
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
pix=.262; ra0,dec0=12.113283,-59.124091
files=['ls-dr10.fits','des-dr1.fits']; fig,axs=plt.subplots(2,2,figsize=(11,9)); rows=[]
for k,fn in enumerate(files):
    im=fits.getdata(fn)[1].astype(float)
    ny,nx=im.shape; y,x=np.indices(im.shape); dx=-(x-(nx-1)/2)*pix;dy=(y-(ny-1)/2)*pix; r=np.hypot(dx,dy);pa=np.degrees(np.arctan2(dx,dy))%360
    hp=im-gaussian_filter(im,8); sigma=1.4826*np.median(np.abs(hp-np.median(hp)))
    m=binary_dilation((hp>5*sigma)&(r>18),iterations=6)
    for ra,dec,rad in [(12.171577,-59.115181,22),(12.078926,-59.096030,15),(12.097425,-59.127878,30),(12.156380,-59.123936,10)]:
        east=(ra-ra0)*np.cos(np.deg2rad(dec0))*3600; north=(dec-dec0)*3600;m|=(np.hypot(dx-east,dy-north)<rad)
    sky=np.median(im[(~m)&(r>130)&(r<175)]); z=im-sky
    # Radial total-light profiles, no galaxy subtraction. Median and equal-radius control sectors.
    centers=np.arange(40,111,2.5); profile={}
    for name,a,b in [('W/SW',210,285),('South',155,210),('East',45,120),('North',325,35)]:
        az=((pa>=a)&(pa<b)) if a<b else ((pa>=a)|(pa<b));meds=[];counts=[]
        for rr in centers:
            s=(abs(r-rr)<1.25)&az&~m;meds.append(np.median(z[s]) if s.sum()>20 else np.nan);counts.append(s.sum())
        profile[name]=np.array(meds)
        for rr,v,n in zip(centers,meds,counts):rows.append([fn,name,rr,v,n,sky])
        axs[k,1].plot(centers,meds,label=name)
    axs[k,1].axvspan(72,87,color='gray',alpha=.12);axs[k,1].set_yscale('symlog',linthresh=1e-4);axs[k,1].set_xlabel('Radius (arcsec)');axs[k,1].set_ylabel('Sky-subtracted median r flux (nMgy/pixel)');axs[k,1].legend();axs[k,1].set_title(fn+' total light')
    zz=np.where(m,np.nan,z); vals=gaussian_filter(np.nan_to_num(zz),3)/np.maximum(gaussian_filter((~m).astype(float),3),.01);axs[k,0].imshow(vals,origin='lower',vmin=-.0002,vmax=.004,extent=[183.4,-183.4,-183.4,183.4],cmap='gray_r');axs[k,0].set_xlim(110,-110);axs[k,0].set_ylim(-110,110);axs[k,0].set_title(fn+' r band');axs[k,0].set_xlabel('East (arcsec)');axs[k,0].set_ylabel('North (arcsec)')
    print(fn,'sky',sky,'masked',m.mean(),'hp_sigma',sigma)
    for rr in [60,77.5,87.5]:
        j=np.argmin(abs(centers-rr)); print('radius',centers[j],{s:float(v[j]) for s,v in profile.items()})
    for nm in ['W/SW','East']:
        v=profile[nm]; sel=(centers>=72)&(centers<=87)&(v>0); print(nm,'slope',np.polyfit(np.log(centers[sel]),np.log(v[sel]),1)[0] if sel.sum()>=3 else 'undefined', 'positive bins',sel.sum())
fig.tight_layout();fig.savefig('coadd_profiles.png',dpi=150)
with open('coadd_profiles.csv','w') as f:
    w=csv.writer(f);w.writerow(['survey','sector','r_arcsec','median_flux_nmgy_pixel','n_unmasked','sky_nmgy_pixel']);w.writerows(rows)
