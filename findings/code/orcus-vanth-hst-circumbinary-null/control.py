import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage as nd
from scipy.optimize import least_squares
import sys,glob
from pathlib import Path
E,N=np.array([[226,-111],[-258,-5],[-6,-243],[-36,240],[53,240],[-30,-244]]).T
T=np.array([54039.869,54043.866,54051.079,54055.589,54065.646,54079.836]); di=np.array([48.07515,48.01299,47.89795,47.82439,47.6596,47.43310]); scale=di*149597871/206264806
# Time corrected to emission, constant offset irrelevant
t=T-(di-di[0])/173.145
ang=(t-t[0])*2*np.pi/9.5393
z=np.array([np.cos(ang),np.sin(ang)]);B=np.array([E,N])*scale
A=np.linalg.lstsq(z.T,B.T,rcond=None)[0].T/8980
step=850.; C=384; y,x=np.mgrid[-C:C+1,-C:C+1]; bc=.137
xy=B/step
from twist import prep,mc,robust
print('A:',A,'time',t.mean(),'ratio',np.linalg.svd(A)[1], 'model residual mas',np.sqrt(np.mean(((B-A@z*8980)/scale)**2)))
print('scale',scale,'period at radii',[(a,2*np.pi*np.sqrt(a**3/42.1816)/86400) for a in [20000,30000,50000,100000,200000,300000]])
vc=[];fc=[]
for k in range(len(glob.glob('visit?.npz'))):
 f,psf,rad,med,sig=prep(k); center=bc*xy[:,k]
 pred=center+(1-bc)*8980/step*(A@z[:,k]);fixed=center+(1-bc)*xy[:,0]
 def val(p):return float(mc(f,[[C+p[1]],[C+p[0]]],order=3)[0]/psf.max())
 vc.append(val(pred));fc.append(val(fixed));print(k,'predicted, observed, fixed',np.round([val(pred),val(xy[:,k]),val(fixed)],5))
print('twist and fixed',np.mean(vc),np.mean(fc))
