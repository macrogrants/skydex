"""Scan-projected Kepler fit. Epoch is BJD 2457900 TDB."""
from scipy.optimize import least_squares,brentq
import numpy as np
from numpy import sin,cos,pi,sqrt
C=2*pi*149597870.7/86400
def mass(f,m):
 if not f>0 or not m>0: return np.nan
 return brentq(lambda x:x**3/(m+x)**2-f,0,2*(m+f)+1)
def xy(t,p,e,phi):
 m=2*pi*t/p + phi
 E=m+0.85*e*np.sign(sin(m))
 for j in range(8): E-=(E-e*sin(E)-m)/(1-e*cos(E))
 k=sqrt(1-e*e)
 return cos(E)-e,k*sin(E),k*k*cos(E)/(1-e*cos(E)),k*sin(E)/(1-e*cos(E))
def wls(y,sig,*cols):
 x=np.array(cols).T/sig[:,None]
 b=np.linalg.lstsq(x,y/sig,rcond=None)[0]
 return x@b-y/sig,b
def model(d,x,full=False):
 (t,y,s,l,h,pf),(t2,z,u)=d
 p,e,phi,i,node,om,a=x[:7]
 scale=x[7] if len(x)>7 else 1.
 X,Y,_,_=xy(t,p,e,phi)
 _,_,v,w=xy(t2,p,e,phi)
 al=(cos(om)*X-sin(om)*Y)*(h*cos(node)+l*sin(node)) + cos(i)*(sin(om)*X+cos(om)*Y)*(l*cos(node)-h*sin(node))
 r,b=wls(y,s,l,h,l*t/365,h*t/365,pf+scale*a*al)
 K=C*a*sin(i)/p/sqrt(1-e*e)
 vr=K*(cos(om)*v-sin(om)*w)
 gamma=np.average(z-vr,weights=u**-2)
 rv=(vr+gamma-z)/u
 if full:return r,rv,b,K,gamma,al,vr
 return np.r_[r,rv]
def fit(d,x,fix=None,free=False,loss='linear',pmin=95,pmax=12000,emax=.94):
 x=np.array(x)
 if free and len(x)==7:x=np.r_[x,1.]
 lo=np.array([pmin,0,-100,.001,-100,-100,.001,.01])[:len(x)]
 hi=np.array([pmax,emax,100,pi-.001,100,100,100.,4])[:len(x)]
 x=np.clip(x,lo+1e-7,hi-1e-7)
 mask=np.ones(len(x),bool)
 if fix is not None:
  for j,val in fix.items():mask[j]=False;x[j]=val
 def fun(z):
  x[mask]=z
  return model(d,x)
 res=least_squares(fun,x[mask],bounds=(lo[mask],hi[mask]),loss=loss,f_scale=2,x_scale="jac",max_nfev=450,ftol=1e-10)
 x[mask]=res.x
 return res.cost*2,x
