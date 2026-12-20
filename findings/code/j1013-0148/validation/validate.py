"""Independent SPHEREx WCS and ePSF fit check. Use python validate.py PATH_TO_FULL_SPECTRUM [--download].
Provide complete.csv, positions.csv, spectra.csv and the original IRSA FITS cutouts in that folder.
Optional --download retrieves the missing archive FITS and checks hashes. Writes qa.csv in current folder."""
import sys,csv
from pathlib import Path
from astropy.io import fits
from astropy import log
from astropy.wcs import WCS
from scipy.interpolate import RectBivariateSpline
import numpy as np
log.setLevel('ERROR')
def read(f):
    return list(csv.DictReader(open(f)))
base=Path(sys.argv[1])
names="ABC"
coords=np.array([[153.41249579826203,-1.8037425068867596],[153.41409872618163,-1.8107683133802663],[153.4187203091449,-1.805731801964757]])
other=np.array([[153.41161323,-1.81133433],[153.40857717,-1.80521616],[153.41121794,-1.80864722],
 [153.41631212,-1.80443568],[153.42255638,-1.80793089],[153.41904807,-1.79988716],
 [153.408843,-1.7999308],[153.4157718,-1.8080387],[153.4171793,-1.7988999],[153.4117131,-1.7983873]])
co=np.vstack([coords,other])
ctrl=np.array([[float(r['ra']),float(r['dec'])] for r in read(base/'positions.csv')])
r0=read(base/'spectra.csv')
raw={(r['file'],r['member']):r for r in r0}
import hashlib
from urllib.parse import urlparse
out=[];sstats=[]
for item in read(base/'complete.csv'):
 if item['http_status']!='200':continue
 fn=item['file']
 assert Path(fn).name==fn and fn.endswith('.fits')
 f=base/fn
 if '--download' in sys.argv and not f.exists():
    import requests
    url=urlparse(item['url'])
    assert url.scheme=='https' and url.netloc=='irsa.ipac.caltech.edu'
    response=requests.get(item['url'],timeout=90)
    response.raise_for_status()
    assert hashlib.sha256(response.content).hexdigest()==item['sha256'], 'Archive file changed. Inspect before use.'
    f.write_bytes(response.content)
 if hashlib.sha256(f.read_bytes()).hexdigest()!=item['sha256']:raise ValueError(f'Changed input {fn}')
 with fits.open(f) as h:
    hdr=h['IMAGE'].header
    w=WCS(hdr,fobj=h)
    xy=w.all_world2pix(np.vstack([co,ctrl]),0)
    active=WCS(hdr,fobj=h,key='A').wcs_pix2world(xy,0)
    wave=WCS(hdr,fobj=h,key='W').wcs_pix2world(xy,0)
    ref=xy[0]
    p=w.all_pix2world(ref+[[.5,0],[-.5,0],[0,.5],[0,-.5]],0)
    solid=abs(np.linalg.det(np.vstack([p[0]-p[1],p[2]-p[3]])))*np.cos(np.radians(coords[0,1]))*(np.pi/180)**2
    scale=solid*1e12
    eps=h['EPSF'].data
    zone=np.argmin(np.hypot(eps['XCENTER'][:,None]-active[:,0],eps['YCENTER'][:,None]-active[:,1]),axis=0)
    image=h['IMAGE'].data.astype(float)-h['ZODI'].data
    var=h['VARIANCE'].data
    dy,dx=np.indices(image.shape)
    flags=h['FLAGS'].data
    good=np.isfinite(image)&(var>0)&np.isfinite(var)&((flags&~(2097152+4096))==0)
    sstats.append([hdr['DETECTOR'],scale/(1e12*(6.15/206264.806)**2),np.mean(zone[13:]!=zone[0]),int(hdr['L1DQAFLG']!='Pass' or hdr['L2DQAFLG']!='Pass')])
    models={}
    stamps=[];integrals=[]
    for i,(x,y) in enumerate(xy):
        z=zone[i]
        if z not in models:
            axis=np.arange(-16,17)/5.
            models[z]=RectBivariateSpline(axis,axis,eps['EPSF'][z])
        stamp=np.zeros_like(image)
        sel=(abs(dx-x)<=3.2)&(abs(dy-y)<=3.2)
        stamp[sel]=models[z].ev(dy[sel]-y,dx[sel]-x)
        integrals.append(stamp.sum()*25)
        if stamp.sum()>0:stamp/=stamp.sum()
        stamps.append(stamp)
    center=xy[:3].mean(axis=0)
    fitted=good & (((dx-center[0])**2+(dy-center[1])**2)<8.5**2)
    if fitted.sum()<65:continue
    basis=np.stack(stamps[:13]+[np.ones_like(image),dx-center[0],dy-center[1]])
    M=basis[:,fitted].T/np.sqrt(var[fitted,None])
    b=image[fitted]/np.sqrt(var[fitted])
    comp=np.linalg.lstsq(M,b,rcond=1e-9)[0]
    ctrl_res=[]
    for i,(u,v) in enumerate(xy[13:],13):
        if min(u,v,image.shape[1]-u-1,image.shape[0]-v-1)<2.5:continue
        sel=good & (((dx-u)**2+(dy-v)**2)<3.8**2)
        if sel.sum()<20 or stamps[i][sel].sum()<.8:continue
        cols=np.array([stamps[i],np.ones_like(image),dx-u,dy-v])[:,sel].T/np.sqrt(var[sel,None])
        ctrl_res.append(scale*np.linalg.lstsq(cols,image[sel]/np.sqrt(var[sel]),rcond=1e-9)[0][0])
    if len(ctrl_res)<10:continue
    scatter=1.4826*np.median(abs(ctrl_res-np.median(ctrl_res)))
    for j,name in enumerate(names):
        r=raw.get((f.name,name))
        if not r or int(r["used"])!=1:continue
        s=float(r['adopted_scale_uJy'])
        out.append(dict(filename=f.name,member=name,detector=hdr['DETECTOR'],area_scale=sstats[-1][1],delta_um=wave[j,0]-float(r["um"]),delta_width_um=wave[j,1]-float(r["width_um"]),stamp_integral=integrals[j],refit_flux_uJy=scale*comp[j],reported_uJy=float(r['joint_uJy']),offset_over_scale=(scale*comp[j]-float(r['joint_uJy']))/s,sky_scatter_ratio=scatter/float(r['control_scatter_uJy'])))
assert len(out)==sum(int(r['used']) for r in r0)
with open('qa.csv','w') as g:
    w=csv.DictWriter(g,fieldnames=out[0]);w.writeheader();w.writerows(out)
print('archive frames',len(sstats),'used rows',len(out),'n sources expected',sum(int(r['used']) for r in r0))
print('CONTROL fraction zone diff, nonpass',np.mean(np.array(sstats)[:,2]),sum(np.array(sstats)[:,3]))
for col in ['area_scale','delta_um','delta_width_um','stamp_integral','offset_over_scale','sky_scatter_ratio']:
    print(col,np.nanpercentile([r[col] for r in out],[0,5,50,95,100]))
