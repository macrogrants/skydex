import sys, pathlib, numpy as np, pandas as pd

from jplephem.spk import SPK
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from astropy.time import Time
de=SPK.open('de440s.bsp')
au=149597870.7
mu=0.0002959122082855911
gm=mu*np.array([1,1/1047.348625,1/3497.9018,1/22902.98,1/19412.24,1/6023600.,1/408523.,1/328900.56,1/3098703.])
bodies=[10,5,6,7,8,1,2,3,4]
jd=2400000.5
epoch=61200.
speed=173.144632674240
def norm(x):return np.sqrt((x**2).sum(axis=-1))
def get(p,t):
 t=np.asarray(t)+jd
 if p==399:return (de[0,3].compute(t)+de[3,399].compute(t)).T/au
 return de[0,p].compute(t).T/au
def ecl(x):
 ob=84381.448*np.pi/648000.;c=np.cos(ob);s=np.sin(ob)
 return x@np.array([[1,0,0],[0,c,s],[0,-s,c]])
def initial(d):
 M,w,Om,i=np.deg2rad(d[['M','w','Om','inc']].to_numpy().T)
 a,e=d.a.values,d.e.values
 M=(M+np.pi)%(2*np.pi)-np.pi
 E=np.where(M>0,np.pi,-np.pi)
 for _ in range(20):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 c,s=np.cos,np.sin
 P=ecl(np.array([c(w)*c(Om)-s(w)*s(Om)*c(i),c(w)*s(Om)+s(w)*c(Om)*c(i),s(w)*s(i)]).T)
 Q=ecl(np.array([-s(w)*c(Om)-c(w)*s(Om)*c(i),-s(w)*s(Om)+c(w)*c(Om)*c(i),c(w)*s(i)]).T)
 sun,v=de[0,10].compute_and_differentiate(jd+epoch)
 X=(a*(c(E)-e))[:,None]*P+(a*np.sqrt(1-e**2)*s(E))[:,None]*Q+sun/au
 V=np.sqrt(mu/a)[:,None]*(-s(E)[:,None]*P+(np.sqrt(1-e**2)*c(E))[:,None]*Q)/(1-e*c(E))[:,None]+v/au
 return X,V
def accel(x,j):
 out=0.
 for g,p in zip(gm,j):
  r=p-x
  out+=r*(g/np.sum(r*r,axis=-1)**1.5)[...,None]
 return out
def states(x,v,dt,n):
 grid=epoch+np.arange(n*2+1)*dt/2
 planets=np.stack([get(p,grid) for p in bodies],axis=1)
 yield x,v
 a=accel(x,planets[0])
 for k in range(1,n+1):
  b=accel(x+dt*v/2+a*dt**2/8,planets[k*2-1])
  c=accel(x+dt*v+b*dt**2/2,planets[k*2])
  x=x+v*dt+(a+2*b)*dt**2/6
  v=v+(a+4*b+c)*dt/6
  a=c
  yield x,v
def uv(ra,dec):
 a,d=np.deg2rad([ra,dec])
 return np.column_stack([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)])
