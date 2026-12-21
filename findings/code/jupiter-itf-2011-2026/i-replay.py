"""Replay the two-apparition j1161c4 solution using its published state.
Run python i-replay.py /path/to/de440s.bsp with numpy, scipy, astropy and jplephem.
Kernel available from https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp
The second test refits 14 positions from this branch. The original search
for that subset used training data alone and is summarized in i-tests.json.
"""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
from pathlib import Path
import sys,csv,json
import numpy as np, erfa
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.utils import iers
from jplephem.spk import SPK
iers.conf.auto_download=False; iers.conf.auto_max_age=None
AU=149597870.7; C=173.14463267424; AS=180*3600/np.pi; DAY=86400.
gm=np.array([132712440041.9394,22031.86855,324858.592,403503.23550,42828.375816,126712764.10,37940584.8418,5794556.40,6836527.10,975.5])*DAY**2/AU**3
bodies=[10,1,2,3,4,5,6,7,8,9]
kernel=SPK.open(sys.argv[1]); grid=np.arange(60640,61070)
daily=np.empty((len(grid),len(bodies),6))
for i,b in enumerate(bodies):
 p,v=kernel[0,b].compute_and_differentiate(grid+2400000.5);daily[:,i,:3]=p.T/AU;daily[:,i,3:]=v.T/AU
def planets(t):
 k=int(np.floor(t))-grid[0];u=t-np.floor(t);a,b=daily[k:k+2]
 return a[:,:3]*(1-3*u*u+2*u**3)+a[:,3:]*(u-2*u*u+u**3)+b[:,:3]*(3*u*u-2*u**3)+b[:,3:]*(u**3-u*u)
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def sky(ra,dec):
 a,d=np.deg2rad(ra),np.deg2rad(dec)
 return np.stack([np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)],axis=-1)
sites={}
# Station constants from the MPC observatory code list
for line in ['269 289.309140.875510-0.482349','T09 204.523960.941711+0.337239']:
 lon,r,z=float(line[4:13]),float(line[13:21]),float(line[21:30])
 sites[line[:3]]=np.array([r*np.cos(np.radians(lon)),r*np.sin(np.radians(lon)),z])*6378.137/AU
def read(p):
 return list(csv.DictReader(p.open(encoding='utf8',newline=''))) if p.exists() else []
def setup(rows):
 t=Time([float(x['mjd_utc']) for x in rows],format='mjd',scale='utc')
 spin=erfa.c2t06a(t.tt.jd1,t.tt.jd2,t.ut1.jd1,t.ut1.jd2,np.zeros(len(t)),np.zeros(len(t)))
 ob=(kernel[0,3].compute(t.tdb.jd)+kernel[3,399].compute(t.tdb.jd)).T/AU
 ob+=np.einsum('nji,nj->ni',spin,np.array([sites[x['stn']] for x in rows]))
 u=sky([float(x['ra_deg']) for x in rows],[float(x['dec_deg']) for x in rows])
 east=unit(np.cross([0.,0.,1.],u));bas=np.stack([east,np.cross(u,east)],axis=1)
 return t.tdb.mjd,ob,u,bas
