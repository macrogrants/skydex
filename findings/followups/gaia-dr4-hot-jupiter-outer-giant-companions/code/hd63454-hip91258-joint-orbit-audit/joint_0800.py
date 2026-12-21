"""Raw AL + independent Hip2 catalog correlated positions/PM + high-precision historical RV.
Hip2 covariance Michalik 2014 Eq B5-B7, approximate mission orbital response. No HGCA/Gaia summaries in modified likelihood.
"""
import json,numpy as np,pandas as pd
from scipy.optimize import least_squares
import joint_0730 as j,astrom_0730 as a
from pathlib import Path
j.settings['HD63454']=('HD 63454',37284,26.554,.82,33.753,2.818049)
j.settings['HIP91258']=('HIP 91258',91258,21.763,.97,-9.45,5.0505)
j.settings['HD217107']=('HD 217107',113421,49.7846,1.045,-13.148,7.126870132)
rng=np.random.default_rng(800)
base_rv=j.rv_data
def safe(t,P,e,tp):
 M=((t-tp)/P*2*np.pi+np.pi)%(2*np.pi)-np.pi;E=M+.85*e*np.sign(M)
 for _ in range(25):
  d=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=d
  if np.max(abs(d))<1e-12:break
 if not np.all(np.isfinite(E)) or np.max(abs(E-e*np.sin(E)-M))>1e-10:
  lo=M-e;hi=M+e
  for _ in range(49):
   E=(lo+hi)/2;v=E-e*np.sin(E)-M;lo=np.where(v<0,E,lo);hi=np.where(v<0,hi,E)
  E=(lo+hi)/2
 return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E),E
j.kepler=a.kepler=safe
def rv_variant(name,variant):
 if name!='HD63454':return base_rv(name)
 d=pd.read_csv('HD63454-rvbank-'+('v1' if variant=='v1' else 'v2')+'-errors.tsv',sep='\t',comment='#',skipinitialspace=True);d=d[d.iloc[:,0].astype(str).str.strip()=='HD63454'].copy()
 for col in d.columns[1:]:d[col]=pd.to_numeric(d[col],errors='coerce')
 d=d[d.FWHMDRS.between(5,8)&(abs(d.BIS)<.2)&(d.e_DRVmlcnzp>0)&d.DRVmlcnzp.notna()].sort_values('BJD')
 if variant=='drop2012':d=d[d.BJD<2455900]
 return d.BJD.to_numpy(),d.DRVmlcnzp.to_numpy(),np.hypot(d.e_DRVmlcnzp,6.8).to_numpy()
def prepare(name,floor=.05,hfloor=1.,span=1.6,variant='v2',rawhip=True,harmonic=True):
 assert rawhip
 host,hid,par,ms,vr,Pin=j.settings[name]
 d,raw=a.extract(name,floor=floor); A0=a.design(d,1);ng=len(A0);tg=d.t.to_numpy();jg=a.jd_tdb(d.jd_tcb.to_numpy());sg=d.s.to_numpy();cg=d.c.to_numpy();yg=d.al.to_numpy();eg=d.err.to_numpy()
 pers=vr*1.022712165e-6/(1000/par);A0[:,3]=sg*(tg-pers*tg*tg);A0[:,4]=cg*(tg-pers*tg*tg)
 rec=json.load(open('hipcov-heasarc-0800-correct.json'))[str(hid)];C5=np.array(rec['cov_rescaled_diag']);ix=[0,1,3,4];C=C5[np.ix_(ix,ix)];D=np.eye(4);dt=-np.array([C[0,2]/C[2,2],C[1,3]/C[3,3]]);D[0,2]=dt[0];D[1,3]=dt[1];C=D@C@D.T
 C+=np.diag([hfloor**2,hfloor**2,.05**2,.05**2]);hw=np.linalg.inv(np.linalg.cholesky(C));cat=j.hipcat(name);yx=j.ra_dec_offset(cat['RArad'],cat['DErad'],float(raw.ra0.iloc[0]),float(raw.dec0.iloc[0]));yh=D@np.r_[yx,[cat['pmRA'],cat['pmDE']]]
 ht=dt-26.25;ha=np.zeros((4,6));ha[0,0]=ha[1,1]=1;ha[0,3]=ht[0]-pers*ht[0]**2;ha[1,4]=ht[1]-pers*ht[1]**2;ha[2,3]=1-2*pers*ht[0];ha[3,4]=1-2*pers*ht[1];hgrid=np.linspace(-span,span,33);hj=a.REF+ht[:,None]*365.25+hgrid[None,:]*365.25
 jrv,yrv,erv=rv_variant(name,variant);nrv=len(jrv);ncol=6+(3 if nrv else 0);A=np.zeros((ng+4+nrv,ncol));A[:ng,:6]=A0/eg[:,None];A[ng:ng+4,:6]=hw@ha;y=np.r_[yg/eg,hw@yh,yrv/erv if nrv else []]
 if nrv:
  phi=2*np.pi*(jrv-jrv.mean())/Pin;A[-nrv:,6:]=np.c_[np.ones(nrv),np.cos(phi),np.sin(phi)]/erv[:,None]
  if harmonic:
   b=np.zeros((len(y),2));b[-nrv:]=np.c_[np.cos(2*phi),np.sin(2*phi)]/erv[:,None];A=np.c_[A,b]
 pin=np.linalg.pinv(A);proj=np.eye(len(y))-A@pin;hip_dt=dt;use_hip=True
 return locals()
