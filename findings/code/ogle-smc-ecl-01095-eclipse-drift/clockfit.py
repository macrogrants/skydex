import numpy as np,glob
from scipy.optimize import minimize
P=.9888049
def X(p,n=8):
 a=2*np.pi*p[:,None]*np.arange(1,n+1)
 return np.c_[np.ones(len(p)),np.sin(a),np.cos(a)]
t,m,e=np.vstack([np.loadtxt(f) for f in sorted(glob.glob('ogle*-*1095.dat'))]).T
old=t<100000;t[~old]-=2450000
k=(e>0)&(e<.04)&(abs(m-15.7)<.65)
t,m,e,old=[a[k] for a in [t,m,e,old]]
def ph(t):return (t-10000.4729)/P
def fit(n,keep=t>0):
 def model(b,full=False):
  A=np.c_[X(ph(t)-np.polyval(np.r_[b,0],(t-7500)/3000)),old]
  w=keep/np.hypot(.01,e)
  c=np.linalg.lstsq(A*w[:,None],m*w,rcond=None)[0]
  res=m-A@c
  return (b,c,res) if full else np.log1p((res*w/2)**2).sum()
 r=minimize(model,np.zeros(n),method='Powell',tol=1e-10)
 return model(r.x,True)
def center(c):
 p=np.linspace(-.08,.08,3201)
 return p[np.argmax(X(p)@c[:-1])]
if __name__=='__main__':
 import zipfile
 print(len(t),zipfile.ZipFile('t1.zip').namelist())
 for n in [1,2,3]:
  b,c,r=fit(n);print(n,b,center(c),np.median(abs(r)), 'Pdot s/yr',2*b[0]*P**2*86400*365.25/3000**2 if n==2 else '')
  print('prediction',np.polyval(np.r_[b,0],(np.array([8338,9050,9080,10150,10180,10890,10920])-7500)/3000)+center(c))
