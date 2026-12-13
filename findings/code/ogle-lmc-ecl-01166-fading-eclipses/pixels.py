import numpy as np,zipfile,io
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter
def read(n,s,r,d):
 z=zipfile.ZipFile(f'{n}{s}.zip')
 h=fits.open(io.BytesIO(z.read(next(x for x in z.namelist() if x.endswith('.fits')))))
 a=h[1].data
 x,y=WCS(h[2].header).world_to_pixel_values(r,d)
 print(n,s,x,y,h[1].header.get('TUNIT5'),a.names[:6])
 return a,x,y
