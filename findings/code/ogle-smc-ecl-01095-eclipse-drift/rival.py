import numpy as np
a,v=np.loadtxt('years.csv',delimiter=',').T
D=np.genfromtxt('check.csv',delimiter=',',names=True)
def solve(a,v):
 def cv(t):return np.c_[np.ones(len(t)),t,np.maximum(t-h,0)]
 def fit(h):
  x=np.c_[np.ones(len(a)),a,np.maximum(a-h,0)]
  c=np.linalg.lstsq(x,v,rcond=None)[0]
  return np.sum((v-x@c)**2),h,c
 _,h,c=min(fit(h) for h in np.arange(3700,9000,10))
 return h,lambda t:cv(t)@c
for n in [1,2,3,0]:
 h,g=solve(a,v) if not n else (0,np.poly1d(np.polyfit(a-7500,v,n)))
 def pred(t):return g(t-7500) if n else g(t)
 print(n,h,'years RMS',np.mean((v-pred(a))**2)**.5*1423.879056,'TESS residuals',np.round((D['observed']-pred(D['date']))*1423.879056,2))
