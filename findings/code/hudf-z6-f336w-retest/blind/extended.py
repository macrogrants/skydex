# light fraction of a round exponential source (half-light radius rh) inside 0.15 and 0.30 arcsec, F336W, STScI light-fraction table as the star profile
import numpy as np
from scipy.signal import fftconvolve
r=[l.split(',') for l in open('data/psf/ee2.csv')]; rad=np.array([0]+[float(a.split('#')[1]) for a in r[0][2:]]); ee=[np.array([0]+[float(a) for a in q[2:]]) for q in r if q[0]=='F336W'][0]
s=.01; n=301; yy,xx=(np.indices((n,n))-n//2)*s; R=np.hypot(xx,yy); ed=np.arange(0,2.2,s); prof=np.diff(np.interp(ed,rad,ee))/(np.pi*np.diff(ed**2)); psf=np.interp(R,ed[:-1]+s/2,prof)*s*s
for rh in (0.,.05,.1,.15,.2):
    if rh==0: im=psf
    else: d=np.exp(-R/(rh/1.678)); im=fftconvolve(psf,d/d.sum(),mode='same')
    print('half-light radius',rh,'light in 0.15, 0.30:',[round(float(im[R<=q].sum()),3) for q in (.15,.3)],'-> 28.52 mag gives nJy',[round(float(im[R<=q].sum())*14.19,1) for q in (.15,.3)])
