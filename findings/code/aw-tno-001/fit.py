"""Standalone fit with barycentric Cartesian state, variational equations, DOP853, JPL DE440s, ERFA Earth rotation.
No functions or states from the original orbit code are used to fit the observations."""
import numpy as np,pandas as pd
from pathlib import Path
import json,datetime,hashlib,erfa
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from jplephem.spk import SPK
import sys
root=Path(__file__).resolve().parent
if len(sys.argv)!=2:
 raise SystemExit("Supply the path to JPL de440s.bsp as the only argument.")
spk=SPK.open(sys.argv[1])
au=149597870.7;epoch=58791.33402500747;day=86400.;deg=np.pi/180;arc=206264.80624709636;light=299792.458*day/au
def bary(idx,t,der=False):
 target=spk[0,idx] if idx<100 else spk[3,idx]
 if der:
  p,v=target.compute_and_differentiate(2400000.5,t)
  return np.r_[p,v]/au
 return target.compute(2400000.5,t).T/au
gm=1.3271244004127942e11*day**2/au**3
mass=gm/np.array([1,6023600,408523.72,328900.56,3098703.59,1047.34863,3497.9018,22902.98,19412.24])
# The Earth-Moon barycentre suffices for distant-body acceleration. For parallax use the Earth's centre.
knots=np.arange(55500.,62000.,1.0)
bodies=CubicSpline(knots,np.array([bary(k,knots) for k in [10,1,2,3,4,5,6,7,8]]).transpose(1,0,2))
sun=bary(10,epoch,True)
def clock(t):
 t=np.asarray(t);dj=np.broadcast_to(2400000.5,t.shape)
 a,b=erfa.utctai(dj,t);a,b=erfa.taitt(a,b)
 return a-2400000.5+b+erfa.dtdb(a,b,t%1,0.,0.,0.)/day
def observers(utc,site):
 t=np.array(utc);tt=clock(t)
 stations={'W84':(-70.80642,.865572,-.499793),'T09':(-155.47602,.941706,.337237),'500':(0.,0.,0.)}
 sites=np.broadcast_to(site,t.shape)
 pos=np.array([stations[k] for k in sites])
 l=pos[:,0]*deg
 fixed=np.c_[np.cos(l)*pos[:,1],np.sin(l)*pos[:,1],pos[:,2]]*(6378.137/au)
 c=erfa.c2t06a(2400000.5,tt,2400000.5,t,0.,0.)
 return bary(3,tt)+bary(399,tt)+np.einsum('nji,nj->ni',c,fixed)
def rhs(t,u):
 q=u[:3]-bodies(t);r2=np.sum(q*q,axis=1)
 m=mass*r2**-1.5;acc=-m@q
 A=(q.T*(3*m/r2))@q-np.eye(3)*m.sum()
 mat=u[6:].reshape(6,6)
 return np.concatenate((u[3:6],acc,mat[3:].ravel(),(A@mat[:3]).ravel()))
def trajectory(q,tlim,step=55.):
 init=np.r_[q,np.eye(6).ravel()]
 p={}
 for sign,tgt in [(-1,min(tlim)-2),(1,max(tlim)+1)]:
  if sign*(tgt-epoch)<0:continue
  r=solve_ivp(rhs,(epoch,tgt),init,method='DOP853',rtol=1.e-11,atol=3.e-14,dense_output=True,max_step=step)
  assert r.success
  p[sign]=r.sol
 def calc(t):
  z=np.empty((len(t),42))
  for s,m in [(-1,t<epoch),(1,t>=epoch)]:
   if np.any(m):z[m]=p[s](t[m]).T
  return z
 return calc
def sky(q,t,observer,step=55.):
 t=clock(t);calc=trajectory(q,t,step)
 lighttime=.26
 for _ in range(4):
  full=calc(t-lighttime)
  u=full[:,:3]-observer;rho=np.linalg.norm(u,axis=1)
  lighttime=rho/light
 n=u/rho[:,None];vel=full[:,3:6]
 ra=np.arctan2(n[:,1],n[:,0])%(2*np.pi)
 dec=np.arctan2(n[:,2],np.hypot(n[:,0],n[:,1]))
 east=np.c_[-np.sin(ra),np.cos(ra),np.zeros_like(ra)]
 north=np.cross(n,east)
 m=np.stack((east,north),axis=1)
 m-=((m@vel[:,:,None])/(light+np.sum(n*vel,axis=1))[:,None,None])*n[:,None,:]
 jac=m@full[:,6:24].reshape(-1,3,6)*(arc/rho)[:,None,None]
 return np.c_[ra,dec]/deg,jac
def odeproj(q,t,site='W84',step=55.):return sky(q,np.asarray(t),observers(t,site),step)[0]
def residual(y,p):
 return (y-p)*np.c_[np.cos(y[:,1]*deg),np.ones(len(y))]*3600
