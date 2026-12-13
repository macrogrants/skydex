"""Post-selection aperture control and display stamps from public NOIRLab data.
Run with a directory of MD5-named .fits.fz files. Only uses six science frames
for the control. Add all 12 masks there to repeat DQ checks. Writes WebP files
to the current directory. Requires numpy scipy astropy and Pillow.
"""
from pathlib import Path
import sys,csv,hashlib
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve
import numpy as np
from PIL import Image
home=Path(__file__).resolve().parent
cache=Path(sys.argv[1])
def rows(name):return list(csv.DictReader((home/name).open()))
data={r['EXPNUM']:r for r in rows('positions.csv') if r['EXPNUM']}
def load(md,chip):
    f=cache/(md+'.fits.fz')
    assert hashlib.md5(f.read_bytes()).hexdigest()==md
    im,h=fits.getdata(f,extname=chip,header=True)
    return im,WCS(h)
rng=np.random.default_rng(260412)
theta=rng.uniform(0,2*np.pi,20000)
radius=np.sqrt(rng.uniform(8**2,22**2,len(theta)))
east=np.r_[0,radius*np.cos(theta)]
north=np.r_[0,radius*np.sin(theta)]
y,x=np.mgrid[-24:25,-24:25]
d=np.hypot(x,y)*.263
k=np.exp(-.5*(d/.78)**2)
ann=(d>=3)&(d<=5)
k=k/k.sum()-ann/ann.sum()
scores=[]
mid=np.array([[float(data[j][v]) for v in ('ra','dec')] for j in ['1251777','1251803']]).mean(axis=0)
for row in rows('frames.csv'):
    j=row['EXPNUM']
    p=data[j]
    md=row['dq_md5']
    if (cache/(md+'.fits.fz')).exists():
        mask,w=load(md,row['CCD'])
        i,l=np.rint(w.all_world2pix(float(p['ra']),float(p['dec']),0)).astype(int)
        square=mask[l-5:l+6,i-5:i+6]
        assert square.shape==(11,11) and not square.any()
        print('DQ clear',j)
    if not row['dx_px']:continue
    im,w=load(row['science_md5'],row['CCD'])
    def pix(a,b):
        x,y=w.all_world2pix(a,b,0)
        return x+float(row['dx_px']),y+float(row['dy_px'])
    a,b=float(p['pred_ra_itf']),float(p['pred_dec_itf'])
    u,v=pix(a+east/(3600*np.cos(np.radians(b))),b+north/3600)
    i,l=max(0,int(u[0])-140),max(0,int(v[0])-140)
    crop=np.asarray(im[l:int(v[0])+141,i:int(u[0])+141],float)
    crop-=np.nanmedian(crop)
    q=fftconvolve(np.nan_to_num(crop),k,mode='same')
    z=map_coordinates(q,[v-l,u-i],order=1)
    bad=(v-l<24)|(u-i<24)|(v-l>=len(q)-24)|(u-i>=q.shape[1]-24)
    z[bad]=np.nan
    z-=np.nanmedian(z[1:])
    z/=1.4826*np.nanmedian(abs(z[1:]))
    scores.append(z)
    print(j,round(z[0],3))
    if j in ('1251777','1251803'):
        yy,xx=np.mgrid[:512,:512]+.5
        a0,b0=mid
        U,V=pix(a0-(xx-256)*68/512/3600/np.cos(np.radians(b0)),b0-(yy-256)*68/512/3600)
        cut=map_coordinates(im.astype(float),[V,U],order=1)
        cut-=np.median(cut)
        scale=1.4826*np.median(abs(cut))
        out=np.uint8(np.clip(79+85*np.arcsinh(cut/scale/2.5),0,255))
        Image.fromarray(out).save(j+'.webp',quality=88,method=6)
assert len(scores)==6
for name,s in [('May',scores[:4]),('November',scores[4:]),('six',scores)]:
    total=np.sum(np.clip(s,-6,6),axis=0)
    print(name,total[0],np.sum(total[1:]>=total[0]),'of',np.isfinite(total[1:]).sum())

