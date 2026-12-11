#!/usr/bin/env python
"""Empirical PSF per filter from one full-res wfi05 frame (Orbit Lab local copies, read-only) + L4 catalog.
Writes /var/tmp/roman-deep/psf_<filter>.npy (oversampling 4, native-pixel-integrated ePSF) and kernel_bin.npy."""
import numpy as np, pandas as pd, asdf, glob
from photutils.psf import EPSFBuilder, extract_stars
from astropy.nddata import NDData
from astropy.table import Table
import warnings; warnings.filterwarnings('ignore')
OL='/var/tmp/roman-s3-big/data/'
out={}
for f,base in [('F146','r0108301001001001001_0012_wfi05_f146'),('F106','r0108301002001001001_0024_wfi05_f106'),('F158','r0108301003001001001_0024_wfi05_f158')]:
    af=asdf.open(OL+'L2cal/'+base+'_cal.asdf',lazy_load=True,memmap=False); d=np.asarray(af['roman']['data']).astype(np.float32); dq=np.asarray(af['roman']['dq']); af.close()
    d=d-np.nanmedian(d); d[(dq&3)>0]=np.nan
    c=pd.read_parquet(OL+'L4/'+base+'_cat.parquet')
    c=c[np.isfinite(c.x_psf)&np.isfinite(c.y_psf)&np.isfinite(c.psf_flux)].reset_index(drop=True)
    x=c.x_psf.values; y=c.y_psf.values
    # isolation
    from scipy.spatial import cKDTree
    T=cKDTree(np.c_[x,y]); nn=T.query(np.c_[x,y],k=2)[0][:,1]
    s=c[(nn>25)&(~c.is_extended.astype(bool))&(c.psf_flux>np.nanpercentile(c.psf_flux,90))&(c.psf_flux<np.nanpercentile(c.psf_flux,99.5))&(x>30)&(x<4058)&(y>30)&(y<4058)]
    s=s[np.isfinite(s.x_psf)]
    print(f,len(c),len(s))
    tb=Table(); tb['x']=s.x_psf.values; tb['y']=s.y_psf.values
    dd=np.nan_to_num(d,nan=0.0)
    st=extract_stars(NDData(dd),tb,size=25)
    eb=EPSFBuilder(oversampling=4,maxiters=8,progress_bar=False)
    epsf,fit=eb(st)
    a=epsf.data/epsf.data.sum()   # oversampled: sum over a native pixel grid ~ 1
    np.save(f'/var/tmp/roman-deep/psf_{f}.npy',a.astype(np.float32)); out[f]=a
    # fwhm estimate (oversampled px /4 * 0.11")
    pk=a.max(); n=(a>pk/2).sum(); print(f,'FWHM~%.3f arcsec'%(2*np.sqrt(n/np.pi)/4*0.11))
PY_END=1
