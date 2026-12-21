import numpy as np,json
from scipy.optimize import least_squares
import joint_0800 as k,joint_0730 as j
for n in ['HD63454','HIP91258']:
 c=k.prepare(n);nr=c['nrv'];Y=c['yrv']/c['erv'];tt=(c['jrv']-c['jrv'].mean())/365.25;phi=2*np.pi*(c['jrv']-c['jrv'].mean())/j.settings[n][-1]
 rvs=[]
 for deg in [0,1,2]:
  A=np.c_[np.ones(nr),np.cos(phi),np.sin(phi),np.cos(2*phi),np.sin(2*phi),*[tt**q for q in range(1,deg+1)]]/c['erv'][:,None];b=np.linalg.lstsq(A,Y,rcond=None)[0];r=Y-A@b;rvs.append(float(r@r))
 print(n,'independent RV degree 0/1/2 chi²',rvs,flush=True)
 ca=k.prepare(n);ca['nrv']=0;ca['y']=ca['y'][:-nr];ca['A']=ca['A'][:-nr,:6];ca['pin']=np.linalg.pinv(ca['A']);ca['proj']=np.eye(len(ca['y']))-ca['A']@ca['pin']
 # Free alpha and period, seeded from actually viable joint models, no claim exhaustive.
 rows=json.load(open(n+'-mass-profile-0800.json'));lb=np.r_[np.log(.003),k.LB[1:],np.log(1.)];ub=np.r_[np.log(200.),k.UB[1:],np.log(500.)]
 f=lambda x:ca['proj']@(ca['y']-j.pred(x[:6],np.exp(x[-1]),ca));best=None
 for row in rows:
  x=np.r_[row['z'],np.log(row['P'])];q=least_squares(f,np.clip(x,lb+1e-7,ub-1e-7),bounds=(lb,ub),max_nfev=180,ftol=2e-6,xtol=2e-6,gtol=2e-6)
  if best is None or q.fun@q.fun<best.fun@best.fun:best=q
 print(n,'astrometry-only chi²',best.fun@best.fun,'and separate RV polynomial total',best.fun@best.fun+rvs[2],'vs best sampled joint',min(x['chi'] for x in rows),flush=True)
 json.dump(dict(RVpoly=rvs,ast_only_chi=float(best.fun@best.fun),ast_only_z=best.x.tolist(),joint_best=min(x['chi'] for x in rows)),open(n+'-competing-0800.json','w'),indent=2)
