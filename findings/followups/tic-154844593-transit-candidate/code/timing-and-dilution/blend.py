"""Profile published SkyDex phase bins over diluted primary eclipses. Python 3 + NumPy."""
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path('findings')
CAPS = np.array([.02,.05,.065,.1,.15,.2,.3,.5,1.])
def area(d,r,k):
    # Area of two overlapping disks in units of pi. Clamp for disjoint/nested disks.
    x = (d*d+r*r-k*k)/(2*d)
    def seg(a,h):
        c = np.clip(h/a,-1,1)
        return a*a*(np.arccos(c)-c*np.sqrt(1-c*c))/np.pi
    return seg(r,x)+seg(k,d-x)

def profiles(ld):
    # Constant projected speed, time scaled to half-duration.
    t = np.linspace(0,1,301)
    k,bt = np.meshgrid(np.arange(.09,1.001,.01),np.arange(0,1,.025))
    k = k.reshape(-1,1)
    b = bt.reshape(-1,1)*(1+k)
    d = np.maximum(1e-8,np.sqrt(b*b+((1+k)**2-b*b)*t**2))
    radii = np.linspace(0,1,17) if ld else np.array([0.,1.])
    q = 1-np.sqrt(1-(radii[:-1]**2+radii[1:]**2)/2)
    intensity = 1-.28*q-.35*q*q if ld else np.ones(1)
    dep = sum(w*area(d,r,k) for w,r in zip(-np.diff(np.r_[intensity,0]),radii[1:]))
    dep /= np.dot(intensity,np.diff(radii**2))
    integral = np.cumsum((dep[:,1:]+dep[:,:-1])/600,axis=1)
    return k[:,0],b[:,0],np.pad(integral,((0,0),(1,0)))

def fit(grid,x,y,e,extra):
    k,b,integ=grid
    w=e**-2
    y=y-np.average(y,weights=w)
    best=np.full(len(CAPS),np.inf)
    ans=None
    for dur in np.arange(1.4,3.01,.025):
        # 20-min rectangular average. Optional additional exposure smoothing.
        def primitive(u):
            z=np.minimum(300,np.abs(u)*600/dur)
            j=np.minimum(299,z.astype(int))
            return np.sign(u)*(integ[:,j]+(z-j)*(integ[:,j+1]-integ[:,j]))
        shifts=[0] if not extra else [-1/18,0,1/18]
        s=sum(primitive(x+h+1/6)-primitive(x+h-1/6) for h in shifts)*(1500*dur/len(shifts))
        s-=np.sum(w*s,axis=1)[:,None]/w.sum()
        v=np.sum(w*s*s,axis=1)
        c=-np.sum(w*y*s,axis=1)
        f=np.clip(c[:,None]/v[:,None],0,CAPS)
        chi=np.sum(w*y*y)+f*(v[:,None]*f-2*c[:,None])
        if chi[:,-1].min()<best[-1]:
            i=np.argmin(chi[:,-1])
            ans=(k[i],b[i],dur,f[i,-1])
        best=np.minimum(best,chi.min(axis=0))
    return best,ans

if __name__=='__main__':
    assert np.allclose(area(np.array([.1,1.5]),1,.3),[.09,0])
    print('Aperture flux fraction caps',CAPS)
    for ld in [False,True]:
        grid=profiles(ld)
        for tic,P in [(154844593,5.0311818)]:
            src=ROOT/f'tic-{tic}-transit-candidate.md'
            phase,y,e=np.array(json.loads(next(l.split('points: ')[1] for l in src.read_text(encoding='utf8').splitlines() if 'points: [[' in l))).T
            assert len(y)==36 and np.all(e>0)
            print(tic,hashlib.sha256(src.read_bytes()).hexdigest(),'LD',ld)
            for extra in [False,True]:
                chi,ans=fit(grid,phase*P*24,y,e,extra)
                print('extra10min',extra,'k b hours f',np.round(ans,4),'chi2',round(float(chi[-1]),2),'delta',np.round(chi-chi[-1],2))

"""Independent numerical integration of an artificial 5% blend, uniform disk."""
import numpy as np


x=(np.arange(36)-17.5)/3
k,b,dur,f=.60,.20,2.,.05
t=x[:,None]+(np.arange(200)+.5-100)/600
d=np.sqrt(b*b+((1+k)**2-b*b)*(2*t/dur)**2)
y=1.2-1000*f*area(d,1,k).mean(axis=1)
chi,ans=fit(profiles(False),x,y,np.ones_like(x),False)
print('Synthetic 5% blend; chi2 cap at 5% and unrestricted',chi[1],chi[-1])
assert chi[1]<.001
assert chi[0]>chi[1]+1
