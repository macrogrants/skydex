import glob,hashlib,sys
from astropy.io import fits
from astropy.wcs import WCS
from astropy.nddata import Cutout2D
from astropy.coordinates import SkyCoord
from astropy.table import Table
import numpy as np
from match import read
from pathlib import Path
import astropy.units as u
for r in read('more.csv'):
 f=r['file']
 if not (f.endswith('fits') or f.endswith('.fz')):continue
 with open(f,'rb') as inp:assert hashlib.file_digest(inp,'sha256').hexdigest()==r['sha256']
 with fits.open(f) as h:
    k=next(k for k in h if k.shape)
    w=WCS(k.header,naxis=2)
    c=Cutout2D(k.data,SkyCoord(153.415105,-1.806748,unit='deg'),245*u.arcsec,wcs=w,copy=True)
    name=f.split('.')[0]
    print(f,np.nanpercentile(c.data,[1,50,99]),np.isfinite(c.data).mean(),np.count_nonzero(c.data),flush=True)
    np.savez_compressed(name+'.npz',im=c.data.astype('f4'),wcs=c.wcs.to_header().tostring())
if len(sys.argv)<2:sys.exit(0)
qhsc=Path(sys.argv[1])
with qhsc.open('rb') as f: assert hashlib.file_digest(f,'md5').hexdigest()=='948f432e5b87282e7ee9deae84c6ac4e'
with fits.open(qhsc) as s:
 d=s[1].data
 ok=np.hypot(d['ra']-153.415105,d['dec']+1.806748)<.01
 Table(d[ok]).write('subaru.csv',format='ascii.csv',overwrite=True)
