"""Independent direct full-design least-squares check of projection/injection method."""
import numpy as np,json
from rv_injection_1000 import setup,testbasis
rng=np.random.default_rng(147);t,y,lab,night,W,A=setup(['HIRES','SPIROU','NEID','PFS'],1);C=np.linalg.inv(W)@np.linalg.inv(W).T;Ci=np.linalg.inv(C)
# Calculate weighted centered time information by profiling the inner + instrument nuisance via GLS normal equations.
x=(t-t.mean())/365.25;z=x-A@np.linalg.solve(A.T@Ci@A,A.T@Ci@x);se=1/np.sqrt(z@Ci@z);assert abs(se-68.33704814786577)<1e-7
for trend in [False,True]:
 F=np.c_[A,x] if trend else A;Q=np.linalg.qr(W@F,mode='reduced')[0]
 for P in [.13,.7,3.,10.,40.]:
  phase=2*np.pi*(t-t.mean())/(P*365.25);B=np.c_[np.cos(phase),np.sin(phase)];q,_=testbasis(t,W,len(Q.T),Q,P)
  for n in range(10):
   yy=y+B@rng.normal(0,200,2)+np.linalg.solve(W,rng.normal(size=len(y)));yw=W@yy;W0=W@F;W1=W@np.c_[F,B];r0=yw-W0@np.linalg.lstsq(W0,yw,rcond=None)[0];r1=yw-W1@np.linalg.lstsq(W1,yw,rcond=None)[0];direct=r0@r0-r1@r1;project=(q.T@yw)@(q.T@yw);assert abs(direct-project)<1e-6*max(1.,abs(direct),abs(project)), (P,n,trend,direct,project)
print('100 independent direct-design least-squares checks passed; slope SE',se)
