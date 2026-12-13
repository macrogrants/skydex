from test import *
import zipfile,io,pandas as pd
from astropy.io import fits
_,f,g,_=targets['czev']
def matrix(t):
 a=t[:,None]*np.array([f,2*f,3*f,4*f,g,2*g,2*f-g,g-f,f+g])*2*np.pi
 return np.column_stack([np.sin(a),np.cos(a)])
def center(A,b):
 _,i=np.unique(b,return_inverse=True)
 m=np.zeros((i.max()+1,A.shape[1]));np.add.at(m,i,A)
 return A-m[i]/np.bincount(i)[i,None]
def estimate(label,t,y,groups,days):
 A=center(np.column_stack([matrix(t),y]),groups)
 X=A[:,:-1];v=A[:,-1]
 def fit(x,b):
  c=np.linalg.solve(x.T@x,x.T@b);return c[:9]+1j*c[9:]
 c=fit(X,v);D=np.unique(days)
 J=np.array([fit(X[days!=d],v[days!=d]) for d in D])
 s=J.std(axis=0)*np.sqrt(len(D)-1)
 print(label,len(y),'ratio',np.round(abs(c[[4,7,8]])/abs(c[0]),4),'phase',np.round(np.angle(c[[4,7,8]])/2/np.pi,3),'sn',np.round(abs(c[[4,7,8]])/s[[4,7,8]],2))
 for j in [0,4,6,7,8]:results.append(dict(series=label,n=len(y),freq_index=j,A=abs(c[j]),error=s[j],ratio=abs(c[j])/abs(c[0]),phase=np.angle(c[j])/2/np.pi,snr=abs(c[j])/s[j]))
results=[]
z=pd.read_csv(root.parent/'fifth/dr24.csv')
for band in ['zr','zg']:
 a=z[(z.filtercode==band)&(z.catflags==0)&(z.magerr<.06)&(z.magerr>0)].drop_duplicates('expid')
 a=a.groupby('oid').filter(lambda q:len(q)>=20);t=a.hjd.values-2456999.9992;y=10**(-.4*(a.mag-a.groupby('oid').mag.transform('median')).values)
 for name,mask in [('full',np.ones(len(t),bool))]+[(str(oid),a.oid.values==oid) for oid in a.oid.unique()]+[(str(k),np.floor((t-1100)/365.25)==k) for k in range(8)]:
  if sum(mask)>=60:estimate(band+name,t[mask],y[mask],a.oid.values[mask],np.floor(t[mask]))
for p in sorted((root.parent/'fifth').glob('*.zip'))+[root/'s1751.zip']:
 with zipfile.ZipFile(p) as z:
  with fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
   r=h[1].data;t=r['TIME'].astype(float);y=r['FLUX'].astype(float)
   ok=(r['QUALITY']==0)&np.isfinite(t)&np.isfinite(y).all((1,2))
 t=t[ok];y=y[ok].reshape(-1,49);x,j=np.indices((7,7)).reshape(2,-1);d=np.maximum(abs(x-3),abs(j-3))
 y=(y-np.median(y[:,d==3],axis=1)[:,None])[:,d<2].sum(1)
 b=np.floor(t*2);A=center(np.column_stack([matrix(t),y]),b);e=A[:,-1]-A[:,:-1]@np.linalg.lstsq(A[:,:-1],A[:,-1],rcond=None)[0]
 good=abs(e)<7*1.4826*np.median(abs(e))
 estimate(p.stem,t[good],y[good],b[good],np.floor(t[good]))
pd.DataFrame(results).to_csv(root/'combination.csv',index=False)

