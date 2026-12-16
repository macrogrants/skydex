from twist import *
import twist
original=loc
def displaced(k,r,phi,s):
 if r.shape[1]!=1: return original(k,r,phi,s)
 dn=3/8*bc*(1-bc)*(8980/(step*r))**2*np.sqrt(G*M/(step*r)**3)
 X,Y=original(k,r,phi+s*(t[k]-t.mean())*86400*dn,s)
 return X+shift*xy[0,k],Y+shift*xy[1,k]
twist.loc=displaced
# Uniform in orbital radius and phase, not area. Test only grid cells adjacent to the true position.
def draw(data,b,s,rng,n):
 l,dr,nr,nt=grid(b);r0=l+rng.random((n,1))*nr*dr;p0=rng.random((n,1))*2*np.pi
 dy,dx=np.mgrid[-1:2,-1:2];ix=np.floor((r0-l)/dr)+dx.ravel();iy=np.round(p0*nt/(2*np.pi))+dy.ravel()
 r=l+(ix+.5)*dr;phi=iy*2*np.pi/nt
 v,u=inputs(data,r,phi,s,(r0,p0))
 return v,u,(ix>=0)&(ix<nr)

def recovery(s,b,v,u,valid,mag):
 with np.load('map%d_%d.npz'%(s,b[0])) as h:zc,sd=h['cen'],h['sd']
 z,ok=test(v+.9*10**(-.4*mag)*u,zc,sd)
 return (((z>=6)&ok&valid).any(axis=1)).sum()

if __name__=='__main__':
 seed,n=map(int,sys.argv[1:]);rng=np.random.default_rng(seed)
 data=[prep(k) for k in range(6)];mags=np.arange(74,97)/10
 with open('stress%d.csv'%seed,'x') as out:
  print('sense,lower_km,upper_km,dm,n_rec,n_trials',file=out)
  for s in [1,-1]:
   for b in bins:
    shift=rng.normal(0,.013,(n,1));v,u,valid=draw(data,b,s,rng,n);counts=[]
    for m in mags:
     q=recovery(s,b,v,u,valid,m);counts.append(q);print(s,1000*b[0],1000*b[1],m,q,n,sep=',',file=out)
    print(s,b[0],dict((float(m),round(float(q/n),3)) for m,q in zip(mags,counts) if .3<q/n<.999),flush=True)
