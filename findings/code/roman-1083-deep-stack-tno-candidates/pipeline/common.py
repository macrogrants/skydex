import numpy as np, pandas as pd, asdf, glob, os, json
ROOT='/var/tmp/roman-deep'
NB=2044
TEST_OBJS={'wfi05':['OL-0158','OL-0173','OL-0566'],'wfi01':['OL-0107','OL-0704']}
def wdir(det): return f'{ROOT}/{det}'
def frames(det):
    F=pd.read_csv(wdir(det)+'/frames.csv').sort_values('epoch').reset_index(drop=True)
    tm=(F.mjd_utc_mid.min()+F.mjd_utc_mid.max())/2
    F['t_h']=(F.mjd_utc_mid-tm)*24
    return F, tm
def load_wcs(det,file):
    f=wdir(det)+'/wcs/'+file.replace('_cal.asdf','_wcs.asdf')
    af=asdf.open(f); return af.tree['roman']['wcs_l2']
def _psf():
    return sum(np.load(f'{ROOT}/psf_{f}.npy') for f in ['F146','F106','F158'])/3
def _place(a,oy,ox,M=240):
    n=a.shape[0]; cc=M//2; c=np.zeros((M,M)); c[cc+oy-n//2:cc+oy-n//2+n, cc+ox-n//2:cc+ox-n//2+n]=a; return c,cc
def kernel():
    """binned (2x2) matched-filter kernel: mean ePSF averaged over all sub-binned-pixel phases (also absorbs integer-shift rounding)"""
    a=_psf(); acc=np.zeros((7,7))
    for oy in range(-4,4):
        for ox in range(-4,4):
            c,cc=_place(a,oy,ox); r0=cc-28
            acc+=c[r0:r0+56,r0:r0+56].reshape(7,8,7,8).sum(axis=(1,3))
    return acc/acc.sum()
_PSF=None
def fake_stamp(dxn,dyn):
    """binned 9x9 stamp (sum~1 within stamp) centred at offset (dxn,dyn) NATIVE px from the centre binned pixel's centre"""
    global _PSF
    if _PSF is None: _PSF=_psf()
    c,cc=_place(_PSF,int(round(dyn*4)),int(round(dxn*4))); r0=cc-36
    return c[r0:r0+72,r0:r0+72].reshape(9,8,9,8).sum(axis=(1,3))
def jac_and_curv(det,F,tm,dcurv=35.0):
    """J: binned px per arcsec (2x2, columns = east, north); curv: (n,2) arcsec nonlinear parallax term for distance dcurv au"""
    mid=F.iloc[(F.t_h.abs()).idxmin()]
    w=load_wcs(det,mid.file)
    xc,yc=2044.,2044.
    ra0,de0=w.pixel_to_world_values(xc,yc)
    eps=1.0/3600
    x1,y1=w.world_to_pixel_values(ra0+eps/np.cos(np.radians(de0)),de0)
    x2,y2=w.world_to_pixel_values(ra0,de0+eps)
    J=np.array([[x1-xc,x2-xc],[y1-yc,y2-yc]])/2.0   # binned px per arcsec
    R=pd.read_csv('/workspace/roman-s3/products/roman_helio_tdb.csv')
    mjd=F.mjd_utc_mid.values+69.184/86400
    P=np.c_[[np.interp(mjd,R.mjd_tdb,R[c]) for c in 'xyz']].T
    Pm=np.array([np.interp(tm+69.184/86400,R.mjd_tdb,R[c]) for c in 'xyz'])
    Vm=np.array([np.interp(tm+69.184/86400,R.mjd_tdb,R[c]) for c in ['vx','vy','vz']])
    ra,de=np.radians(ra0),np.radians(de0)
    e=np.array([-np.sin(ra),np.cos(ra),0]); u=np.array([np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]); nn=np.cross(u,e)
    dt=(mjd-tm-69.184/86400)
    nl=P-Pm-np.outer(dt,Vm)
    curv=-np.c_[nl@e,nl@nn]/dcurv*206264.8
    return J,curv,(float(ra0),float(de0)),w
def node_grid(step=0.035, extra=True):
    s=np.load(f'{ROOT}/sim_i60.npy')
    g=np.unique(np.round(s[:,:2]/step).astype(int),axis=0)*step
    if extra:  # positive-test patch around Pinho E-004 (0.30,0.55 "/hr)
        ex=np.array([[x,y] for x in np.arange(0.20,0.41,step) for y in np.arange(0.45,0.66,step)])
        g=np.vstack([g,ex])
    return g
