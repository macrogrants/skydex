"""From five/ run python run.py LABEL dt_days MODE end_year; mode one of nominal, errors, recoil, hybrid, reverse, target, control."""
from pathlib import Path
import os,sys,ctypes as ct
here=Path(__file__).resolve().parent
os.chdir(here/'inputs');sys.path.insert(0,str(Path.cwd()))
from launch import *
def draw(key,rng):
 o=json.load(open(f'sbdb{key}.json'))['orbit'];c=o['covariance'];jd=float(c['epoch'])
 assert c['labels']==['e','q','tp','node','peri','i']
 v={e['name']:float(e['value']) for e in c['elements']}
 x=np.array([v[n] for n in ['e','q','tp','om','w','i']]);C=np.array(c['data'],float)
 z=rng.normal(size=6);d=np.linalg.cholesky(C)@z
 ss,sun=init(jd,1)
 for vec in [x,x+d,x-d]:add(ss,0,sun+convert(ss,jd,vec))
 ss.integrator='ias15';ss.integrate(epoch-jd)
 y=np.array([np.r_[p.xyz,p.vxyz] for p in ss.particles[9:]])
 return y-y[0],z
def run(label,dt,mode,end):
 s,sun=init(epoch,2)
 for m,line in zip([4.72e-10,1.30e-10],open('cv.txt')):
  values=line.split(); assert float(values[1])+2400000.5==epoch
  add(s,m,sun+kep(s,*map(float,values[2:8])))
 s.N_active=s.N;assert s.N_active==10
 rng=np.random.default_rng(7935426)
 draws=[draw(k,rng) for k in ids]
 base=[start(s,k) for k in ids]
 H=np.array([next(float(x['value']) for x in json.load(open(f'sbdb{k}.json'))['phys_par'] if x['name']=='H') for k in ids])
 # Illustrative diurnal thermal drift, uniform spin-axis cosine and inverse diameter scaling.
 rates0=2e-4*10**(.2*(H-18));cos=rng.uniform(-1,1,6)
 rates=[];tags=[]
 if mode=='control':
  for k,e in json.load(open('controls.json')).items():add(s,0,sun+kep(s,*e));tags.append(k);rates.append(0.)
 else:
  for group in {'nominal':[0],'hybrid':[0],'reverse':[0],'errors':[0,1],'recoil':[1,2],'target':[0]}[mode]:
   for ix,k in enumerate(ids):
    delta=draws[ix][0][group]
    add(s,0,sun+base[ix]+delta)
    rate=(1 if group==1 else -1)*rates0[ix]*cos[ix] if mode=='recoil' else 0.
    rates.append(rate);tags.append(str(k)+'_'+str(group))
 if mode=='target':
  for j,u in [(2,-1.e-4),(2,1.e-4),(5,7.e-5),(5,-7.e-5)]:
   add(s,0,sun+base[j]);tags.append(str(ids[j])+'_'+str(u));rates.append(u)
 s.move_to_com()
 inv=mode=='reverse'; hy=mode in ('reverse','hybrid')
 def flip(p):p.vx=-p.vx;p.vy=-p.vy;p.vz=-p.vz
 if inv:
  for p in s.particles:flip(p)
 s.integrator='mercurius' if hy else 'whfast';s.dt=dt if inv else -dt
 if hy:
  s.ri_mercurius.safe_mode=0;s.ri_mercurius.r_crit_hill=3.
 else:s.ri_whfast.safe_mode=0
 folder=here/'runs';lib=ct.CDLL(str(here/'passages.so'))
 lib.setup(str(folder/(label+'_pass.csv')).encode(),2 if inv else int(hy))
 s._heartbeat=ct.CFUNCTYPE(None,ct.POINTER(rebound.Simulation))(('watch',lib))
 out=[];yy=[];starttime=time.monotonic()
 print(label,mode,dt,end,tags,'drift',rates, 'cos',cos,flush=True)
 for y in range(0,end+1,500):
  if y:s.integrate((y if inv else -y)*365.25,exact_finish_time=0)
  s.synchronize()
  if inv:
   primary=s.particles[0].copy();flip(primary);oscs=[]
   for j in range(s.N_active,s.N):
    p=s.particles[j].copy();flip(p)
    oscs.append(p.orbit(primary=primary,G=s.G))
  else:oscs=s.orbits(primary=s.particles[0])[s.N_active-1:]
  if hy and y==500:print('dcrit',s.ri_mercurius._dcrit[:s.N],flush=True)
  out.append([[o.Omega,o.Omega+o.omega,o.a,o.e,o.inc,o.M] for o in oscs]);yy.append(abs(s.t)/365.25)
  if mode in ('recoil','target') and y%1000==0:
   for j,(rate,o) in enumerate(zip(rates,oscs)):
    if not rate:continue
    p=s.particles[s.N_active+j];v=np.array(p.vxyz)-np.array(s.particles[0].vxyz)
    p.vxyz=np.array(p.vxyz)-v*(s.G*s.particles[0].m*rate*.001/(2*o.a**2*(v@v)))
   s.ri_whfast.recalculate_coordinates_this_timestep=1
  if y%100000==0 or y==end:print(label,y,round(time.monotonic()-starttime,2),flush=True)
  if y%500000==0 or y==end:
   np.savez(folder/(label+'_new.npz'),data=out,years=yy,tags=tags,rates=rates,z=np.array([item[1] for item in draws]),dt=dt,mode=mode)
   (folder/(label+'_new.npz')).replace(folder/(label+'.npz'))
 lib.finish()
if __name__=='__main__':run(sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