def mpc_rows():
 obs=[]
 for l in (root/'subaru-2019.txt').read_text().splitlines():
  y,m,day=l[15:32].split()
  tm=(datetime.date(int(y),int(m),1)-datetime.date(1858,11,17)).days+float(day)-1
  h,i,s=map(float,l[32:44].split());d,mm,ss=map(float,l[44:56].split())
  obs.append(dict(t=tm,ra=15*(h+i/60+s/3600),dec=np.sign(d)*(abs(d)+mm/60+ss/3600),site=l[-3:],id=l[5:12],sigma=.16))
 return pd.DataFrame(obs)
def hsc_rows():
 e=pd.read_csv(root/'early-peaks.csv')
 return pd.DataFrame(dict(t=e.mid_mjd_utc,ra=e.ra_peak_deg,dec=e.dec_peak_deg,site='T09',id=e.visit.astype(str),sigma=.16))
def solve(d,start=None):
 if start is None:
  # A deliberately rounded, distant, moderately inclined prograde initial state.
  start=np.r_[36.,27.,-3.,-.001,.002,.001]+sun
 q=start.copy();t=d.t.to_numpy();obs=observers(t,d.site)
 y=d[['ra','dec']].values
 for k in range(12):
  p,J=sky(q,t,obs)
  r=residual(y,p)
  A=(J/d.sigma.values[:,None,None]).reshape(-1,6)
  dr=(r/d.sigma.values[:,None]).ravel()
  step=np.linalg.lstsq(A,dr,rcond=None)[0]
  if np.max(np.abs(A@step))<2.e-6:break
  q+=step
 else:print("iteration check",np.max(np.abs(A@step)))
 cov=np.linalg.inv(A.T@A)
 return q,cov,r
def elements(state):
 # Heliocentric osculating elements, J2000 ecliptic.
 R=erfa.ecm06(2451545.,0.)
 p=R@state[:3];v=R@state[3:]
 h=np.cross(p,v);d=np.linalg.norm(p);a=1/(2/d-v@v/gm)
 e=np.linalg.norm(np.cross(v,h)/gm-p/d)
 i=np.arccos(h[2]/np.linalg.norm(h))/deg
 return dict(a_au=a,q_au=a*(1-e),e=e,i_deg=i,r_au=d)

def orbital_angles(state):
 R=erfa.ecm06(2451545.,0.)
 p=R@state[:3]
 v=R@state[3:]
 h=np.cross(p,v)
 h_hat=h/np.linalg.norm(h)
 node=np.cross([0.,0.,1.],h)
 node/=np.linalg.norm(node)
 evec=np.cross(v,h)/gm-p/np.linalg.norm(p)
 e=np.linalg.norm(evec)
 ehat=evec/e
 peri=np.arctan2(ehat@np.cross(h_hat,node),ehat@node)
 lon=np.arctan2(node[1],node[0])
 a=elements(state)['a_au']
 E=np.arctan2((p@v)/np.sqrt(gm*a),1-np.linalg.norm(p)/a)
 M=E-e*np.sin(E)
 return dict(node=float((lon/deg)%360),peri=float((peri/deg)%360),M0=float((M/deg)%360),n=float(np.sqrt(gm/a**3)/deg),epoch=2400000.5+epoch)

solutions=[]
data=mpc_rows()
assert len(data)==36 and data.id.nunique()==9 and data.t.astype(int).nunique()==8
for label,df in [('2019 only',data),('With six candidate peaks',pd.concat([data,hsc_rows()],ignore_index=True))]:
 q,cov,res=solve(df)
 solutions.append(q)
 print(label,len(df),df.t.max()-df.t.min(),'days')
 stats=elements(q-sun)
 stats.update(orbital_angles(q-sun))
 stats['rms_arcsec']=np.sqrt(np.mean(np.sum(res**2,axis=1)))
 print(json.dumps({k:float(v) for k,v in stats.items()}))
 if label=='2019 only':
  for day,h in data.groupby(data.t.astype(int)):
   qt,_,_=solve(data[data.t.astype(int)!=day],q)
   r=residual(h[['ra','dec']].values,odeproj(qt,h.t.to_numpy(),h.site))
   print('Held out MJD',day,'RMS',np.sqrt(np.mean(np.sum(r*r,axis=1))))


# Compare the nominal trajectories with the checker flags at their own epochs.
near=pd.read_csv(root/'proximity.csv').dropna(subset=['epoch'])
for vector,column in zip(solutions,['fit2019_separation_deg','extended_separation_deg']):
 xy=odeproj(vector,near.epoch.to_numpy(),'500')
 lon,lat=xy.T*deg
 alpha,delta=near[['ra','dec']].to_numpy().T*deg
 cosine=np.cos(lat)*np.cos(delta)*np.cos(lon-alpha)+np.sin(lat)*np.sin(delta)
 sep=np.arccos(np.clip(cosine,-1.,1.))/deg
 print(column, 'minimum', np.min(sep), 'deg')
 np.testing.assert_allclose(sep,near[column].to_numpy(),rtol=0.,atol=.002)
