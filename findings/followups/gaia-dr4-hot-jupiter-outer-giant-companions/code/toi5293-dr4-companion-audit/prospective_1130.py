"""Conditional future RV design on previously fitted TOI-5293 example orbits. Not a posterior or telescope allocation."""
import numpy as np,json,datetime as dt
from scipy.optimize import brentq
from astrom_0730 import jd_tdb,REF
R=json.load(open('checks-1030/followup-results.json'))['updated'];MS=.476;AUYR=4740.4704635
# Frozen simple date designs before evaluating profiles, 12 equal-exposure visits total.
# RA~355.83 Dec~-2.05, similar August-November opposition seasons; not site/weather scheduling.
plans={'one_season':{2027:[(8,25),(9,2),(9,11),(9,19),(9,28),(10,5),(10,14),(10,21),(10,29),(11,7),(11,15),(11,24)]},'two_seasons':{2027:[(8,25),(9,11),(9,28),(10,14),(10,29),(11,24)],2028:[(8,28),(9,14),(10,1),(10,17),(11,3),(11,25)]},'three_seasons':{2027:[(8,25),(9,18),(10,16),(11,24)],2028:[(8,28),(9,21),(10,19),(11,25)],2029:[(8,26),(9,17),(10,21),(11,23)]}}
models=[]
for i,x in enumerate(R):
 for f in x['profile']:
  if .5<=f['a']<=2 and f['m'] in (10,20):models.append(dict(noise_case=i,a=f['a'],m=f['m'],z=f['z'],chi=f['chi']))

def rv(t,f):
 a,m=f['a'],f['m'];e,M,ci,w,Om=f['z'];m*=.000954588;P=np.sqrt(a**3/(MS+m));ma=(M+2*np.pi*t/P+np.pi)%(2*np.pi)-np.pi;E=np.array([brentq(lambda x:x-e*np.sin(x)-q,-np.pi,np.pi) for q in ma]);dr=-2*np.pi/P*np.sin(E)/(1-e*np.cos(E));ds=2*np.pi/P*np.sqrt(1-e*e)*np.cos(E)/(1-e*np.cos(E));return a*m/(MS+m)*AUYR*np.sqrt(1-ci*ci)*(np.sin(w)*dr+np.cos(w)*ds)
rng=np.random.default_rng(52931130);out=[]
for name,plan in plans.items():
 dates=[dt.datetime(y,m,d,12,tzinfo=dt.timezone.utc) for y,seq in plan.items() for m,d in seq];j=np.array([d.timestamp()/86400+2440587.5 for d in dates]);t=(j-jd_tdb(REF))/365.25;season=np.array([d.year for d in dates]);ph=2*np.pi*(j-2459448.9148)/2.930289
 pred=np.stack([rv(t,f) for f in models]);
 for noise in [1,2]:
  e=np.hypot(20,27.4*noise)
  for offset in ['one','per_season']:
   O=np.ones((len(j),1)) if offset=='one' else np.column_stack([season==s for s in sorted(set(season))]);A=np.c_[O,np.cos(ph),np.sin(ph),np.cos(2*ph),np.sin(2*ph)];Q=np.linalg.qr(A,mode='reduced')[0];res=pred/e-pred/e@Q@Q.T;assert np.linalg.matrix_rank(A)==A.shape[1]; direct=np.stack([v/e-A@np.linalg.lstsq(A,v/e,rcond=None)[0] for v in pred]);assert np.max(abs(direct-res))<1e-9;norm=np.linalg.norm(res,axis=1);T=res/norm[:,None];Z=rng.normal(size=(30000,len(j)));null=(Z@T.T).max(axis=1);threshold=np.quantile(null,.99,method='higher');Z2=rng.normal(size=(5000,len(j)));emp=float(np.mean((Z2@T.T).max(axis=1)>threshold));probs=[float(np.mean(((Z2+u)@T.T).max(axis=1)>threshold)) for u in res];rec=dict(plan=name,sigma_ms=float(e),offset=offset,threshold=float(threshold),empirical_null=emp,dates=[str(d.date()) for d in dates],rows=[{**{k:f[k] for k in ('noise_case','a','m','chi')},'power':p,'noncentrality':float(n*n),'peak_to_peak_ms':float(np.ptp(v))} for f,p,n,v in zip(models,probs,norm,pred)]);out.append(rec)
   if noise==1 and offset=='one':print(name,'threshold',threshold,'null',emp,'10MJ',[(f['a'],f['noise_case'],round(p,3),round(n*n,1)) for f,p,n in zip(models,probs,norm) if f['m']==10],flush=True)
# Fixed 32 alternate calendars with each nominal date shifted by uniform ±2 days; report lambda quantiles, not reoptimized timetables.
pert=[];prng=np.random.default_rng(5293)
for name,plan in plans.items():
 dates=[dt.datetime(y,m,d,12,tzinfo=dt.timezone.utc) for y,seq in plan.items() for m,d in seq];j0=np.array([d.timestamp()/86400+2440587.5 for d in dates]);rr=[]
 for _ in range(32):
  j=j0+prng.uniform(-2,2,len(j0)); tt=(j-jd_tdb(REF))/365.25;ph=2*np.pi*(j-2459448.9148)/2.930289;A=np.c_[np.ones(len(j)),np.cos(ph),np.sin(ph),np.cos(2*ph),np.sin(2*ph)];Q=np.linalg.qr(A,mode='reduced')[0];V=np.stack([rv(tt,f) for f in models])/np.hypot(20,27.4);res=V-V@Q@Q.T;rr.append(np.sum(res**2,axis=1))
 pert.append(dict(plan=name,rows=[dict(a=f['a'],m=f['m'],noise_case=f['noise_case'],q10=float(np.quantile(np.array(rr)[:,i],.1)),median=float(np.median(np.array(rr)[:,i])),q90=float(np.quantile(np.array(rr)[:,i],.9))) for i,f in enumerate(models)]))
json.dump(dict(models=models,plans=out,perturbed_calendars=pert),open('checks-1130/toi5293-prospective-rv.json','w'),indent=2)
