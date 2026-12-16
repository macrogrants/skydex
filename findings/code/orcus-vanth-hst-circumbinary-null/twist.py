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
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
G=6.67430e-20; M=6.32e20
bins=[(20,30,.10),(30,50,.18),(50,100,.32),(100,200,.50),(200,300,.50)]
def grid(b):
 a,d,dr=b;l=a*1000/step;h=d*1000/step;nr=int(np.ceil((h-l)/dr));nt=int(np.ceil(2*np.pi*h/.8))
 return l,(h-l)/nr,nr,nt

def loc(k,r,phi,s):
 # Output reference phase maps back into each input (angles from fitted Vanth basis).
 angle=phi+s*(t[k]-t.mean())*86400*np.sqrt(G*M/(step*r)**3)
 u=r*np.cos(angle);v=r*np.sin(angle)
 return A[0,0]*u+A[0,1]*v+bc*xy[0,k], A[1,0]*u+A[1,1]*v+bc*xy[1,k]

def filt(im):return gf(im,1.)-gf(im,3.)
def robust(a,axis=None):
 q,m,p=np.percentile(a,[15.8655,50,84.1345],axis=axis);return m,(p-q)/2

def prep(k):
 im=np.load('visit%d.npz'%k)['im'];im=np.nan_to_num(im)
 r=np.hypot(x,y); f=filt(im)
 # Fixed sky and noise profile from rings about Orcus. Template = scaled Orcus core and first rings.
 template=filt(np.where(r<=6,im,0))[C-20:C+21,C-20:C+21]
 edges=np.r_[np.arange(16,42,2),np.arange(46,400,8)]
 median,sig=np.array([robust(f[(r>=l)&(r<h)]) for l,h in zip(edges[:-1],edges[1:])]).T
 rad=(edges[:-1]+edges[1:])/2
 return f,template,rad,median,sig

def inputs(data,r,phi,s,truth=None):
 values=[];sources=[]
 for k,(f,psf,rad,med,sig) in enumerate(data):
  X,Y=loc(k,r,phi,s);dist=np.hypot(X,Y)
  sigma=np.interp(dist,rad,sig)
  val=mc(f,[Y+C,X+C],order=1)
  values.append((val-np.interp(dist,rad,med))/sigma)
  if truth is not None:
   # Linear superposition: add a shifted, filtered PSF to each visit, before bilinear twist sampling.
   x0,y0=loc(k,*truth,s);u=np.floor(X);v=np.floor(Y); a=X-u;b=Y-v; signal=0.
   for i in [0,1]:
    for j in [0,1]:
     signal+=mc(psf,[20+v+j-y0,20+u+i-x0],order=3)*((1-a) if not i else a)*((1-b) if not j else b)
   sources.append(signal/sigma)
 return np.array(values),np.array(sources)

def score(v):
 # Cap largest positive contribution at second largest + 1.5 noise units
 high=np.partition(v,4,axis=0)[4:];total=(v.sum(0)-np.maximum(0,high[1]-high[0]-1.5))/np.sqrt(6.)
 return total

def test(v,center,scatter):
 z=(score(v)-center)/scatter
 support=((v>1).sum(0)>=4)&(v[::2].sum(0)>2*np.sqrt(3))&(v[1::2].sum(0)>2*np.sqrt(3))
 return z,support

def search(data,b,s,save=False):
 l,dr,nr,nt=grid(b);r=l+dr*(np.arange(nr)[:,None]+.5);phi=np.arange(nt)[None,:]*2*np.pi/nt
 v,_=inputs(data,r,phi,s);a=score(v);cen,sd=robust(a)
 z,ok=test(v,cen,sd);idx=np.unravel_index(np.where(ok,z,-np.inf).argmax(),z.shape)
 print('bin',b[0],'sense',s,'n',z.size,'median/std',round(cen,3),round(sd,3),'max',round(z.max(),2),'supported max',round(z[idx],2),'N6',np.sum((z>=6)&ok),'km',int(r[idx[0],0]*step),'phase',round(phi[0,idx[1]],3),'visits',v[:,idx[0],idx[1]].round(1),flush=True)
 if save:np.savez('map%d_%d'%(s,b[0]),z=z.astype('f'),ok=ok,cen=cen,sd=sd)
 return cen,sd
if __name__=='__main__':
 data=[prep(k) for k in range(6)]
 for s in [0,1,-1]:
  for b in bins:search(data,b,s,True)