LB=np.array([np.log(1.),0,-4*np.pi,-.9999,-4*np.pi,-4*np.pi])
UB=np.array([np.log(500.),.985,4*np.pi,.9999,4*np.pi,4*np.pi])
def alpha(P,m,c):
 ms=c['ms'];m=m*.000954588;return c['par']*m*P**(2/3)/(ms+m)**(2/3)
def orbit_from_mass(x,m,c):
 P=np.exp(x[0]);return np.r_[np.log(alpha(P,m,c)), x[1:]],P
def objective(x,m,c):
 z,P=orbit_from_mass(x,m,c);return c['proj']@(c['y']-j.pred(z,P,c))
def per_mass(name,c,m,starts=10):
 rows=json.load(open(name+'-alternatives-0730.json'));pool=[]
 for r in rows:
  z=np.array(r['z']);P=r['P'];p0=P*(r['mass']/m)**1.5;p0=np.clip(p0,1.00001,499.999);pool.append(np.r_[np.log(p0),z[1:]])
 for _ in range(starts):
  P0=np.exp(rng.uniform(np.log(3),np.log(400)));pool.append([np.log(P0),rng.uniform(.03,.95),rng.uniform(-np.pi,np.pi),rng.uniform(-.95,.95),rng.uniform(-np.pi,np.pi),rng.uniform(-np.pi,np.pi)])
 best=None
 for x in pool:
  q=least_squares(objective,np.clip(x,LB+1e-7,UB-1e-7),args=(m,c),bounds=(LB,UB),max_nfev=200,ftol=4e-6,xtol=4e-6,gtol=4e-6)
  if best is None or q.fun@q.fun<best.fun@best.fun:best=q
 z,P=orbit_from_mass(best.x,m,c);pred=j.pred(z,P,c);b=c['pin']@(c['y']-pred);rr=c['proj']@(c['y']-pred);nr=c['nrv'];out=dict(mass=m,P=P,chi=float(rr@rr),chiAst=float(rr[:-nr]@rr[:-nr]),chiRV=float(rr[-nr:]@rr[-nr:]),z=z.tolist(),e=float(z[1]),opt=float(best.optimality),linear=b.tolist());print(name,m,'P',round(P,3),'chi',round(out['chi'],3),'ast',round(out['chiAst'],3),'RV',round(out['chiRV'],3),'e',round(z[1],4),'opt',round(best.optimality,2),flush=True);return out
if __name__=='__main__':
 c=prepare('HD217107');P=14.069;e=.3918;M=(a.jd_tdb(a.REF)-2455911)/(P*365.25)*2*np.pi;al=294.8*.003991/(1+.003991);z=[np.log(al),e,M,np.cos(np.deg2rad(88)),np.deg2rad(205)+np.pi,np.deg2rad(178)];r=c['proj']@(c['y']-j.pred(z,P,c));print('raw HIP covariance test control HD217107',r@r,'null',np.sum((c['proj']@c['y'])**2),'Hip effective epoch offsets',c['hip_dt'],flush=True)
 for name in ['HD63454','HIP91258']:
  c=prepare(name);print('null',name,np.sum((c['proj']@c['y'])**2),'raw Hip dt',c['hip_dt'],flush=True)
  out=[]
  for m in [1.,3.,5.,10.,13.,20.,40.,80.,150.]:
   out.append(per_mass(name,c,m,starts=8));json.dump(out,open(name+'-mass-profile-0800.json','w'),indent=2)
