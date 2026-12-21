"""Illustrative circular geometry from published NSS polynomial coefficients only. NOT a likelihood for raw Gaia AL. Actual scan/time correlations and eccentricity can change response. Two symmetric and one asymmetric uniform time assumptions; conditional central coefficients, not orbital measurements."""
import numpy as np,pandas as pd,json
from scipy.optimize import minimize
from rv_injection_1000 import setup
r=pd.read_csv('checks-1000/gaia-nss.csv',dtype={'source_id':str}).iloc[0];assert r.source_id=='2997312063605005056' and r.solution_type=='JerkColour';c=np.fromstring(r.correlations.strip('()'),sep=',');assert len(c)==45
R=np.eye(10);R[np.triu_indices(10,1)]=0
for j in range(1,10):
 for i in range(j):R[i,j]=R[j,i]=c[j*(j-1)//2+i]
cols=['acceleration_ra','acceleration_dec','derivative_acceleration_ra','derivative_acceleration_dec'];x=np.array([r[k] for k in cols]);err=np.array([r[k+'_error'] for k in cols]);C=R[6:10,6:10]*err[:,None]*err[None,:];assert np.linalg.eigvalsh(C).min()>0;W=np.linalg.inv(np.linalg.cholesky(C));a,j=x[:2],x[2:];ang=lambda a,j:np.rad2deg(np.arctan2(abs(a[...,0]*j[...,1]-a[...,1]*j[...,0]),(a*j).sum(axis=-1)))
print('a,j',a,j,'angle_deg',ang(a,j),'covariance',C.tolist(),flush=True)
# Fit orthogonal sky-projected vectors under instantaneous circular face-on or a symmetric uniform polynomial response (not general inclination or eccentricity). Free signed amplitudes and angle.
def f(z):
 c=np.cos(z[0]);s=np.sin(z[0]);v=np.array([z[1]*c,z[1]*s,-z[2]*s,z[2]*c]);return np.sum((W@(v-x))**2)
sol=min([minimize(f,[th,.15,.1],method='BFGS') for th in np.linspace(0,2*np.pi,12,endpoint=False)],key=lambda p:p.fun);print('orthogonality constrained central chi2',sol.fun,flush=True)
rng=np.random.default_rng(1020);draw=rng.multivariate_normal(x,C,size=200000);theta=ang(draw[:,:2],draw[:,2:]);maxcos=np.tan(np.deg2rad(np.minimum(theta,180-theta))/2);print('Gaussian perturbations angle percentiles',np.percentile(theta,[2.5,16,50,84,97.5]),'period-free max |cos i| percentiles',np.percentile(maxcos,[50,95,97.5]),flush=True)
t,y,l,night,V,A=setup(['HIRES','SPIROU','NEID','PFS'],1);Q=np.linalg.qr(V@A,mode='reduced')[0];y=V@y;y-=Q@(Q.T@y);par=float(r.parallax);out=[]
for lo,hi in [(-2.75,2.75),(-2.,2.),(-2.94,2.55)]:
 g=np.linspace(lo,hi,4001);B=np.column_stack([np.ones(len(g)),g,g*g/2,g**3/6]);pin=np.linalg.pinv(B)
 for P in [3,5,7,10,15,20,30,50,80]:
  w=2*np.pi/P;K=(pin@np.c_[np.cos(w*g),np.sin(w*g)])[2:,:];U=np.linalg.solve(K,np.column_stack([a,j]).T).T;_,alpha,v=np.linalg.svd(U,full_matrices=False);eig=alpha[0]**2*np.eye(2)-U.T@U;lam,vec=np.linalg.eigh(eig);z=np.sqrt(max(0,lam[-1]))*vec[:,-1];assert np.allclose(U.T@U+np.outer(z,z),np.eye(2)*alpha[0]**2);assert np.allclose(K@U.T,np.column_stack([a,j]).T)
  d=(t+2450000-(2451545.+17.5*365.25))/365.25;rv=w*(-z[0]*np.sin(w*d)+z[1]*np.cos(w*d))*4740.4704635/par;rmod=V@rv;rmod-=Q@(Q.T@rmod);chis=[float(np.sum((y-rmod)**2)),float(np.sum((y+rmod)**2))]
  target=alpha[0]/par;f=target**3/P**2;lower=0;upper=1
  while upper**3/(.61+upper)**2<f:upper*=2
  for _ in range(60):
   m=(lower+upper)/2
   if m**3/(.61+m)**2<f:lower=m
   else:upper=m
  rec=dict(window=[lo,hi],P=P,mass_mj=(lower+upper)/2/.000954588,abs_cos_i=alpha[1]/alpha[0],alpha_mas=alpha[0],chi2_both_signs=chis,rv_accel_at_2017_5=abs(w*w*z[0]*4740.4704635/par),response=K.tolist());out.append(rec);print('conditional window',lo,hi,'P',P,'mass',round(rec['mass_mj'],2),'cosi',round(rec['abs_cos_i'],4),'chi2',np.round(chis,2),'aR',round(rec['rv_accel_at_2017_5'],1),flush=True)
json.dump(dict(a=a.tolist(),j=j.tolist(),cov=C.tolist(),angle=float(ang(a,j)),orthogonal_chi2=sol.fun,angle_quantiles=np.percentile(theta,[2.5,16,50,84,97.5]).tolist(),cos_max_quantiles=np.percentile(maxcos,[50,95,97.5]).tolist(),approximate_profiles=out,rv_null=float(y@y)),open('checks-1000/nss-geometry-results.json','w'),indent=2)
