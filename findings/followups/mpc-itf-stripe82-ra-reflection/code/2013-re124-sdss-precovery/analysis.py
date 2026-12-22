import numpy as np,pandas as pd
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
R=np.arange(-9.,10.);GX,GY=np.meshgrid(R,R)
def center(im):
 def f(p):
  x,y,s,a,b=p
  return ((im-b)-a*np.exp(-((GX-x)**2+(GY-y)**2)/2/s**2))[2:-2,2:-2].ravel()
 p=least_squares(f,[0,0,2,1,0],bounds=([-5,-5,.9,0,-np.inf],[5,5,4,20,np.inf])).x
 return p
def run(test=True):
 d=pd.read_csv('measure.csv')
 obj=np.load('measure.npz')
 Z=obj['z'];I=obj['im']
 rng=np.random.default_rng(531)
 rows=[]
 for yr in [2005,2006,2007,0]:
  sel=d.held&((d.year==yr)|(yr==0))
  ni=I[sel].reshape(-1,2,19,19).mean(axis=1);nz=Z[sel].reshape(-1,2,1024).mean(axis=1)
  mid=np.median(ni,axis=0)
  par=center(mid)
  # Bootstraps use fixed Gaussian sigma of the seasonal fit and local Jacobian for speed
  x,y,s,a,b=par
  Gx=GX-x;Gy=GY-y;g=np.exp(-(Gx**2+Gy**2)/(2*s*s))
  J=np.stack([g*Gx*a/s**2,g*Gy*a/s**2,g,np.ones_like(g)],axis=-1)[2:-2,2:-2].reshape(-1,4)
  inv=np.linalg.pinv(J)
  pulls=[]
  for ids in rng.integers(0,len(ni),size=(1000,len(ni))):
   resid=(np.median(ni[ids],axis=0)-mid)[2:-2,2:-2]
   pulls.append(inv@resid.ravel())
  err=np.std(pulls,axis=0)
  scores=np.median(nz,axis=0)
  print(yr,len(ni),'center (dRA*,dDec)',y*.396,x*.396,'bootstrap',err[1]*.396,err[0]*.396,'pix s,amp',s,a,'scores',scores[0],scores[1:].max())
  rows.append([yr,len(ni),y*.396,x*.396,err[1]*.396,err[0]*.396,s,a,scores[0],scores[1:].max()])
 pd.DataFrame(rows,columns='year runs dRAcosDec_arcsec dDec_arcsec linearSE_RA linearSE_Dec width_px amplitude score max_control'.split()).to_csv('summary.csv',index=False)
if __name__=='__main__':run()
