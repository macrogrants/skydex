import numpy as np,zipfile,io,csv
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
def run(path,f,g,ra,dec):
 with zipfile.ZipFile(path) as z:
  with fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
   r=h[1].data;t=r['TIME'].astype(float);y=r['FLUX'].astype(float)
   print(path,WCS(h[2].header).world_to_pixel_values(ra,dec),flush=True)
   ok=(r['QUALITY']==0)&np.isfinite(t)&np.isfinite(y).all((1,2))
 t=t[ok];y=y[ok].reshape(-1,49)
 x,j=np.indices((7,7)).reshape(2,-1);d=np.maximum(abs(x-3),abs(j-3))
 sky=np.median(y[:,d==3],axis=1)
 y-=sky[:,None];y=np.column_stack([y,y[:,d<2].sum(1)])
 def estimate(t,y):
  a=t[:,None]*2*np.pi*np.array([f,2*f,3*f,4*f,g])
  X=np.column_stack([np.sin(a),np.cos(a)])
  b=np.floor(t*2).astype(int);b-=b.min()
  def center(A):
   avg=np.zeros((b.max()+1,A.shape[1]));np.add.at(avg,b,A)
   return A-avg[b]/np.bincount(b)[b,None]
  X=center(X);Y=center(y);C=np.linalg.inv(X.T@X);B=C@X.T@Y;e=Y-X@B
  return B[:5]+1j*B[5:],e,np.std(e[:,-1])*np.sqrt(C[4,4]),X,Y,b
 B,e,_,_,_,_=estimate(t,y)
 good=np.abs(e[:,-1])<7*1.4826*np.median(abs(e[:,-1]))
 t=t[good];B,e,s,X,Y,b=estimate(t,y[good])
 amps=abs(B);p=np.argmax(amps[0,:49]);q=np.argmax(amps[4,:49])
 jack=[]
 for k in np.unique(b//2):
  m=(b//2)!=k;c=np.linalg.solve(X[m].T@X[m],X[m].T@Y[m,-1])
  jack.append(c[4]+1j*c[9])
 np.savez(str(path)+'.npz',B=B,t=t,partial=e[:,-1]+X[:,[4,9]]@np.array([B[4,-1].real,B[4,-1].imag]),jack=jack)
 return [str(path),len(t),t.min(),t.max(),amps[0,-1],amps[4,-1],s,amps[4,-1]/s,np.angle(B[4,-1])/2/np.pi,p,q,np.std(jack)*np.sqrt(len(jack)-1),np.angle(B[0,-1])/2/np.pi]
