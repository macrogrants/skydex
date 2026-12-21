import joint_0800 as k,joint_0730 as j,astrom_0730 as a
import numpy as np,pandas as pd,json
from scipy.optimize import least_squares
out={}
for name in ['HD63454','HIP91258']:
 c=k.prepare(name)
 if name=='HD63454':
  d=pd.read_csv('HD63454-rvbank-v2-errors.tsv',sep='\t',comment='#',skipinitialspace=True);d=d[d.iloc[:,0].astype(str).str.strip()=='HD63454'].copy()
  for col in d.columns[1:]:d[col]=pd.to_numeric(d[col],errors='coerce')
  d=d[d.FWHMDRS.between(5,8)&(d.BIS.abs()<.2)&(d.e_DRVmlcnzp>0)&d.DRVmlcnzp.notna()].sort_values('BJD');assert np.array_equal(d.BJD.to_numpy(),c['jrv']); cols=['Halpha','FWHMDRS','BIS']
 else:
  d=pd.read_csv('HIP91258-sophie-table7.csv');cols=['bis_km_s']
 assert len(d)==c['nrv']; nr=c['nrv'];print(name,'missing',d[cols].isna().sum().to_dict(),flush=True)
 for col in cols:
  if d[col].isna().any():continue
  c=k.prepare(name);v=d[col].to_numpy();v=(v-v.mean())/v.std();b=np.zeros(len(c['y']));b[-nr:]=v/c['erv'];c['A']=np.c_[c['A'],b];c['pin']=np.linalg.pinv(c['A']);c['proj']=np.eye(len(c['y']))-c['A']@c['pin']
  print(name,col,'null',round(np.sum((c['proj']@c['y'])**2),3),flush=True);rows=json.load(open(name+'-mass-profile-0800.json'));oo=[]
  for m in [5.,13.,40.,80.] if name=='HD63454' else [10.,13.,20.,40.]:
   r=next(r for r in rows if r['mass']==m);x=np.r_[np.log(r['P']),r['z'][1:]];q=least_squares(k.objective,np.clip(x,k.LB+1e-7,k.UB-1e-7),args=(m,c),bounds=(k.LB,k.UB),max_nfev=220,ftol=2e-6,xtol=2e-6,gtol=2e-6);z,P=k.orbit_from_mass(q.x,m,c);rr=q.fun;b=c['pin']@(c['y']-j.pred(z,P,c));slope=b[-1];print('m',m,'P',round(P,2),'chi',round(rr@rr,2),'ast',round(rr[:-nr]@rr[:-nr],2),'RV',round(rr[-nr:]@rr[-nr:],2),'activity coefficient m/s per sd',round(slope,2),flush=True);oo.append(dict(mass=m,P=P,chi=float(rr@rr),z=z.tolist(),activity_slope=float(slope)))
  out[name+'-'+col]=oo
json.dump(out,open('activity-0800.json','w'),indent=2)
