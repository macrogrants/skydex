from modes import *
from scipy.optimize import least_squares
f,g=10.395207776641382,12.925144925411754
z=pd.read_csv(next(Path('ds').glob('*054829*csv')))
print(z.groupby(['filtercode','oid']).agg({'hjd':['min','max','size'],'ra':'median','dec':'median'}).to_string())
def matrix(t,f,g):
 a=2*np.pi*t[:,None]*np.array([f,2*f,3*f,4*f,g,2*f-g,f+g,f-g])
 return np.column_stack([np.ones(len(t)),np.sin(a),np.cos(a)])
def model(t,y,p):
 X=matrix(t,*p);b=np.linalg.lstsq(X,y,rcond=None)[0];return y-X@b,b[1:9]+1j*b[9:]
rng=np.random.default_rng(4612)
for band in ['zr','zg']:
 t,y=data(z,band);t+=1000.0008
 def solve(t,y):return least_squares(lambda p:model(t,y,p)[0],[f,g],bounds=([f-.0002,g-.0002],[f+.0002,g+.0002]),xtol=1e-11).x
 best=solve(t,y)
 day=(t//7).astype(int);blocks=[np.flatnonzero(day==k) for k in np.unique(day)]
 boot=[solve(t[m],y[m]) for m in [np.concatenate([blocks[j] for j in rng.integers(len(blocks),size=len(blocks))]) for _ in range(120)]]
 print(band,best,'7d bootstrap std',np.std(boot,axis=0),'flux amplitudes',abs(model(t,10**(-.4*y)-1,[f,g])[1]),flush=True)
 for oid in z[z.filtercode==band].oid.unique():
  a,b=data(z[z.oid==oid],band)
  if len(a)<80:continue
  e,c=model(a+1000.0008,-b,[f,g]);print(oid,len(a),abs(c[4]),np.angle(c[4])/2/np.pi)
if Path('fifth/ztfneighbors').exists():
 n=pd.read_csv('fifth/ztfneighbors')
 for (band,oid),r in n.groupby(['filtercode','oid']):
  t,y=data(r,band)
  if len(t)<100:continue
  e,b=model(t+1000.0008,-y,[f,g]);print('field',band,oid,len(t),round(np.hypot((r.ra.median()-60.40522)*.523,r.dec.median()-58.47299)*3600,2),round(abs(b[4])*1000,2),round(abs(b[4])/np.std(e)*np.sqrt(len(t)/2),1))
