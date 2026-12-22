"""Backward integrations. Distances in au and time in days, ecliptic J2000."""
import json,numpy as np,rebound,sys,time
from jplephem.spk import SPK
from pathlib import Path
ids=[79354,194579,533837,541175,642334,824553]
G=0.01720209895**2
mu=np.array([0,1/6023600,1/408524,1/328900.56,1/3098703,1/1047.3486,1/3497.898,1/22902.98,1/19412.24])
epoch=2461200.5
K=SPK.open('de440s.bsp')
def state(i,jd):
 a,b=K[0,i].compute_and_differentiate(jd)
 eps=np.deg2rad(23.439291111);c=np.cos(eps);s=np.sin(eps)
 return np.r_[a[0],a[1]*c+a[2]*s,a[2]*c-a[1]*s,b[0],b[1]*c+b[2]*s,b[2]*c-b[1]*s]/149597870.7
def add(s,m,x):s.add(m=m,x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5])
def init(jd,first):
 s=rebound.Simulation();s.G=G
 inner=1+sum(mu[:first]);sun=state(10,jd)
 add(s,inner,(sun+sum((mu[i]*state(i,jd) for i in range(1,first)),start=np.zeros(6)))/inner)
 for i in range(first,9):add(s,mu[i],state(i,jd))
 s.N_active=s.N
 return s,sun
def kep(s,a,e,i,node,arg,ma):
 p=rebound.Particle(simulation=s,primary=rebound.Particle(m=1.),a=a,e=e,inc=np.deg2rad(i),Omega=np.deg2rad(node),omega=np.deg2rad(arg),M=np.deg2rad(ma))
 return np.r_[p.xyz,p.vxyz]
def convert(s,jd,x):
 e,q,tp,node,w,i=x
 a=q/(1-e)
 ma=np.rad2deg((jd-tp)*np.sqrt(G/a**3))
 return kep(s,a,e,i,node,w,ma)
def start(s,key):
 j=json.load(open(f'sbdb{key}.json'));o=j['orbit']
 assert float(o['epoch'])==epoch
 el={v['name']:float(v['value']) for v in o['elements']}
 return kep(s,*[el[k] for k in ['a','e','i','om','w','ma']])
def clones(key):
 # Joint covariance at the published solution epoch. Transport differentials via a short full-planet integration.
 o=json.load(open(f'sbdb{key}.json'))['orbit'];c=o['covariance'];jd=float(c['epoch'])
 assert c['labels']==['e','q','tp','node','peri','i']
 el={v['name']:float(v['value']) for v in c['elements']}
 x=np.array([el[k] for k in ['e','q','tp','om','w','i']]);C=np.array(c['data'],float);np.linalg.cholesky(C)
 # Extremal semimajor axis changes on the 3-sigma Mahalanobis ellipsoid at solution epoch
 g=np.array([x[1]/(1-x[0])**2,1/(1-x[0]),0,0,0,0])
 dx=3*C@g/np.sqrt(g@C@g)
 ss,sun=init(jd,1)
 for mult in [0,-1,1]:add(ss,0,sun+convert(ss,jd,x+mult*dx))
 ss.integrator='ias15';ss.integrate(epoch-jd)
 y=np.array([np.r_[p.xyz,p.vxyz] for p in ss.particles[9:]])
 diff=y-y[0]
 print('sigma-check',key,'1sigma(a)',np.sqrt(g@C@g),'sigma(a) published now',next(e['sigma'] for e in o['elements'] if e['name']=='a'),'transported shift',np.array([p.a for p in ss.orbits(primary=ss.particles[0])[8:]])-ss.orbits(primary=ss.particles[0])[8].a,flush=True)
 return diff
def main(mode,dt,end):
 s,sun=init(epoch,2 if mode=='inner' else 4)
 if mode=='inner':
  for k in ids:add(s,0,sun+start(s,k))
  for x in json.load(open('datura.json')).values():add(s,0,sun+kep(s,*x))
 else:
  ds=np.array([clones(k) for k in ids])
  for n in range(3):
   for k,d in zip(ids,ds):add(s,0,sun+start(s,k)+d[n])
 s.move_to_com();s.integrator='whfast';s.dt=-dt;s.ri_whfast.safe_mode=0
 starttime=time.time();out=[];yy=[]
 for y in range(0,end+1,500):
  if y:s.integrate(-y*365.25,exact_finish_time=0)
  s.synchronize()
  os=s.orbits(primary=s.particles[0])[s.N_active-1:]
  out.append([[o.Omega,o.Omega+o.omega,o.a,o.e,o.inc] for o in os]);yy.append(-s.t/365.25)
  if y%100000==0:
   print(y,round(time.time()-starttime,2),flush=True)
   if y%500000==0:np.savez(mode+'.npz',data=out,years=yy)
if __name__=='__main__':main(sys.argv[1],float(sys.argv[2]),int(sys.argv[3]))
