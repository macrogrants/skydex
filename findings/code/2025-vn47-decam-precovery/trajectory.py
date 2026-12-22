from geometry import *
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from functools import lru_cache
# ICRS, AU and days. Solar and planetary-system GMs
gm=np.array([2.9591220828559115e-4,4.9125001948893e-11,7.2434523326441e-10,8.9970113901999e-10,9.5495486955508e-11,2.8253458408339e-7,8.459706073245e-8,1.292024825783e-8,1.524357347885e-8])
ep=61200.;dayzero=2400000.5
@lru_cache(maxsize=1)
def ephem():
 ts=np.arange(46000,62004,2)
 return CubicSpline(ts,np.array([k[0,p].compute(ts+dayzero).T for p in [10,1,2,3,4,5,6,7,8]]).transpose((1,0,2))/au)
def start(name):
 line=next(l for l in open('outer.txt') if l[166:194].replace(' ','').strip()==name)
 assert line[20:25]=='K2669'
 M,w,O,i,e,n,a=map(float,line[26:103].split())
 M,w,O,i=np.radians([M,w,O,i]);E=M
 for _ in range(16):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 c,s=np.cos,np.sin
 P=np.array([c(w)*c(O)-s(w)*s(O)*c(i),c(w)*s(O)+s(w)*c(O)*c(i),s(w)*s(i)])
 Q=np.array([-s(w)*c(O)-c(w)*s(O)*c(i),-s(w)*s(O)+c(w)*c(O)*c(i),c(w)*s(i)])
 ob=np.radians(84381.448/3600);mat=np.array([[1,0,0],[0,c(ob),-s(ob)],[0,s(ob),c(ob)]])
 p,v=k[0,10].compute_and_differentiate(ep+dayzero)
 return np.r_[p/au+mat@(a*(c(E)-e)*P+a*np.sqrt(1-e*e)*s(E)*Q),v/au+mat@(np.sqrt(gm[0]/a)/(1-e*c(E))*(-s(E)*P+np.sqrt(1-e*e)*c(E)*Q))]
def mpc(lines):
 data=[]
 for l in lines:
  if len(l)<80:continue
  date=Time(l[15:25].replace(' ','-')).mjd+float('0'+l[25:32].strip())
  r=15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600)
  d=(int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600)*(-1 if l[44]=='-' else 1)
  data.append([date,r,d,l[77:80],float(l[65:70].strip() or 'nan'),l[70]])
 return pd.DataFrame(data,columns=['mjd','ra','dec','site','mag','band'])
def direction(state,t,observer,t0=ep):
 t=np.asarray(t)
 pp=ephem()
 def rhs(time,s):
  d=pp(time)-s[:3]
  return np.concatenate([s[3:],np.sum((gm/(d*d).sum(1)**1.5)[:,None]*d,axis=0)])
 delay=np.zeros_like(t)
 p=observer.copy()
 for sign in [-1,1]:
  sel=(t-t0)*sign>=0 if sign==1 else (t-t0)<0
  if not sel.any():continue
  sol=solve_ivp(rhs,(t0,t0+sign*(5+abs(t[sel]-t0).max())),state,rtol=3e-12,atol=3e-14,dense_output=True,method='DOP853',max_step=100.)
  for _ in range(4):
   p[sel]=sol.sol(t[sel]-delay[sel])[:3].T-observer[sel]
   delay[sel]=norm(p[sel])/light
 return unit(p)
def setup(df):
 r=obs(df.mjd.to_numpy(),df.site.astype('S3').to_numpy(),False)[0]
 t=Time(df.mjd.to_numpy(),format='mjd').tdb.mjd
 return t,r
def elements(s):
 r,v=s[:3],s[3:];L=np.cross(r,v);a=1/(2/norm(r)-v@v/sum(gm));e=norm(np.cross(v,L)/sum(gm)-unit(r))
 return np.array([a,e,a*(1-e),np.degrees(np.arccos(unit(L)@[0,-.397777,.917482]))])
def residuals(df,st,epoch=ep):
 u,x,y=basis(df.ra.to_numpy(),df.dec.to_numpy())
 t,r=setup(df);v=direction(st,t,r,epoch)-u
 return np.stack([dot(v,x),dot(v,y)],1)*sec
def fit(df,init,epoch=ep,sig=.1):
 u,x,y=basis(df.ra.to_numpy(),df.dec.to_numpy())
 t,r=setup(df);scale=np.r_[np.ones(3),np.ones(3)/2400]
 def f(d):
  v=direction(init+scale*d,t,r,epoch)-u
  return np.stack([dot(v,x),dot(v,y)],1).ravel()*sec/np.repeat(np.broadcast_to(sig,len(t)),2)
 def jac(d):
  z=f(d)
  return np.array([(f(d+h)-z)/.00000025 for h in np.eye(6)*.00000025]).T
 z=least_squares(f,np.zeros(6),jac=jac,x_scale='jac',max_nfev=25,xtol=2.e-9)
 return init+scale*z.x,np.linalg.pinv(z.jac.T@z.jac)*np.outer(scale,scale)
def angles(u):
 return np.degrees(np.arctan2(u[:,1],u[:,0]))%360,np.degrees(np.arcsin(u[:,2]))
