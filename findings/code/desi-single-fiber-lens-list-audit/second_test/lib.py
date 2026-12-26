import numpy as np, glob, warnings
warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.table import Table
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import nnls
C=299792.458
R='raw/'
LINES={'OII1':3727.09,'OII2':3729.88,'NeIII':3869.86,'Hd':4102.89,'Hg':4341.68,'Hb':4862.68,'OIII1':4960.30,'OIII2':5008.24,'OI':6302.05,'NII1':6549.85,'Ha':6564.61,'NII2':6585.27,'SII1':6718.29,'SII2':6732.67}
READ={'OII':3728.6,'Ha':6564.61,'NII':6585.27,'OIII5':5008.24,'OIII4':4960.30,'Hb':4862.68}
def table():
    t=Table.read(R+'zenodo/desi_single_fiber_strong_lens_vac_unique.fits')
    return t[(t['DATA_RELEASE']=='DR1')&(t['LENS_PROBABILITY']>0.9)]
def spectra():
    s=table(); F=[np.load(f,allow_pickle=False) for f in sorted(glob.glob(R+'spec/b*.npz'))]
    w=F[0]['wave']; cat=lambda k:np.concatenate([f[k] for f in F])
    tid,z,sv,pr=cat('targetid'),cat('z'),cat('survey').astype(str),cat('program').astype(str)
    idx=[];ok=[];iv0=cat('ivar')
    for i,r in enumerate(s):
        m=np.where((tid==r['TARGETID'])&(np.abs(z-r['Z'])<1e-6)&(pr=='dark'))[0]
        if len(m)==0: m=np.where((tid==r['TARGETID'])&(np.abs(z-r['Z'])<1e-3)&(pr=='dark'))[0]
        if len(m)==0: m=np.where((tid==r['TARGETID'])&(pr=='dark'))[0]
        if len(m)==0: m=np.where(tid==r['TARGETID'])[0]
        if len(m): m=m[np.argmax([np.median(iv0[j]) for j in m])] if np.abs(z[m]-r['Z']).min()>1e-6 else m[np.abs(z[m]-r['Z']).argmin()]; idx.append(m); ok.append(i)
    d={k:cat(k)[idx] for k in ['flux','ivar','model','mask','ws','z']}
    d['prog']=pr[idx]; d['surv']=sv[idx]; d['wave']=w; d['ivar']=np.where((d['mask']!=0)|~np.isfinite(d['ivar']),0,d['ivar']); d['flux']=np.nan_to_num(d['flux'])
    return s[ok],d
_h=fits.open(R+'templates/rrtemplate-galaxy.fits'); _T=_h[0].data.astype(float); _dl=0.1; _l0=_h[0].header['CRVAL1']
_cum=np.concatenate([np.zeros((10,1)),np.cumsum(_T,1)],1)*_dl; _edge=_l0-_dl/2
def T(z,w,sig=0.7):
    """templates at redshift z on the observed grid w, pixel averaged and smoothed to the instrument width"""
    dw=w[1]-w[0]; x=(np.append(w-dw/2,w[-1]+dw/2)/(1+z)-_edge)/_dl; i=np.clip(x.astype(int),0,_cum.shape[1]-2); f=np.clip(x-i,0,1)
    c=_cum[:,i]*(1-f)+_cum[:,i+1]*f; t=np.diff(c,axis=1)/(dw/(1+z))
    return gaussian_filter1d(t,sig/dw,axis=1)
def gauss(w,l0,sv,ws=0.7):
    s=np.sqrt((l0*sv/C)**2+ws**2); g=np.zeros(len(w)); a,b=np.searchsorted(w,(l0-7*s,l0+7*s)); g[a:b]=np.exp(-0.5*((w[a:b]-l0)/s)**2)/(s*np.sqrt(2*np.pi)); return g
