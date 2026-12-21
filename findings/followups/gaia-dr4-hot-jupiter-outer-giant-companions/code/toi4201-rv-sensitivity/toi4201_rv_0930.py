"""Independent Python replay of TOI-4201 published RV data, actual NEID date 2459898.89219 confirmed full paper.
No Gaia astrometry yet; not a simultaneous acceleration or planet fit."""
import json,numpy as np
from scipy.optimize import minimize
d=json.load(open('toi4201-hosted-0930.json'));groups=d['groups'];jit={'HIRES':43.,'SPIROU':45.2,'NEID':67.,'PFS':13.2}
def prepare(drop=None,night=True,scale=1,white=0):
 inst=[x for x in groups if x!=drop];t,y,e,labels,bids=[],[],[],[],[];bid=-1
 for k in inst:
  old=-np.inf
  for tt,yy,ee in groups[k]:
   if not night or tt-old>.2:bid+=1
   old=tt;t.append(tt);y.append(yy);e.append(ee);labels.append(k);bids.append(bid)
 t,y,e,labels,bids=map(np.array,(t,y,e,labels,bids));C=np.diag(e*e+white*white)
 for b in sorted(set(bids)):
  ix=np.where(bids==b)[0];C[np.ix_(ix,ix)]+=(scale*jit[labels[ix[0]]])**2
 W=np.linalg.inv(np.linalg.cholesky(C));offset=np.column_stack([labels==k for k in inst]);x=(t-9900)/365.25;phase=2*np.pi*(t-9205.25532)/3.5819194;Z=np.c_[offset,np.cos(phase),np.sin(phase),np.cos(phase*2),np.sin(phase*2)]
 return t,y,W,offset,x,Z,bids,labels
def fit(Z,y,W):
 A=W@Z;X=W@y;cov=np.linalg.inv(A.T@A);coef=cov@A.T@X;r=y-Z@coef;return coef,np.sqrt(np.diag(cov)),float(np.sum((W@r)**2)),r
for night in [False,True]:
 for scale in [1,2]:
  t,y,W,A,x,Z,bid,labels=prepare(night=night,scale=scale);n=fit(Z,y,W);a=fit(np.c_[Z,x],y,W)
  print('harmonic',night,'noise scale',scale,'n',len(y),'blocks',len(set(bid)),'slope',a[0][-1],a[1][-1],'chi null/linear',n[2],a[2])
  expected=next(r for r in d['fits'] if r.get('night')==night and r.get('extraWhite')==0 and r.get('js')==scale)
  assert abs(a[0][-1]-expected['slope'])<1e-7 and abs(a[2]-expected['chi'])<1e-7
  if night and scale==1:
   rng=np.random.default_rng(4201);V=np.c_[Z,x];Aw=W@V;pin=np.linalg.pinv(Aw);u=(pin@W)[-1];amps=np.array([np.dot(u[bid==b],n[3][bid==b]) for b in sorted(set(bid))]);sims=rng.choice([-1,1],size=(20000,len(amps)))@amps;print('cluster null p',(1+sum(abs(sims)>=abs(a[0][-1])))/20001)
for usej in [False,True]:
 ss=0
 for k in ['NEID','PFS']:
  a=np.array(groups[k]);w=1/(a[:,2]**2+(jit[k]**2 if usej else 0));xx=a[:,0]/365.25;ss+=sum(w*(xx-np.average(xx,weights=w))**2)
 print('optimistic Delamer-only slope uncertainty',usej,1/np.sqrt(ss))
def orbit(t,ee,w,P=3.5819194,Tc=8470.9619):
 v0=np.pi/2-w;E0=2*np.arctan2(np.sqrt(1-ee)*np.sin(v0/2),np.sqrt(1+ee)*np.cos(v0/2));M0=E0-ee*np.sin(E0);mm=((M0+2*np.pi*(t-Tc)/P+np.pi)%(2*np.pi))-np.pi;E=mm.copy()
 for _ in range(25):E-=(E-ee*np.sin(E)-mm)/(1-ee*np.cos(E))
 return np.cos(w)*(np.cos(E)-ee)/(1-ee*np.cos(E))-np.sin(w)*np.sqrt(1-ee**2)*np.sin(E)/(1-ee*np.cos(E))+ee*np.cos(w)
for night in [False,True]:
 t,y,W,A,x,Z,bid,labels=prepare(night=night)
 for slope in [False,True]:
  def f(z):
   e=np.hypot(*z);w=np.arctan2(z[1],z[0])
   if e>=.3:return 1e6
   F=np.c_[A,orbit(t,e,w),x] if slope else np.c_[A,orbit(t,e,w)]
   return fit(F,y,W)[2]
  p=min([minimize(f,z,method='Nelder-Mead',options={'maxiter':250}) for z in [[0,-.08],[0,0],[.05,.01],[-.05,-.03]]],key=lambda q:q.fun);e=np.hypot(*p.x);w=np.arctan2(p.x[1],p.x[0]);F=np.c_[A,orbit(t,e,w),x] if slope else np.c_[A,orbit(t,e,w)];r=fit(F,y,W);print('transit-fixed nonlinear e,w',night,slope,e,w,'chi',r[2], 'coef',r[0][-2:] if slope else r[0][-1:], 'slopeSE',r[1][-1] if slope else None)