eye=np.eye(3)
class Model:
 def __init__(self):
  self.p=5;self.mu=gm[self.p];self.other=np.arange(len(gm))!=self.p
  self.pole=sky(268.056595,64.495303)
  mq=np.array([5959.916,3202.712,9887.833,7179.283]);aq=np.array([421800,671100,1070400,1882700])
  self.q=(.0146965735*71492**2*(126686534.9/126712764.1)+np.sum(mq*aq**2)/(2*126712764.1))/AU**2
 def rhs(self,t,y):
  x=y[:3];r=np.linalg.norm(x);ps=planets(t);d=ps[self.other]-ps[self.p];v=d-x;v2=np.sum(v*v,axis=1)
  w=gm[self.other]/v2**1.5
  a=-self.mu*x/r**3+np.sum(w[:,None]*v-(gm[self.other]/np.sum(d*d,axis=1)**1.5)[:,None]*d,axis=0)
  grad=self.mu/r**3*(3*np.outer(x,x)/r**2-eye)+3*(v.T*(w/v2))@v-w.sum()*eye
  if self.q:
   z=x@self.pole;g=5*z*z/r**2-1;b=g*x-2*z*self.pole;fac=1.5*self.mu*self.q/r**5
   a+=fac*b
   grad+=fac*(g*eye+np.outer(x,10*z*self.pole/r**2-10*z*z*x/r**4)-2*np.outer(self.pole,self.pole)-5*np.outer(b,x)/r**2)
  phi=y[6:].reshape(6,6)
  return np.r_[y[3:6],a,phi[3:].ravel(),(grad@phi[:3]).ravel()]
 def pred(self,ep,st,tdb,ob,rtol=2e-10):
  init=np.r_[st,np.eye(6).ravel()]
  ends=[min(tdb.min()-.13,ep-.01),max(tdb.max()+.01,ep+.01)]
  sols=[solve_ivp(self.rhs,(ep,end),init,method='DOP853',rtol=rtol,atol=rtol*.001,dense_output=True) for end in ends]
  if not all(s.success for s in sols):raise RuntimeError('integration failed')
  delay=np.zeros(len(tdb))
  for _ in range(5):
   te=tdb-delay
   y=np.array([sols[int(t>=ep)].sol(t) for t in te])
   pos=kernel[0,self.p].compute(te+2400000.5).T/AU
   vec=pos+y[:,:3]-ob;dist=np.linalg.norm(vec,axis=1);delay=dist/C
  u=vec/dist[:,None]
  _,vel=kernel[0,self.p].compute_and_differentiate(te+2400000.5);vel=vel.T/AU+y[:,3:6]
  jac=y[:,6:].reshape(-1,6,6)[:,:3]
  dte=-np.einsum('ni,nij->nj',u,jac)/(C+np.sum(u*vel,axis=1))[:,None]
  jac+=vel[:,:,None]*dte[:,None,:]
  jac=(jac-u[:,:,None]*np.einsum('ni,nij->nj',u,jac)[:,None,:])/dist[:,None,None]*AS
  return u,jac
 def res(self,ep,st,arr,rtol=2e-10):
  t,ob,u,bas=arr
  pr,j=self.pred(ep,st,t,ob,rtol)
  return np.einsum('nij,nj->ni',bas,u-pr)*AS,-np.einsum('nik,nkj->nij',bas,j).reshape(-1,6)
 def fit(self,ep,st,arr,maxeval=10):
  st=np.array(st,float);scale=np.array([.001]*3+[.00001]*3);cache=[None,None,None]
  def calc(x):
   if cache[0] is None or not np.array_equal(cache[0],x):
    cache[:]=[x.copy(),*self.res(ep,st+x*scale,arr)]
   return cache[1],cache[2]
  ans=least_squares(lambda x:calc(x)[0].ravel(),np.zeros(6),jac=lambda x:calc(x)[1]*scale,max_nfev=maxeval,ftol=1e-9,xtol=1e-9,gtol=1e-8,x_scale='jac')
  s=st+ans.x*scale;r,j=self.res(ep,s,arr)
  _,sv,vh=np.linalg.svd(j,full_matrices=False)
  cov=(vh.T/np.maximum(sv,1e-30)**2)@vh*(np.sum(r*r)/max(1,r.size-6))
  return s,r,cov,{'success':bool(ans.success),'message':str(ans.message),'nfev':int(ans.nfev),'condition_number':float(sv[0]/max(sv[-1],1e-30))}

def rms(rr):
 return np.sqrt(np.mean(np.sum(rr*rr,axis=1)))
folder=Path(__file__).resolve().parent
parameters=json.loads((folder/'orbits.json').read_text())['solutions']['I']
records=[dict(a,stn=a['station']) for a in read(folder/'observations.csv') if a['case']=='I']
arr=setup(records)
model=Model()
epoch=parameters['epoch_mjd_tdb']
state=np.asarray(parameters['state_au_au_per_day'])
original,_=model.res(epoch,state,arr)
print('Full orbit, arcsec RMS',rms(original))
assert abs(rms(original)-parameters['radial_rms_arcsec']) < .001
mask=np.asarray([float(a['mjd_utc'])<61060 for a in records])
assert mask.sum()==14 and len(records)==19
x,train,_,fit=model.fit(epoch,state,tuple(a[mask] for a in arr))
held,_=model.res(epoch,x,tuple(a[~mask] for a in arr))
print('Refit on 14 positions, arcsec RMS',rms(train))
print('Jan 20-21 predictions, arcsec RMS',rms(held))
assert fit['success'] and abs(rms(held)-.254344)<.002
kernel.close()
