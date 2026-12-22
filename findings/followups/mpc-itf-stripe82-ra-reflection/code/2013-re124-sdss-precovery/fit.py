from orbit import *
import erfa
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
arc=206264.806247
ssbmu=gm.sum()
codes={}
for l in open('sites.txt'):
 try:codes[l[:3]]=np.array([float(l[4:13]),float(l[13:21]),float(l[21:30])])
 except:pass
def obs(s,flip=False):
 rows=[]
 for l in s.splitlines():
  if len(l)<80: continue
  y,m,d=l[15:32].split();I=int(float(d))
  t=(pd.Timestamp(int(y),int(m),I)-pd.Timestamp('1858-11-17')).days+float(d)-I
  h,u,z=map(float,l[32:44].split());ra=15*(h+u/60+z/3600)
  i,u,z=map(float,l[45:56].split());dec=(i+u/60+z/3600)*(-1 if l[44]=='-' else 1)
  rows.append([l[5:12].strip(),l[77:80],t,360-ra if flip else ra,dec])
 return pd.DataFrame(rows,columns='id site mjd ra dec'.split())
def observer(t,site):
 tt=Time(t,format='mjd',scale='utc')
 ut=tt.utc.mjd
 theta=np.array([codes[k] for k in site]);long,rc,rs=theta.T
 ang=np.radians(long)
 v=np.array([rc*np.cos(ang),rc*np.sin(ang),rs]).T*(6378.137/au)
 Q=erfa.c2t06a(jd,tt.tt.mjd,jd,ut,0.,0.)
 geo=np.einsum('nji,nj->ni',Q,v)
 return tt.tdb.mjd,get(399,tt.tdb.mjd)+geo
def planets():
 t=np.arange(47000,62100,2.0)
 return CubicSpline(t,np.stack([get(p,t) for p in bodies],axis=1))
pl=planets()
def dyn(t,y):
 state=y.reshape(-1,6);r=pl(t)[None,:,:]-state[:,None,:3]
 g=(gm[None,:]/np.sum(r*r,axis=2)**1.5)[:,:,None]
 return np.hstack([state[:,3:],np.sum(g*r,axis=1)]).ravel()
def propagate(iv,t,o):
 state=iv.reshape(-1,6)
 out=np.empty((len(t),len(state),3))
 for mask,sign in [(t<epoch+0.6,-1),(t>=epoch+0.6,1)]:
  if mask.sum()==0:continue
  u=t[mask]
  sol=solve_ivp(dyn,(epoch,(u.min()-1 if sign<0 else u.max()+1)),state.ravel(),method='DOP853',rtol=1e-11,atol=1e-13,max_step=180,dense_output=True)
  l=np.zeros((len(u),len(state)))
  for _ in range(3):
   pos=sol.sol((u-l[:,0])).T.reshape(len(u),len(state),6)
   r=pos[:,:,:3]-o[mask,None,:]-pos[:,:,3:]*(l-l[:,[0]])[:,:,None]
   l=norm(r)/speed
  out[mask]=r/norm(r)[:,:,None]
 return out
def init(r):
 x,v=initial(pd.DataFrame([r]));return np.hstack([x.ravel(),v.ravel()])
def elems(y):
 x=y[...,:3]@ecl(np.eye(3)).T; v=y[...,3:]@ecl(np.eye(3)).T
 a=1/(2/norm(x)-norm(v)**2/ssbmu);h=np.cross(x,v);ecc=norm(np.cross(v,h)/ssbmu-x/norm(x)[...,None]);q=a*(1-ecc)
 return np.stack((a,q,ecc,np.degrees(np.arccos(h[...,2]/norm(h)))),axis=-1)
def calc(y,d):
 t,o=observer(d.mjd.values,d.site)
 a=np.deg2rad(d.ra.values);V=uv(d.ra.values,d.dec.values)
 U=np.stack([-np.sin(a),np.cos(a),a*0],axis=-1);W=np.cross(V,U)
 P=np.stack([U,W],axis=1)
 dy=np.array([1e-5]*3+[1e-9]*3)
 jitter=np.vstack([np.zeros(6),np.diag(dy),-np.diag(dy)])
 def fun(y):
  xyz=propagate(y+jitter,t,o)
  r=np.einsum('nmk,njk->njm',P,xyz)*arc
  return r[:,0,:],(r[:,1:7,:]-r[:,7:,:]).transpose(0,2,1)/(2*dy)
 return fun
def fit(y,d,wt=None,niter=6):
 if wt is None:wt=np.full(len(d),.16)
 fun=calc(y,d)
 for n in range(niter):
  r,J=fun(y)
  A=(J/wt[:,None,None]).reshape(-1,6);b=(r/wt[:,None]).ravel()
  dy=np.linalg.lstsq(A,-b,rcond=None)[0]
  if norm(A@dy)<1e-3 or n==niter-1:break
  y=y+dy
 cov=np.linalg.inv(A.T@A)
 rng=np.random.default_rng(183)
 samples=y+rng.normal(size=(500,6))@np.linalg.cholesky(cov).T
 return y,r,elems(y),elems(samples).std(0),norm(b)**2,cov
