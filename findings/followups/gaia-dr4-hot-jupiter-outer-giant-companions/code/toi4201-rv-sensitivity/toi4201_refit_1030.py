import numpy as np,json
from scipy.optimize import least_squares
from astrom_0730 import extract,design,jd_tdb,REF
from rv_injection_1000 import setup as rv_setup
rng=np.random.default_rng(42011030);ms=.61;par=5.2700751266821
cells=[(3,6.92),(4.1,13),(5,19.21),(10,76.85),(3,10),(3,20),(5,40),(10,40)]
def safe(t,P,e,M0):
 M=(M0+2*np.pi*t/P+np.pi)%(2*np.pi)-np.pi;lo=np.full_like(M,-np.pi,dtype=float);hi=np.full_like(M,np.pi,dtype=float)
 for _ in range(48):
  E=(lo+hi)/2;q=E-e*np.sin(E)-M;lo=np.where(q<0,E,lo);hi=np.where(q>=0,E,hi)
 E=(lo+hi)/2;return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E),E

def signals(c,a,m,e,M0,ci,w,Om):
 mj=m*.000954588;P=np.sqrt(a**3/(ms+mj));astar=a*mj/(ms+mj);X,U,E=safe(c['ta'],P,e,M0);co=np.cos(w);so=np.sin(w);cn=np.cos(Om);sn=np.sin(Om);ra=astar*par*((co*X-so*U)*sn+(so*X+co*U)*cn*ci);dec=astar*par*((co*X-so*U)*cn-(so*X+co*U)*sn*ci);g=c['gaia'];alg=(ra*g.s.to_numpy()+dec*g.c.to_numpy())/g.err.to_numpy();_,_,EV=safe(c['tr'],P,e,M0);den=1-e*np.cos(EV);n=2*np.pi/P;dr=-n*np.sin(EV)/den;ds=n*np.sqrt(1-e*e)*np.cos(EV)/den;rv=astar*4740.4704635*np.sqrt(1-ci*ci)*(so*dr+co*ds);return alg,rv,P

out=[]
for floor,scale in [(.05,1),(.1,2)]:
 g,_=extract('checks-1030/TOI4201',floor=floor);Q=np.linalg.qr(design(g,1)/g.err.to_numpy()[:,None],mode='reduced')[0];ra=g.al.to_numpy()/g.err.to_numpy();ra-=Q@(Q.T@ra);t,y,lab,night,W,A=rv_setup(['HIRES','SPIROU','NEID','PFS'],scale);Qv=np.linalg.qr(W@A,mode='reduced')[0];rv=W@y;rv-=Qv@(Qv.T@rv);c={'gaia':g,'ta':(jd_tdb(g.jd_tcb.to_numpy())-jd_tdb(REF))/365.25,'tr':(t+2450000-jd_tdb(REF))/365.25};res=dict(floor=floor,scale=scale,chi_null=float(ra@ra+rv@rv),chi_al=float(ra@ra),chi_rv=float(rv@rv),fits=[]);print('4201 NULL',res,flush=True)
 for a,m in cells:
  lb=[0,-np.pi,-.9999,-np.pi,-np.pi];ub=[.9,np.pi,.9999,np.pi,np.pi]
  def fun(z):
   e,M,ci,w,Om=z;ag,v,P=signals(c,a,m,e,M,ci,w,Om);ag-=Q@(Q.T@ag);v=W@v;v-=Qv@(Qv.T@v);return np.r_[ra-ag,rv-v]
  best=None
  for _ in range(14):
   z=[rng.uniform(0,.8),rng.uniform(-np.pi,np.pi),rng.uniform(-.95,.95),rng.uniform(-np.pi,np.pi),rng.uniform(-np.pi,np.pi)];f=least_squares(fun,z,bounds=(lb,ub),max_nfev=100,ftol=2e-5,xtol=2e-5,gtol=2e-5);v=float(f.fun@f.fun)
   if best is None or v<best['chi']:
    best=dict(a=a,m=m,chi=v,chi_al=float(f.fun[:len(g)]@f.fun[:len(g)]),chi_rv=float(f.fun[len(g):]@f.fun[len(g):]),z=f.x.tolist(),converged=bool(f.success))
  res['fits'].append(best);print('4201',floor,best,flush=True)
 out.append(res)
json.dump(out,open('checks-1030/toi4201-joint-results.json','w'),indent=2)
