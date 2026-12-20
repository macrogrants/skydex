"""Run from this folder with python flux.py --download for public data."""
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.interpolate import RegularGridInterpolator
from pathlib import Path
import csv,sys,hashlib,requests
import numpy as np
def read(f):
    with open(f) as g:return list(csv.DictReader(g))
def save(f,rows):
    with open(f,'w') as g:
        w=csv.DictWriter(g,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
def fetch(r):
    p=Path(r['file'])
    if not p.exists():
        if '--download' not in sys.argv:raise SystemExit('Missing '+str(p)+' use --download')
        with requests.get(r['url'],stream=True,timeout=150) as resp:
            resp.raise_for_status()
            with open(p,'wb') as f:
                for chunk in resp.iter_content(1048576):f.write(chunk)
    with open(p,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=r['sha256']:
            raise ValueError('Checksum failure '+str(p))
    return p
names='ABC'
coords=np.array([[153.41249579826203,-1.8037425068867596],[153.41409872618163,-1.8107683133802663],[153.4187203091449,-1.805731801964757]])
red=np.array([1.50705007593,1.51034518986,1.5149099492])
# Multi-band Pan-STARRS DR2 stack sources and WISE-only detections.
other=np.array([[153.41161323,-1.81133433],[153.40857717,-1.80521616],[153.41121794,-1.80864722],
 [153.41631212,-1.80443568],[153.42255638,-1.80793089],[153.41904807,-1.79988716],
 [153.408843,-1.7999308],[153.4157718,-1.8080387],[153.4171793,-1.7988999],[153.4117131,-1.7983873]])
allxy=np.vstack((coords,other))
def scatter(x):
    if not np.any(np.isfinite(x)):return np.nan
    return 1.4826*np.nanmedian(abs(x-np.nanmedian(x)))

# Fixed sky positions on two annuli, at roughly 10 and 13.5 detector pixels.
theta=np.r_[np.arange(16)*2*np.pi/16,(np.arange(22)+.5)*2*np.pi/22]
radius=np.repeat([61.5,83.0],[16,22])/3600
offsets=np.column_stack([np.cos(theta)/np.cos(np.deg2rad(-1.806748)),np.sin(theta)])*radius[:,None]
skypos=offsets+coords.mean(axis=0)
save('positions.csv',[dict(control_id=j,ra=ra,dec=dec) for j,(ra,dec) in enumerate(skypos)])
res=[];covs=[];controls=[];rejected=[]
for r in read('complete.csv'):
    if r['http_status']!='200' or not r['sha256']:continue
    p=fetch(r)
    with fits.open(p) as h:
        hdr=h['IMAGE'].header
        w=WCS(hdr,fobj=h)
        sky=w.all_world2pix(skypos,0)
        xy=w.all_world2pix(allxy,0)
        active=xy+[1-hdr['CRPIX1A'],1-hdr['CRPIX2A']]
        tab=h['WCS-WAVE'].data[0]
        wave=RegularGridInterpolator((tab[1],tab[0]),tab[2],bounds_error=False,fill_value=np.nan)(active[:,::-1]+1)
        eps=h['EPSF'].data
        d=h[1].data.astype(float)-h['ZODI'].data
        v=h['VARIANCE'].data.astype(float)
        flags=h['FLAGS'].data
        y,x=np.indices(d.shape)
        ok=np.isfinite(d)&np.isfinite(v)&(v>0)&((flags&~((1<<21)|(1<<12)))==0)
        def psf(i,px,py):
            X,Y=np.array([px,py])+[1-hdr['CRPIX1A'],1-hdr['CRPIX2A']]
            k=np.argmin(((eps['XCENTER']-X)/eps['XWIDTH'])**2+((eps['YCENTER']-Y)/eps['YWIDTH'])**2)
            t=map_coordinates(eps['EPSF'][k],[(y-py)*5+16,(x-px)*5+16],order=3,mode='constant')
            return t/t.sum() if t.sum()>.9/25 else np.zeros_like(t)
        # Convert MJy per steradian to microJy per 6.15" pixel.
        scale=1e12*(6.15/206264.806)**2
        templates=np.array([psf(i,*point) for i,point in enumerate(xy)])
        xx=x-xy[:3,0].mean()
        yy=y-xy[:3,1].mean()
        fit=ok&(xx**2+yy**2<8.5**2)
        if fit.sum()<65 or (templates[:3,fit].sum(axis=1)<.8).all():
            rejected.append(dict(file=p,reason='insufficient valid pixels'))
            continue
        bg=np.stack([np.ones_like(xx),xx/8,yy/8])
        def solve(T):
            mat=np.vstack([T,bg])[:,fit].T/np.sqrt(v[fit,None])
            b=d[fit]/np.sqrt(v[fit])
            inv=np.linalg.pinv(mat.T@mat)
            coef=inv@mat.T@b
            chisq=((b-mat@coef)**2).sum()/(len(b)-len(coef))
            return scale*coef,inv*scale**2,max(1.,np.sqrt(chisq))
        flux,cov,infl=solve(templates)
        unc=np.sqrt(np.maximum(0,cov.diagonal()))*infl
        rho=cov/np.sqrt(np.maximum(cov.diagonal()[:,None]*cov.diagonal(),1e-18))
        alt=solve(templates[:3])[0]

        # Compare sky-fixed controls at repeated sky positions. Fit one PSF plus local slope.
        places=[]
        sw=RegularGridInterpolator((tab[1],tab[0]),tab[2],bounds_error=False,fill_value=np.nan)((sky+[1-hdr['CRPIX1A'],1-hdr['CRPIX2A']])[:,::-1]+1)
        for idx,(u,t) in enumerate(sky):
            if min(u,t,d.shape[1]-u-1,d.shape[0]-t-1)<2.5: continue
            ps=psf(0,u,t)
            mask=ok&((x-u)**2+(y-t)**2<3.8**2)
            if ps[mask].sum()<.8 or mask.sum()<20:continue
            mat=np.stack((ps[mask],np.ones(mask.sum()),x[mask]-u,y[mask]-t),axis=1)/np.sqrt(v[mask,None])
            inv=np.linalg.pinv(mat.T@mat)
            coef=inv@mat.T@(d[mask]/np.sqrt(v[mask]))
            places.append(coef[0]*scale)
            controls.append(dict(file=p,control_id=idx,um=sw[idx,0],width_um=sw[idx,1],uJy=coef[0]*scale,error=scale*np.sqrt(inv[0,0])))
        emp=scatter(np.array(places))
        if len(places)<10:
            rejected.append(dict(file=p,reason='insufficient offset controls'))
            continue
        covs.append(dict(file=p,AB=rho[0,1],AC=rho[0,2],BC=rho[1,2],B_vs_bright_neighbor=rho[1,3],control_count=len(places),control_scatter_uJy=emp))
        for i,member in enumerate(names):
            frac=templates[i][fit].sum()
            res.append(dict(member=member,file=p,survey='QR3' if 'qr3' in r['url'] else 'DR1',detector=hdr['DETECTOR'],um=wave[i,0],width_um=wave[i,1],x=xy[i,0],y=xy[i,1],usable_psf_fraction=frac,
             joint_uJy=flux[i],fit_err_uJy=unc[i],control_scatter_uJy=emp,adopted_scale_uJy=max(unc[i],emp),
             omit_neighbors_uJy=alt[i],max_abs_other_corr=np.max(abs(np.delete(rho[i,:len(xy)],i))),used=int(frac>.8 and np.isfinite(wave[i,0]) and wave[i,1]>0 and unc[i]>0)))
if rejected: save('rejected.csv',rejected)
save('spectra.csv',res)
save('covariance.csv',covs)
save('controls.csv',controls)
print('Used images',len(covs),'rejected',len(rejected))
