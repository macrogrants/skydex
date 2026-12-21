import json,pandas as pd,numpy as np
from scipy.optimize import least_squares
import joint_0800 as k,joint_0730 as j,astrom_0730 as a
def rv(z,P,dates,c):
 l,e,M,ci,w,Om=z;n=2*np.pi/P;tp=a.jd_tdb(a.REF)-M*P*365.25/(2*np.pi);_,_,E=k.safe(dates,P*365.25,e,tp);dx=-np.sin(E)*n/(1-e*np.cos(E));dy=np.sqrt(1-e*e)*np.cos(E)*n/(1-e*np.cos(E));return np.exp(l)/c['par']*1000*j.KMS_PER_AUYR*np.sqrt(1-ci*ci)*(np.sin(w)*dx+np.cos(w)*dy)
def rvs_test(name,c,rows):
 d=pd.read_csv(name+'-rvs.csv');d=d[d.rv_validity_flag & (d.radial_velocity_error>0)].copy();v=d.radial_velocity.to_numpy()*1000;err=d.radial_velocity_error.to_numpy()*1000;md=np.median(v);mad=1.4826*np.median(abs(v-md));good=abs(v-md)<8*max(mad,1);v=v[good];err=err[good];t=a.jd_tdb(a.J2010+d.obs_time_rv.to_numpy()[good]) # already barycentric, no second Roemer correction
 phi=2*np.pi*(t-c['jrv'].mean())/j.settings[name][-1];chis=lambda v:float(np.sum(((v-np.average(v,weights=1/err**2))/err)**2));b0=c['pin']@c['y'];in0=b0[7]*np.cos(phi)+b0[8]*np.sin(phi)+b0[9]*np.cos(2*phi)+b0[10]*np.sin(2*phi)
 print(name,'holdout n',len(v),'chi offset only',chis(v),'null ground inner-only',chis(v-in0),'span',t.min(),t.max(),flush=True)
 out=[]
 for r in rows:
  z=np.array(r['z']);P=r['P'];b=np.array(r['linear']);inner=b[7]*np.cos(phi)+b[8]*np.sin(phi)+b[9]*np.cos(2*phi)+b[10]*np.sin(2*phi);outer=rv(z,P,t,c);ch=chis(v-inner-outer);chinner=chis(v-inner)
  fut=2451545.+365.25*np.array([27.,30.]);dd=(rv(z,P,fut+.5,c)-rv(z,P,fut-.5,c))*365.25
  # finite difference check of z-coordinate derivative
  qq=lambda tt: np.exp(z[0])/c['par']*np.sqrt(1-z[3]**2)*(np.sin(z[4])*k.safe(tt,P*365.25,z[1],a.jd_tdb(a.REF)-z[2]*P*365.25/(2*np.pi))[0]+np.cos(z[4])*k.safe(tt,P*365.25,z[1],a.jd_tdb(a.REF)-z[2]*P*365.25/(2*np.pi))[1])
  dr=(qq(t+.01)-qq(t-.01))/.02*365.25*1000*j.KMS_PER_AUYR;assert np.max(abs(dr-outer))<.05
  print('mass',r['mass'],'chi ground+ast',round(r['chi'],2),'Gaia full',round(ch,3),'inner-only',round(chinner,3),'J2027/30 slope',dd.round(2),flush=True)
  out.append(dict(mass=r['mass'],P=P,chi=ch,chi_inner=chinner,slope=dd.tolist(),n=len(v),chi_offset_only=chis(v),chi_null_inner=chis(v-in0)))
 return out
for n in ['HD63454','HIP91258']:
 rows=json.load(open(n+'-mass-profile-0800.json'));out=rvs_test(n,k.prepare(n),rows);json.dump(out,open(n+'-holdout-0800.json','w'),indent=2)
# Refit each prior mass with variants: corrected v1, drop the 2012 point, raw Hip covariance with reduced 0.5 mas floor and mission spans.
for n,variants in [('HD63454',[('v1',1.,1.6),('drop2012',1.,1.6),('v2',.5,1.3),('v2',2.,1.9)]),('HIP91258',[('v2',.5,1.3),('v2',2.,1.9)])]:
 orig=json.load(open(n+'-mass-profile-0800.json'));out=[]
 for variant,hf,span in variants:
  c=k.prepare(n,variant=variant,hfloor=hf,span=span);print('variant',n,variant,hf,span,'nrv',c['nrv'],'null',np.sum((c['proj']@c['y'])**2),flush=True)
  for r in orig:
   if r['mass'] not in ([3.,5.,10.,20.,40.,80.] if n=='HD63454' else [5.,10.,13.,20.,40.,80.]):continue
   z0=np.array(r['z']);x0=np.r_[np.log(r['P']),z0[1:]];pool=[x0,np.clip(x0+np.array([.25,0,.25,0,.2,-.2]),k.LB+1e-7,k.UB-1e-7)]
   qs=[least_squares(k.objective,np.clip(x,k.LB+1e-7,k.UB-1e-7),args=(r['mass'],c),bounds=(k.LB,k.UB),max_nfev=220,ftol=2e-6,xtol=2e-6,gtol=2e-6) for x in pool];q=min(qs,key=lambda q:q.fun@q.fun);z,P=k.orbit_from_mass(q.x,r['mass'],c);rr=q.fun;nr=c['nrv'];print('mass',r['mass'],'P',round(P,2),'chi',round(rr@rr,3),'ast',round(rr[:-nr]@rr[:-nr],3),'RV',round(rr[-nr:]@rr[-nr:],3),'e',round(z[1],3),flush=True);out.append(dict(variant=variant,hfloor=hf,span=span,mass=r['mass'],P=P,chi=float(rr@rr),z=z.tolist(),nrv=nr))
  json.dump(out,open(n+'-sensitivity-0800.json','w'),indent=2)
