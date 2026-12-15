"""Exploratory test of the eccentric orbit and the look-elsewhere effect."""
from velocities import *
from scipy.optimize import least_squares
def state(x,t):
 # h and g give eccentricity vector. d is the falling RV conjunction phase at edge-on inclination.
 gamma,K,h,g,d=x
 w=np.arctan2(g,h);e=np.hypot(h,g)
 f0=np.pi/2-w
 E0=2*np.arctan2(np.sqrt(1-e)*np.sin(f0/2),np.sqrt(1+e)*np.cos(f0/2))
 M=E0-e*np.sin(E0)+2*np.pi*((t-T)/P-d)
 E=M.copy()
 for _ in range(10):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 f=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
 return gamma+K*(np.cos(w+f)+h)
def test(a,free):
 t,y,s=a
 def r(x):return (state(x if free else [*x,0],t)-y)/s
 sol=least_squares(r,[243,33,.02,.02,-.01][:4+free],bounds=([100,0,-.55,-.55,-.2][:4+free],[350,100,.55,.55,.2][:4+free]))
 return sol.x,sol.fun@sol.fun
if __name__=='__main__':
 a=read('rv.csv');rng=np.random.default_rng(141227)
 for free in [False,True]:
  x,c=test(a,free);print('free phase',free,x,c,'e',np.hypot(*x[2:4]),mass(x[1],P,np.hypot(*x[2:4])),flush=True)
 power=blind(a)[1]
 trial=np.array([blind(np.vstack([a[0],a[1:,rng.permutation(a.shape[1])]]))[1] for _ in range(1000)])
 print('blind maxima',sum(trial>=power),len(trial),max(trial))
