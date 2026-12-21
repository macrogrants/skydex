import numpy as np,pandas as pd,json
import joint_inject_1030 as j
from astrom_0730 import jd_tdb,REF
rng=np.random.default_rng(52931032)
def safe(t,P,e,M0):
 M=(M0+2*np.pi*t/P+np.pi)%(2*np.pi)-np.pi;lo=np.full_like(M,-np.pi,dtype=float);hi=np.full_like(M,np.pi,dtype=float)
 for _ in range(50):
  E=(lo+hi)/2;q=E-e*np.sin(E)-M;lo=np.where(q<0,E,lo);hi=np.where(q>=0,E,hi)
 E=(lo+hi)/2;assert np.max(abs(E-e*np.sin(E)-M))<2e-12
 return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E),E
j.kepler=safe
prior=json.load(open('checks-1030/joint-results.json'));verify=[]
for old in prior:
 c=j.setup(old['floor'],old['jitter_scale']);maxerr=0
 for p in old['profile']:
  e,M,ci,w,Om=p['z'];aa,rv,P=j.signals(c,p['a'],p['m'],e,M,ci,w,Om);a=aa-c['Q']@(c['Q'].T@aa);v=c['W']@rv;v-=c['Qv']@(c['Qv'].T@v);z=float(np.sum((c['ra']-a)**2)+np.sum((c['rv']-v)**2));maxerr=max(maxerr,abs(z-p['chi']))
 print('independent bisection profile verification',old['floor'],maxerr,flush=True);verify.append(maxerr);assert maxerr<1e-5
# Finite difference line-of-sight physical velocity for varied eccentricities, independent bisection.
for _ in range(100):
 P=rng.uniform(.1,10);e=rng.uniform(0,.85);M=rng.uniform(-np.pi,np.pi);w=rng.uniform(-np.pi,np.pi);ci=rng.uniform(-1,1);t=rng.uniform(-4,4,10);dt=1e-7
 def pos(t):
  X,U,E=safe(t,P,e,M);return np.sqrt(1-ci*ci)*(np.sin(w)*X+np.cos(w)*U)
 _,_,E=safe(t,P,e,M);n=2*np.pi/P;v=np.sqrt(1-ci*ci)*(-np.sin(w)*n*np.sin(E)+np.cos(w)*n*np.sqrt(1-e*e)*np.cos(E))/(1-e*np.cos(E));assert np.max(abs((pos(t+dt)-pos(t-dt))/(2*dt)-v))<1e-4
print('100 physical radial-velocity finite-difference checks passed',flush=True)
# Updated primary mass from Weisserman+ 2025, correction for binary flux; keep earlier result for sensitivity.
j.ms=.476;rr=[]
for floor,js in [(.05,1),(.10,2)]:
 c=j.setup(floor,js);result=c['c'];result['mass_star']=j.ms;result['injection']=j.inject(c);n=2000;M=rng.uniform(-np.pi,np.pi,(n,1));ci=rng.uniform(-1,1,(n,1));w=rng.uniform(-np.pi,np.pi,(n,1));Om=rng.uniform(-np.pi,np.pi,(n,1));MA=c['MA'];MR=c['MR'];ZA=rng.standard_normal((n,len(c['gaia'])))@MA;ZR=rng.standard_normal((n,len(j.T)))@MR;high=[]
 for a,m in j.cells:
  e=min(.85,1-.068/a);ag,rv,P=j.signals(c,a,m,e,M,ci,w,Om);DA=np.sum((ZA+ag@MA).reshape(n,len(j.period),4)**2,axis=2);DR=np.sum((ZR+rv@c['W'].T@MR).reshape(n,len(j.period),2)**2,axis=2);d=dict(a=a,m=m,e=e,P=P,joint=float(np.mean((DA+DR).max(axis=1)>c['threshold'])),al=float(np.mean(DA.max(axis=1)>c['ath'])));high.append(d);print('HIGH E',floor,d,flush=True)
 result['high_e']=high;result['profile']=j.profile(c);rr.append(result)
# RVS holdout on independently selected valid transit rows (not in any fit).
d=pd.read_csv('checks-1030/TOI5293A-rvs.csv');d=d[d.rv_validity_flag & np.isfinite(d.radial_velocity)&(d.radial_velocity_error>0)].copy();t=(jd_tdb(d.obs_time_rv.to_numpy()+2455197.5)-jd_tdb(REF))/365.25;yv=d.radial_velocity.to_numpy()*1000;err=d.radial_velocity_error.to_numpy()*1000;weight=1/err**2;stat=lambda y:float(np.sum(weight*(y-np.average(y,weights=weight))**2));hold={'n':len(d),'total':31,'null':stat(yv),'profiles':[]}
for rec in rr[0]['profile']:
 a,m=rec['a'],rec['m'];e,M,ci,w,Om=rec['z'];mj=m*.000954588;P=np.sqrt(a**3/(j.ms+mj));astar=a*mj/(j.ms+mj);_,_,E=safe(t,P,e,M);n=2*np.pi/P;v=astar*4740.4704635*np.sqrt(1-ci*ci)*n*(-np.sin(w)*np.sin(E)+np.cos(w)*np.sqrt(1-e*e)*np.cos(E))/(1-e*np.cos(E));hold['profiles'].append(dict(a=a,m=m,chi=stat(yv-v)))
print('RVS held out',hold,flush=True);json.dump(dict(verify_delta=verify,updated=rr,holdout=hold),open('checks-1030/followup-results.json','w'),indent=2,default=lambda x:x.item())
