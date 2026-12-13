from test import *
from astropy.io import fits
import zipfile,io
_,f,g,p=targets['czev']
with zipfile.ZipFile(root/'s1751.zip') as z:
 with fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
  r=h[1].data;t=r['TIME'].astype(float);y=r['FLUX'].astype(float)
  ok=(r['QUALITY']==0)&np.isfinite(t)&np.isfinite(y).all((1,2))
y=y[ok].reshape(-1,49);t=t[ok]
a,b=np.indices((7,7)).reshape(2,-1);d=np.maximum(abs(a-3),abs(b-3))
sky=np.median(y[:,d==3],axis=1)
D=(np.floor(2*t)-np.floor(2*t.min()))//2;_,inv=np.unique(np.floor(2*t),return_inverse=True)
def detrend(v):
 return v-np.bincount(inv,weights=v)[inv]/np.bincount(inv)[inv]
w=2*np.pi*t[:,None]*np.array([f,2*f,3*f,4*f,g])
X=np.column_stack([np.sin(w),np.cos(w)])
A=np.column_stack([detrend(x) for x in X.T]);P=np.linalg.pinv(A)
def measure(v):
 Y=detrend(v);e=Y-A@(P@Y);m=abs(e)<7*1.4826*np.median(abs(e))
 def fit(m):
  # half-day centered on retained points
  ind=inv[m];z=np.column_stack([X[m],v[m]]);M=np.zeros((ind.max()+1,11));np.add.at(M,ind,z)
  z-=M[ind]/np.bincount(ind)[ind,None]
  c=np.linalg.lstsq(z[:,:-1],z[:,-1],rcond=None)[0];return c[:5]+1j*c[5:]
 c=fit(m);j=[fit(m&(D!=k))[-1] for k in np.unique(D[m])]
 return c[0],c[-1],np.std(j)*np.sqrt(len(j)-1)
for label,m in [('1px',np.arange(49)==31),('2x2',(a>=3)&(a<=4)&(b>=3)&(b<=4)),('5x5',d<=2),('3x3',d<=1)]:
 v=(y[:,m]-sky[:,None]).sum(1);B,C,s=measure(v)
 print(label,'primary,secondary,ratio,phase,error',abs(B),abs(C),abs(C/B),np.angle(C)/2/np.pi,s)
# Empirical sensitivity conditional on 3x3 aperture and phase. Remove fitted secondary, invert whole-day residuals.
baseline=v-X[:,[4,9]]@np.array([C.real,C.imag])
r=baseline-X@(P@detrend(baseline));days=np.unique(D)
from itertools import product
print(len(days),'days')
for ratio in [0,.10,.13713,.16,.21]:
 hits=[];sn=[]
 for signs in product([-1,1],repeat=len(days)):
  synthetic=baseline-r+r*np.array(signs)[np.searchsorted(days,D)]+abs(B)*ratio*np.sin(2*np.pi*(g*t+p))
  a,c,e=measure(synthetic);sn.append(abs(c)/e)
  hits.append(.1<=abs(c/a)<=.21 and abs((np.angle(c)/2/np.pi-p+.5)%1-.5)<.15 and abs(c)>5*e)
 print(ratio,sum(hits),len(hits),'median ratio to scatter',np.median(sn))

