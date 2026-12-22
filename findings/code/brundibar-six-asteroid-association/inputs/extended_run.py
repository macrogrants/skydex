"""Controlled model sensitivity tests. Run from inputs."""
from launch import *
def execute(label,dt):
 s,sun=init(epoch,2)
 if label=='cv':
  # Rounded Ceres and Vesta mass ratios for a perturbation sensitivity check.
  for m,line in zip([4.72e-10,1.30e-10],open('cv.txt')):
   items=line.split(); assert float(items[1])+2400000.5==epoch
   add(s,m,sun+kep(s,*map(float,items[2:8])))
  s.N_active=s.N
 H=[next(float(x['value']) for x in json.load(open(f'sbdb{k}.json'))['phys_par'] if x['name']=='H') for k in ids]
 rates=[]
 for sign in ([0,-1,1] if label=='thermal' else [0]):
  for k,h in zip(ids,H):
   add(s,0,sun+start(s,k))
   rates.append(sign*2e-4*10**(.2*(h-18)))
 s.move_to_com();s.integrator='whfast';s.dt=-dt;s.ri_whfast.safe_mode=0
 starttime=time.time();out=[];yy=[]
 for y in range(0,5000001,500):
  if y:s.integrate(-y*365.25,exact_finish_time=0)
  s.synchronize()
  os=s.orbits(primary=s.particles[0])[s.N_active-1:]
  out.append([[o.Omega,o.Omega+o.omega,o.a,o.e,o.inc] for o in os]);yy.append(-s.t/365.25)
  if label=='thermal' and y%1000==0:
   for j in range(6,len(rates)):
    p=s.particles[s.N_active+j];v=np.array(p.vxyz)-np.array(s.particles[0].vxyz)
    p.vxyz=np.array(p.vxyz)-v*(s.G*s.particles[0].m*rates[j]*.001/(2*os[j].a**2*(v@v)))
   s.ri_whfast.recalculate_coordinates_this_timestep=1
  if y%100000==0:
   print(label,y,round(time.time()-starttime,2),flush=True)
   if y%500000==0:np.savez(label+'.npz',data=out,years=yy,rates=rates)
if __name__=='__main__':execute(sys.argv[1],int(sys.argv[2]))
