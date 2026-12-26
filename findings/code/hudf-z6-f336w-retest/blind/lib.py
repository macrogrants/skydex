import numpy as np, warnings, glob, os, json
from astropy.io import fits
from astropy.wcs import WCS
warnings.simplefilter('ignore')
B='WORK/blind/'
CAT='PILOT/dl/uvudf/cat.fits'
def clean(hd):
    hd=hd.copy()
    for k in list(hd.keys()):
        if k.startswith(('A_','B_','AP_','BP_','CPDIS','DP1','DP2','D2IM','CPERR')): del hd[k]
    return hd
def wcs60(): return WCS(clean(fits.getheader(B+'data/uvudf/f336w_drz.fits')))
def sky2p30(ra,dec):   # absolute 30 mas pixel, 0-based: x30 = 2*x60 + 0.5
    x,y=wcs60().wcs_world2pix(ra,dec,0); return 2*x+0.5,2*y+0.5
def zp(flam,plam): return -2.5*np.log10(flam)-21.10-5*np.log10(plam)+18.6921
def njy(cps,zpt): return cps*10**(-0.4*(zpt-31.4))
# crop of the 30 mas UVUDF grid used for the new data
G=json.load(open(B+'work/grid.json')) if os.path.exists(B+'work/grid.json') else None
EXPS=[l.strip() for l in open(B+'meta/list.txt')]
RATIO=0.030000006/0.03962     # output pixel / input pixel (nominal)
def apply_tr(pm,t):   # t = dict(dx,dy,rot,scl,xc,yc) moves header positions onto the reference
    x=pm[...,0].astype(float)-t['xc']; y=pm[...,1].astype(float)-t['yc']; c,s=np.cos(t['rot'])*(1+t['scl']),np.sin(t['rot'])*(1+t['scl'])
    o=np.empty(pm.shape); o[...,0]=c*x-s*y+t['xc']+t['dx']; o[...,1]=s*x+c*y+t['yc']+t['dy']; return o
