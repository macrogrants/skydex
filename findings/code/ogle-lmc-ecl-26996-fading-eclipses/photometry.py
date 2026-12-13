from pathlib import Path
import numpy as np
med = np.median
cat = {"26996":(72.65208333333334,-68.80866666666667,17.949,3.8479193,2460002.2889,.162,.127),
       "01431":(72.63629166666666,-68.8206388888889,17.958,1.6353283,2460000.7513,.249,.121)}
peaks={"26996":(0,.45),"01431":(0,.49)}
import zipfile,io
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter

def measure(q,f,c):
 z=q-c;u=z-np.rint(z)
 for k in np.unique(np.rint(z)):
    a=f[(abs(u)<.018)&(np.rint(z)==k)]
    b=f[(abs(u)>.07)&(abs(u)<.12)&(np.rint(z)==k)]
    if len(a)>=2 and len(b)>=3:yield int(k),med(b)-med(a)
def sector(n,s):
 r,d,i,p,t0,h,_=cat[n]
 with zipfile.ZipFile(f'{n}_{s}.zip') as z, fits.open(io.BytesIO(z.read(next(x for x in z.namelist() if x.endswith('.fits'))))) as hd:
    a=hd[1].data
    x,y=WCS(hd[2].header).world_to_pixel_values(r,d)
    j,l=np.indices((9,9));rad=np.hypot(l-x,j-y)
    w=np.exp(-.5*(rad/.75)**2)*(rad<=2);w/=w.sum()
    q=(a['TIME']+2457000-t0)/p
    f=a['FLUX'].astype(float)
    b=np.nanmedian(f[:,(rad>=3)&(rad<=4.3)],axis=1)
    flux=np.nansum((f-b[:,None,None])*w,axis=(1,2))/(w*w).sum()
    ok=(a['QUALITY']==0)&np.isfinite(q+b)&np.isfinite(f[:,w>0]).all(1)
    q=q[ok];flux=flux[ok]
    width=round(86400/round(med(np.diff(a['TIME']))*86400))|1
    amp=10**(.4*(20.44-i))*(1-10**(-.4*h))
    step = med(abs(np.diff(flux)))
    rec=[]
    for inj in [0,1]:
        v=flux-inj*amp*np.maximum(0,1-abs((q+.5)%1-.5)/.05)
        v-=median_filter(v,width)
        for key,c in ([('inj',0)] if inj else [('P',0),('S',peaks[n][1]),('A',.25),('B',.75)]):
            for k,val in measure(q,v,c):rec.append([n,s,key,k,val])
    return step, rec
